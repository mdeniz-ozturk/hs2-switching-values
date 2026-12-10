# HS2 switching values

This model asks how much further construction costs could rise before the benefits of finishing HS2 Phase 1 no longer outweigh the cost of stopping, and compares those switching limits with historical real increases in materials, labour, and the total estimate; the total-estimate verdict uses the conservative lower end of its historical range.

| Name | Value | Source | Type |
|---|---:|---|---|
| `cost_to_finish_A` | 46.8 GBP bn | NAO (2026) High Speed Two reset | source |
| `cost_to_finish_B` | 61.7 GBP bn | NAO (2026) High Speed Two reset | source |
| `cost_to_stop` | 33.0 GBP bn | HS2 Ltd (2026) HS2 cancellation cost advice | teammate placeholder (Prasad) |
| `optimism_bias_cost_to_stop` | 0.66 fraction | HS2 Ltd (2026) HS2 cancellation cost advice | source |
| `bcr` | 1.5 | NAO (2026) Figure 6 | assumption (worst case) |
| `benefit_change` | 0.0 fraction | Teammate placeholder (Divya) | teammate placeholder (Divya) |
| `share_materials` | 0.40 | ONS (2021) infrastructure weights 40.4 | assumption (upper bound; Hillebrandt (1984) gives about 35% for new civil works as a cross-check) |
| `share_labour` | 0.475 | ONS (2021) infrastructure weights 47.5 | assumption (upper bound) |
| `materials_nominal_growth_2019_2025` | 0.39 fraction | BCIS via Specification Online (Feb 2026) | source (secondary, to verify) |
| `labour_nominal_growth_2025` | 0.064 fraction | Turner & Townsend via Construction Management (Apr 2026) | source (secondary) |
| `severe_materials_real` | 0.30 fraction | our hypothetical scenario, following tutor feedback | assumption |
| `severe_labour_real` | 0.10 fraction | our hypothetical scenario, following tutor feedback | assumption |
| `cpi_2019` | 107.8 index points | ONS CPI D7BT | source |
| `cpi_2024` | 133.9 index points | ONS CPI D7BT | source |
| `cpi_2025` | 138.4 index points | ONS CPI D7BT | source |
| `estimate_2020_low` | 35 GBP bn, 2019 prices | NAO (2026) para 2.4 | source |
| `estimate_2020_high` | 45 GBP bn, 2019 prices | NAO (2026) para 2.4 | source |
| `estimate_2026_low` | 70.9 GBP bn, 2019 prices | NAO (2026) para 2.4 | source |
| `estimate_2026_high` | 82.2 GBP bn, 2019 prices | NAO (2026) para 2.4 | source |
| `driver_underestimation` | 0.32 share | NAO (2026) Figure 4 | source (HS2 Ltd analysis, not audited, evidence grade D) |
| `driver_inefficient_delivery` | 0.23 share | NAO (2026) Figure 4 | source (HS2 Ltd analysis, not audited, evidence grade D) |
| `driver_scope_change` | 0.11 share | NAO (2026) Figure 4 | source (HS2 Ltd analysis, not audited, evidence grade D) |
| `driver_inflation` | 0.34 share | NAO (2026) Figure 4 | source (HS2 Ltd analysis, not audited, evidence grade D) |
| `note` | Apply non-inflation shares to real (2019 prices) estimate growth | our approximation | assumption |

## Method assumptions and limitations

- Benefits are back-calculated: benefits = BCR x (cost to finish - cost to stop), using the low-end BCR of 1.5 (worst case). NAO gives the ratio, not the £ value.
- Worst case: the low-end BCR (1.5) and low-end cost to stop (£33bn) are used for both cost-to-finish cases (£46.8bn and £61.7bn).
- A price rise affects only its own share of the cost to finish: new cost = cost to finish x (1 + share x rise). ONS shares are used as upper bounds because they cover construction inputs only.
- Only rises above general inflation matter, because costs and the BCR are in real terms. Nominal price data are deflated with ONS CPI (the Green Book prefers the GDP deflator; the two are close over this period).
- Price rises are applied to the cost to finish only; the cost to stop is held fixed (worst case). The only scenario that changes the cost to stop is "Cost to stop without optimism bias".
- Scenarios are either repeats of past periods (materials 2019-2025, labour 2025, estimate growth 2020-2026, using its lower end) or our own choices (hypothetical crisis, estimate +15%, benefits -15%, the last supported by NAO (2026) Figure 6). Scenarios are plausible, not predictions.
- Limitations: the model is deterministic (one value per input) and does not spread costs over time or discount them; labour data cover one year only and come from a secondary source; the materials figure is from a secondary source and should be checked against DBT tables; NAO Figure 4 shares are an unaudited HS2 Ltd analysis.

## How to run

```bash
python hs2_model.py
```

The script writes `assumptions.csv`, `results.csv`, `whatif.csv`, `thresholds.csv`, and `drivers.csv`, plus the slide-ready charts `chart.png`, `sweep.png`, `whatif.png`, `whatif_main.png`, `drivers.png`, and `thresholds.png`, in the current directory. The what-if table shows each scenario's BCR and whether stopping is better for both cost cases. Its new "Cost to stop without optimism bias" scenario divides the stop cost by 1.66 while leaving benefits and finish costs unchanged; this is our A4 assumption, and gives BCRs of about 0.77 (case A) and 1.03 (case B). It requires pandas and matplotlib.

## Monitoring rule

The thresholds use case A and assume benefits fall by 15%, while leaving the base-case benefit input unchanged. The red threshold is the resulting switching value: the total-estimate percentage margin, or that margin divided by the materials or labour share for component-specific increases. Amber is half the red threshold. Continue below amber; at amber, re-test the BCR and prepare options such as a pause or smaller scope; at red, reopen the finish-or-stop decision.

`thresholds.png` shows these amber and red limits as traffic-light zones for the total estimate, materials above inflation, and labour above inflation.

## Cost growth drivers

NAO Figure 4 attributes estimate growth to underestimation (32%), inefficient delivery (23%), scope change (11%), and inflation (34%); HS2 Ltd's analysis is not audited and has evidence grade D. To compare non-price drivers with real estimate growth, the model divides each non-inflation share by their combined 66% share, then applies that proportion to the high and low real estimate growth figures respectively. These are approximate allocations, not audited causal estimates. The chart compares those ranges with the case A and B total-estimate switching limits.

AI use: Code drafted with GitHub Copilot from our specification; all outputs checked by hand against our own calculations.
