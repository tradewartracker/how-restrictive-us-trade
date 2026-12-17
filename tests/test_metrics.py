"""Properties the measures must satisfy, checked on a small synthetic panel and,
when the panel is built, on the real data."""
import numpy as np
import pandas as pd
import pytest

from tri import config
from tri import metrics as M
from tri.weights import weight_table


def _toy_panel():
    """Two countries, three goods, two months; one good vanishes in month 2."""
    rows = []
    months = pd.to_datetime(["2024-01-01", "2024-02-01"])
    goods = {"A": [("g1", 100.0, 10.0), ("g2", 300.0, 0.0)], "B": [("g1", 200.0, 50.0), ("g3", 100.0, 20.0)]}
    for cty, gs in goods.items():
        for t in months:
            for g, v, d in gs:
                if t == months[1] and g == "g3":
                    continue  # vanishes
                rows.append({"CTY_CODE": cty, "CTY_NAME": cty, "I_COMMODITY": g + "00000000", "time": t,
                             "CON_VAL_MO": v, "CAL_DUT_MO": d})
    p = pd.DataFrame(rows)
    p["HS2"] = p["I_COMMODITY"].str[:2]
    p["HS6"] = p["I_COMMODITY"].str[:6]
    return p


def test_measures_by_hand():
    p = _toy_panel()
    w = weight_table(p, year=2024, mode="january")
    out = M.country_metrics(p, w, ["A", "B"], renormalize="universe").set_index(["date", "CTY_NAME"])
    jan = pd.Timestamp("2024-01-01")
    # Country A, January: goods g1 (τ=.1, w=100) and g2 (τ=0, w=300)
    a = out.loc[(jan, "A")]
    assert np.isclose(a["meanweighted"], 100 * 0.1 / 400)
    assert np.isclose(a["sqrtariff"], np.sqrt(100 * 0.01 / 400))
    assert np.isclose(a["simplemean"], 10 / 400)
    # Aggregate identity: TRI_all² = Σ_c s_c TRI_c² with s_c = country share of the weight base
    allc = out.loc[(jan, "ALL COUNTRIES")]
    per = out.loc[jan].drop("ALL COUNTRIES")
    shares = w.groupby("CTY_CODE")["weight"].sum() / w["weight"].sum()
    assert np.isclose(allc["sqrtariff"] ** 2, (shares.loc[per.index] * per["sqrtariff"] ** 2).sum())
    # Vanished good: February coverage for B drops, denominator unchanged
    feb = pd.Timestamp("2024-02-01")
    assert out.loc[(feb, "B"), "weight_coverage"] == pytest.approx(200 / 300)
    assert out.loc[(feb, "B"), "meanweighted"] == pytest.approx(200 * 0.25 / 300)


def test_to_goods_survives_renumbering():
    """An HS10 code retired for a new one under the same HS8 stays one good: it
    keeps its 2024 weight and takes the tariff the new code pays."""
    from tri.load import to_goods
    jan, feb = pd.to_datetime(["2024-01-01", "2024-02-01"])
    rows = [("8507600020", jan, 100.0, 40.0), ("8507600020", feb, 0.0, 0.0), ("8507600030", feb, 50.0, 5.0),
            ("8507600090", feb, 50.0, 20.0), ("2208905000", jan, 300.0, 0.0), ("2208905000", feb, 300.0, 0.0)]
    p = pd.DataFrame(rows, columns=["I_COMMODITY", "time", "CON_VAL_MO", "CAL_DUT_MO"]).assign(CTY_CODE="A", CTY_NAME="A")
    res = {}
    for level in ["HS10", "HS8"]:
        g = to_goods(p, level)
        assert g["CON_VAL_MO"].sum() == p["CON_VAL_MO"].sum() and g["CAL_DUT_MO"].sum() == p["CAL_DUT_MO"].sum()
        g = g.assign(HS2=g["I_COMMODITY"].str[:2], HS6=g["I_COMMODITY"].str[:6])
        res[level] = M.country_metrics(g, weight_table(g, year=2024, mode="january"), ["A"]).set_index(["CTY_CODE", "date"]).loc[("A", feb)]
    # HS10: the batteries vanish and only the tariff-free good is left
    assert res["HS10"]["weight_coverage"] == pytest.approx(300 / 400) and res["HS10"]["sqrtariff"] == 0
    # HS8: one battery good, weight 100, tariff 25 / 100
    assert res["HS8"]["weight_coverage"] == pytest.approx(1.0)
    assert res["HS8"]["sqrtariff"] == pytest.approx(np.sqrt(100 * 0.25 ** 2 / 400))


