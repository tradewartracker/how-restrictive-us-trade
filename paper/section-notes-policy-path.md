# Notes for a new section: how restrictiveness moved with policy

Written 2026-09-09, from `TRI-decomposition.ipynb` on the metrics through
2026-07 (annual 2024 weights, universe denominator). Status: ideas only;
nothing in the .tex yet. Policy dates are from the `TARIFF_ACTIONS` registry
in `../../github/trade-war-redux-2025/README.md`.

## What the paper lacks

The results section documents *how* restrictive policy is at one date and
*why* the TRI exceeds the averages (Canada, Mexico, China; the sectors). The
only time path is the four-month histogram panel. There is no account of how
restrictiveness was built up and then unwound as policy changed, and the
decomposition now gives that account a spine: TRI² = mean² + between + within,
with *between* the dispersion of country-average tariffs (the IEEPA
heterogeneity) and *within* the dispersion across goods inside countries (the
Section 232 structure next to exemptions).

## Placement

Split the current "Over time and Across Countries" subsection. Keep the
Canada/Mexico/China prose as "Across Countries"; add a new subsection before
the sector one, working title "How Restrictiveness Moved with Policy", built on
the ALL COUNTRIES series plus the decomposition. The framing must be a build-up
and an unwind: "less restrictive" is only true from October 2025 on.

## The walk-through (ALL COUNTRIES; TRI and mean in percent, components in pp²)

| Step | Months | TRI | Mean | TRI² | Mean² | Between | Within | Between / V |
|---|---|---|---|---|---|---|---|---|
| 1. Baseline | Jul 2024 | 6.8 | 2.4 | 46 | 6 | 14 | 26 | 0.35 |
| 2. First IEEPA actions + 232 metals | Mar 2025 | 11.9 | 5.4 | 141 | 30 | 72 | 39 | 0.65 |
| 3. Liberation Day, China at 125% | May 2025 | 22.5 | 12.4 | 505 | 155 | 200 | 150 | 0.57 |
| 4. Country rates, 232 layering | Oct 2025 | 22.4 | 13.7 | 502 | 187 | 139 | 177 | 0.44 |
| 5. The deals | Feb 2026 | 17.5 | 10.4 | 306 | 109 | 58 | 139 | 0.29 |
| 6. Ruling + Section 122 | Mar 2026 | 14.7 | 8.3 | 216 | 69 | 30 | 117 | 0.20 |
| 7. Section 122 window | Jul 2026 | 14.3 | 8.0 | 206 | 63 | 26 | 116 | 0.18 |

1. **2024 baseline.** Dispersion is already 87% of TRI²: the MFN schedule
   itself is a high-dispersion regime (footwear, apparel, light trucks). A
   third of that dispersion is across countries.
2. **February to March 2025.** Fentanyl tariffs on China (Feb 4), Canada and
   Mexico with the USMCA carve-out (Mar 6), steel and aluminum under 232
   (Mar 12). Between share jumps to 65%: this phase is almost purely country
   heterogeneity.
3. **April to May 2025.** Reciprocal tariffs (Apr 5), China escalated to 125%
   (Apr 9), Geneva (May 12). First peak in May, driven by China; June drops to
   19.9.
4. **August to October 2025.** Country-specific rates (Aug 7), Brazil +40,
   Canada fentanyl 35%, copper 232, auto deals at 15%. Second peak in October.
   The within term is at its maximum here: this is where 232 layering does
   its work.
5. **November 2025 to February 2026, the deals.** China truce (Nov 1),
   Switzerland cap (Nov 14), agriculture exemptions (Nov 14), Korea (Dec 4),
   India's Russian-oil tariff removed (Feb 7). TRI 22.4 to 17.5; between 139
   to 58. Most of the heterogeneity is negotiated away before the Court acts.
6. **The ruling (Feb 20) and Section 122 (from Feb 24).** TRI 17.5 to 14.7.
   Between halves again, the level falls; Canada and Mexico do not move
   (USMCA-compliant goods exempt from the surcharge too).