def test_zero_import_row_is_absent():
    """Census keeps a good's row, at zero value, for the rest of a year in which
    it was imported. Such a row must count exactly like a missing one."""
    p = _toy_panel()
    feb = pd.Timestamp("2024-02-01")
    row = p[(p["CTY_CODE"] == "B") & p["I_COMMODITY"].str.startswith("g3")].assign(time=feb, CON_VAL_MO=0.0, CAL_DUT_MO=0.0)
    assert len(row) == 1
    z = pd.concat([p, row], ignore_index=True)
    w = weight_table(p, year=2024, mode="january")
    cols = M.MEASURES + ["weight_coverage"]
    for rn in M.RENORMALIZE_MODES:
        a = M.country_metrics(p, w, ["A", "B"], renormalize=rn).set_index(["date", "CTY_NAME"])[cols]
        b = M.country_metrics(z, w, ["A", "B"], renormalize=rn).set_index(["date", "CTY_NAME"])[cols]
        pd.testing.assert_frame_equal(a, b)
    # by hand, "present": only g1 (τ = .25) is imported from B in February
    assert b.loc[(feb, "B"), "weight_coverage"] == pytest.approx(200 / 300)
    assert b.loc[(feb, "B"), "meanweighted"] == pytest.approx(0.25)


@pytest.mark.skipif(not config.PANEL_FILE.exists(), reason="panel not built")
def test_aggregate_identity_real_data():
    from tri.load import load_panel
    panel = load_panel()
    w = weight_table(panel, mode="annual")
    out = M.country_metrics(panel, w, config.COUNTRIES_30, renormalize="universe")  # constant country shares
    shares = w[w["CTY_CODE"].isin(config.COUNTRIES_30)].groupby("CTY_CODE", observed=True)["weight"].sum()
    shares = shares / shares.sum()
    assert (out["sqrtariff"] > 0).all() and (out["sqrtariff"] >= out["meanweighted"]).all(), "TRI must be positive and >= the mean"
    for date, grp in out.groupby("date"):
        allc = grp[grp["CTY_CODE"] == "ALL"]["sqrtariff"].iloc[0]
        per = grp[grp["CTY_CODE"] != "ALL"].set_index("CTY_CODE")["sqrtariff"]
        lhs, rhs = allc ** 2, (shares.loc[per.index] * per ** 2).sum()
        assert lhs > 0 and np.isclose(lhs, rhs, rtol=1e-10), (date, lhs, rhs)


def test_country_sector_shares_toy():
    """By hand: the groups' parts of w τ², zero rows for absent groups, sums of one."""
    p = _toy_panel()
    w = weight_table(p, year=2024, mode="january")
    d = M.country_sector_shares(p, w, ["A", "B"], groups={"g1": "metals", "g3": "vehicles"})
    s = d.set_index(["date", "CTY_CODE", "group"])
    jan, feb = pd.to_datetime(["2024-01-01", "2024-02-01"])
    # A: g1 (w=100, τ=.1) is metals and the only tariffed good; g2 (w=300) is other; no vehicles
    assert s.loc[(jan, "A", "metals"), "tri2_share"] == pytest.approx(1.0)
    assert s.loc[(jan, "A", "metals"), "weight_share"] == pytest.approx(100 / 400)
    assert s.loc[(jan, "A", "vehicles"), "weight_share"] == 0 and s.loc[(jan, "A", "other"), "tri2_share"] == 0
    # B, January: g1 w=200 τ=.25, g3 w=100 τ=.2; February: g3 has vanished
    num = {"metals": 200 * 0.25 ** 2, "vehicles": 100 * 0.2 ** 2}
    assert s.loc[(jan, "B", "metals"), "tri2_share"] == pytest.approx(num["metals"] / sum(num.values()))
    assert s.loc[(feb, "B", "metals"), "weight_share"] == pytest.approx(1.0)
    assert np.allclose(d.groupby(["date", "CTY_CODE"])[["tri2_share", "weight_share"]].sum(), 1.0)