7. **The Section 122 window (Mar to Jul 2026).** Flat at 14.3 to 14.9.
   Within-country dispersion is 82% of V and 56% of TRI²: 232 goods beside
   USMCA and Section 122 exemptions (about 1,100 exempt codes), plus China's
   301 structure. China alone is about 60% of the between term in every month.
8. **After the sample.** Section 122 lapsed Jul 23; Section 301 forced-labor
   duties (10 to 12.5% on 50 economies; 232 sectors and USMCA goods exempt)
   started Jul 24. August data are the first read. The statutory model in
   trade-war-redux has the average rising only about 0.5 pp, so the section
   can preview but not measure it.

**Punchline.** Policy became less restrictive but not less dispersed. The
unwind removed the cross-country piece that IEEPA created and left the
within-country piece that 232 created. That is why the V share of TRI² *rose*
across the ruling (0.64 to 0.68) and the TRI still sits far above the mean.

## What the decomposition says about the ruling month (Feb to Mar 2026)

- Of the 90 pp² fall in TRI²: level 44%, between countries 31%, within
  countries 25%. The between term halved (the largest proportional move), but
  the level term fell more in pp². The two are the same event seen twice:
  China, India, Vietnam, Brazil, Thailand, Indonesia stepping to a uniform 10%
  lowers the average and compresses the cross-country spread at once.
- The within term is *not* flat from October: 177 (Oct) to 139 (Feb) to 117
  (Mar), then flat. October to February was the deals (India 19 to 8 pp² of
  the within term, China 60 to 53, Switzerland and Japan with their caps).
  February to March came from China, India, Brazil, Vietnam: IEEPA was not a
  flat layer inside a country either (Annex II, electronics), so removing it
  flattened within-country distributions too (India's own variance 654 to 284
  to 126).
- The genuinely flat block is the part that never touched IEEPA: Canada at
  14 pp² and Mexico at 8 to 10 of the within term throughout (USMCA-exempt
  goods beside 232 autos and metals), plus China's 301 structure at about 45.
- Implication: the ruling's contribution to the fall in restrictiveness is
  smaller than the October-to-March picture suggests; half of the compression
  predates it.

## Exhibits

- The two-panel decomposition figure (`paper/figures/panel-decomposition`):
  stacked TRI² on the left, the two shares on the right, Section 122 window
  shaded.
- The ALL COUNTRIES three-measure series with event lines. Currently only the
  bottom-right tile of `panel-tariffs`; probably its own figure here, with the
  steps above marked (more lines than the two in `tri/plot.py`; a numbered
  event strip may read better than six dashed lines).
- A decomposition table with one row per step (the table above). The
  notebook's `key_months` dict is where the rows get settled.
- Optional: the country-means dumbbell (`decomposition-country-means`) for
  the ruling month.

## Pipeline work once the rows are chosen

- `tri/tex.py`: a decomposition table writer and macros for every number the
  prose quotes (the step-by-step shares), wired into
  `scripts/build_paper_inputs.py`, so they regenerate monthly. Notebooks do
  not write tex.
- More event dates in `tri/config.py` if the figure gets more lines
  (2025-02-04, 2025-03-12, 2025-05-12, 2025-08-07, 2025-11-01, 2026-02-07).
- `tri/tex.py` hardcodes `peak="2025-10"` and `preruling="2026-02"` for the
  existing macros; the new table should take its months from one list.

## Decisions open

- **Units.** The paper's eq. (TRI3) defines σ² relative to the mean:
  TRI = mean·sqrt(1 + σ²). The pp² decomposition is absolute and additive,
  which is what makes level-versus-dispersion clean. Dividing by mean² keeps
  additivity and matches the notation (σ² = between/mean² + within/mean²), but
  relative dispersion then *rises* after the ruling because the mean fell
  (V/mean²: 1.68 at the peak, 1.81 in Feb 2026, 2.24 in Jul 2026), which
  muddies the story. Recommendation: pp², with one sentence linking to (TRI3).
- **Which steps get a row.** Recommendation: the seven above.
- **Whether the section leads with the build-up or the unwind.** The title
  suggests the unwind; the table needs the build-up to make sense.

## Intertemporal cost (decided 2026-09-09: a couple of sentences, not a section)

Treat a good as country x HS10 x month; under the common-elasticity
assumption, (TRI2) then gives the constant uniform tariff with the same
cumulative deadweight loss as the whole episode, sqrt of the time average of
TRI². Its square splits into level, cross-good variance of time-averaged
tariffs, and within-good variance over time (the cost of churn).

| Window | Avg monthly TRI | Intertemporal uniform tariff | level / cross-good / time |
|---|---|---|---|
| Jan 2025 to Jul 2026 (19 mo) | 16.9 | 17.5 | 30% / 52% / 18% |
| Apr 2025 to Jul 2026 (16 mo) | 18.4 | 18.7 | 34% / 55% / 12% |
| Mar to Jul 2026, Section 122 (5 mo) | 14.7 | 14.7 | 32% / 65% / 3% |

Full window: 306 pp² = 93 level + 159 cross-good + 54 time; China's 125%
month is 21 of the 54; only 11 of the 54 is the aggregate level moving.
About a fifth of the average monthly dispersion (202 pp²) washes out in the
time-averaged policy (159), i.e. is transient.

Where it goes: the close of the policy-path section. Candidate sentences:
the episode as a whole was equivalent to a constant uniform tariff of about
17.5 percent over nineteen months, only slightly above the average monthly
TRI, because the time variation lives in individual goods being switched on
and off rather than in the aggregate; and the deals and the ruling lowered
the level, removed most cross-country dispersion, and ended the churn (time
share 18% to 3%). Caveats to state: the time term is priced at the cross-good
elasticity (intertemporal substitution differs; the 2025 front-loading could
calibrate it), and uncertainty costs (option value, sunk costs; Handley and
Limão) are outside a quadratic in realized tariffs.

Computation: a few lines on the panel (weights, merged tariffs, per-good
time mean and mean square over the window, absent months at zero); not in
the pipeline. Window choice and period weighting are arbitrary and move the
number.

## Elasticity heterogeneity (robustness; noted 2026-09-09, not started)

Everything in the paper assumes a common import demand elasticity. Eq. (TRI1)
already has the general form with elasticity-weighted shares
w_g = theta_g M_g / sum, and the two collapse when theta is common. The
identity to put in an appendix: TRI_h² = TRI² + Cov_s(theta, tau²) / E_s(theta),
covariance and mean across goods under import-share weights. So only relative
heterogeneity matters (the level of theta cancels; the short-run vs long-run
elasticity debate is irrelevant here), and the sign is whether the high-tariff
goods are the elastic ones. Prior: positive (232 metals are homogeneous and
elastic; USMCA-exempt and pharma trade is not), so the common-elasticity TRI
would be a lower bound, most of all for Canada and Mexico. The mean weighted
tariff reweights the same way; compare the TRI-minus-mean gap under both.

Next steps: (1) get Soderbery (2015) US HS10 sigma/omega, 1993-2007
(web.ics.purdue.edu/~asoderbe/elasticities/liml/; Armington substitution
across sources, the right object for the country x HS10 margin) and
Kee-Nicita-Olarreaga (2008) HS6 import demand elasticities (the theta concept
the framework borrows); treat the two as bounds. Caliendo-Parro sector values
as the coarse cross-check. (2) Map to current codes via HS6 medians of the
HS10 estimates rather than a full vintage concordance; trim or winsorise (HS10
estimates run from near one to the hundreds and the weights are linear in
theta); report the elasticity-match coverage like weight coverage. (3) In
tri/: multiply the weight table by theta before `_measures`; everything
downstream, including the between/within split, then comes out under
heterogeneous elasticities. Add the covariance diagnostic and a contribution
list (which goods move the TRI, and which way). (4) Report the key months for
ALL, Canada, Mexico, China and the four paper sectors next to the baseline.
Expectation: aggregate moves a point or two, Canada/Mexico more; a robustness
appendix unless the covariance is clearly positive, in which case one sentence
in the text saying the common-elasticity TRI is a lower bound. Soderbery
(2018) adds heterogeneous export supply elasticities (incidence), a bigger
departure from the partial-equilibrium setup; not for this check.