def test_ratio_macros():
    """One decimal, from the unrounded measures (16.2 / 6.25 is 2.6, not 16 / 6 = 2.7)."""
    from tri.tex import ratio_macros
    c = pd.DataFrame({"date": pd.Timestamp("2026-10-01"), "CTY_CODE": ["ALL", "1220", "2010", "5700"],
                      "sqrtariff": [0.162, 0.15, 0.09, 0.28], "simplemean": [0.0625, 0.04, 0.03, 0.20]})
    assert ratio_macros(c, "2026-10").splitlines() == [
        r"\newcommand{\TRItoaverage}{2.6}", r"\newcommand{\canadaTRItoaverage}{3.8}",
        r"\newcommand{\mexicoTRItoaverage}{3.0}", r"\newcommand{\chinaTRItoaverage}{1.4}"]


def test_variance_decomposition_toy():
    p = _toy_panel()
    w = weight_table(p, year=2024, mode="january")
    d = M.variance_decomposition(M.country_metrics(p, w, ["A", "B"], renormalize="universe"), w, ["A", "B"], renormalize="universe")
    assert np.allclose(d["tri2"], d["mean2"] + d["variance"])
    allc = d[d["CTY_CODE"] == "ALL"].set_index("date")
    per = d[d["CTY_CODE"] != "ALL"]
    jan = pd.Timestamp("2024-01-01")
    pj = per[per["date"] == jan].set_index("CTY_CODE")
    # January weights: A = 100 + 300, B = 200 + 100; the universe shares do not change when g3 vanishes
    assert np.isclose(pj.loc["A", "weight_share"], 400 / 700) and np.isclose(pj.loc["B", "weight_share"], 300 / 700)
    assert np.allclose(per.groupby("date")["weight_share"].sum(), 1.0)
    # by hand, January: mean_A = .025, mean_B = 70/300; between = Σ s_c (100 (mean_c - mean))²
    mean = 400 / 700 * 0.025 + 300 / 700 * (70 / 300)
    between = 400 / 700 * (100 * (0.025 - mean)) ** 2 + 300 / 700 * (100 * (70 / 300 - mean)) ** 2
    assert np.isclose(allc.loc[jan, "between"], between)
    # the identities, every month
    by_date = per.groupby("date")
    assert np.allclose(allc["tri2"], (per["weight_share"] * per["tri2"]).groupby(per["date"]).sum())
    assert np.allclose(allc["meanweighted"], (per["weight_share"] * per["meanweighted"]).groupby(per["date"]).sum())
    assert np.allclose(allc["variance"], allc["between"] + allc["within"])
    assert np.allclose(allc["between"], by_date["between_contrib"].sum())
    assert np.allclose(allc["within"], by_date["within_contrib"].sum())
    assert allc["between_share"].between(0, 1).all()


@pytest.mark.skipif(not (config.METRICS_DIR / "decomposition.parquet").exists(), reason="metrics not built")
def test_variance_decomposition_committed():
    """The committed decomposition file satisfies the identities to rounding."""
    d = pd.read_parquet(config.METRICS_DIR / "decomposition.parquet")
    allc = d[d["CTY_CODE"] == "ALL"].set_index("date")
    per = d[d["CTY_CODE"] != "ALL"]
    assert np.allclose(d["tri2"], d["mean2"] + d["variance"], rtol=1e-10)
    assert np.allclose(per.groupby("date")["weight_share"].sum(), 1.0, rtol=1e-10)
    assert np.allclose(allc["tri2"], (per["weight_share"] * per["tri2"]).groupby(per["date"]).sum(), rtol=1e-10)
    assert np.allclose(allc["variance"], allc["between"] + allc["within"], rtol=1e-10)
    assert (allc["between"] > 0).all() and (allc["within"] > 0).all()
