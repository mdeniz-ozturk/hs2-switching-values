# Finish or stop HS2? A switching-value stress test

A small, transparent model that asks **how much the cost of finishing HS2 Phase 1 could rise before stopping becomes better value than finishing**, tests that limit against plausible futures, and turns the result into a monitoring rule.

Part of the Group EM-03 presentation for CEG8732 *Industry, Sustainable Systems and Professionalism*, Newcastle University, December 2026. Model by Mehmet Deniz Öztürk.

| | |
|---|---|
| **Question** | How far can costs rise before finishing HS2 Phase 1 is no longer value for money? |
| **Method** | Switching values, as required by the Green Book (HM Treasury, 2026), plus what-if scenarios |
| **Finding** | Material and labour price rises are unlikely to flip the decision. Growth in the cost estimate itself could. |
| **Answer** | Finish, but reopen the decision if the cost-to-finish estimate rises more than **8.1%** in real terms (about £50.6bn), with an early warning at **4.1%** (about £48.7bn). First check: the new cost baseline in spring 2027. |

---

## 1. Why this question

HS2 Phase 1's cost estimate nearly doubled between 2020 and 2026, from £35–45bn to £70.9–82.2bn in 2019 prices (NAO, 2026). About £40.9bn has already been spent, and the government is resetting the programme, with a new cost baseline due in spring 2027 (NAO, 2026).

So the useful question is no longer "was HS2 a good idea?" but "from today, is finishing still better than stopping, and what would have to happen for that to change?"

Our tutor's feedback was that costs are dynamic: material prices rose after the pandemic and could rise again, for example in a geopolitical crisis. So the model does not stop at one answer. It stress-tests the answer.

## 2. Method

```mermaid
flowchart LR
    A[Official figures<br/>NAO, HS2 Ltd, ONS] --> B[Back-calculate<br/>benefits]
    B --> C[Switching values<br/>how far costs can rise]
    C --> D[Compare with<br/>past real increases]
    C --> E[What-if<br/>scenarios]
    C --> F[Monitoring rule<br/>amber and red lines]
```

**Step 1. Compare finishing with stopping.** Money already spent is sunk: it is lost either way, so it is left out. The decision compares the benefits of finishing with the *extra* cost of finishing instead of stopping:

> BCR = benefits ÷ (cost to finish − cost to stop)

**Step 2. Back-calculate the benefits.** NAO publishes the BCR but not the benefits in pounds, so:

> benefits = BCR × (cost to finish − cost to stop) = 1.5 × (46.8 − 33) = **£20.7bn** (case A)

**Step 3. Find the switching value.** The BCR falls to 1 when the cost to finish equals benefits plus the cost to stop (20.7 + 33 = £53.7bn):

> margin = (benefits + cost to stop − cost to finish) ÷ cost to finish = 6.9 ÷ 46.8 = **14.7%** (case A)

**Step 4. Limits for each cost item.** A price rise only affects its own share of the cost, so materials (40% of the cost) would have to rise 14.7% ÷ 0.40 = **36.9%** to push the total up by 14.7%.

**Step 5. Remove general inflation.** The cost to finish and the BCR exclude future inflation, and general inflation raises costs and benefits together. Only rises above inflation matter:

> real increase = (1 + nominal increase) ÷ (CPI end ÷ CPI start) − 1<br>
> Materials 2019–2025: 1.39 ÷ (138.4 ÷ 107.8) − 1 = **+8.3%**

**Step 6. What-if scenarios.** Each scenario changes one thing (or two) and recalculates the BCR:

> new cost to finish = cost to finish × (1 + share × real increase) &nbsp;&nbsp;(for price rises)<br>
> new BCR = benefits ÷ (new cost to finish − cost to stop)

**Step 7. Monitoring rule.** The red line is the switching value when benefits are already 15% lower; amber is half of red.

Every calculation is done for both ends of the official cost-to-finish range: **case A** (£46.8bn, the tighter margin and so the worst case) and **case B** (£61.7bn).

## 3. Results

### Price rises are far from the limits; estimate growth is not

| Cost driver | Limit, case A | Limit, case B | Past real increase | Verdict |
|---|---:|---:|---:|---|
| Materials | 36.9% | 58.1% | 8.3% (2019–2025) | unlikely |
| Labour | 31.0% | 49.0% | 2.9% (2025) | unlikely |
| Total cost estimate | 14.7% | 23.3% | 83–103% (2020–2026) | possible |

### Stress test

![Stress test: BCR under each scenario](charts/stress_test.png)

The number in each bar is the BCR for case A; the diamond is case B. Left of the dashed line, stopping is better.

| Scenario | BCR case A | BCR case B |
|---|---:|---:|
| Today | 1.50 | 1.50 |
| Labour rises again, like 2025 | 1.43 | 1.46 |
| Materials rise again, like 2019–2025 | 1.35 | 1.40 |
| Benefits 15% lower | 1.27 | 1.27 |
| Benefits 15% lower and materials rise | 1.15 | 1.19 |
| Cost estimate +15% | **0.99** | 1.13 |
| Hypothetical crisis (materials +30%, labour +10% real) | **0.96** | 1.10 |
| Estimate jumps again, like 2020–2026 (+83%) | **0.39** | **0.54** |

Prices and benefits on their own do not flip the decision. A severe crisis or renewed growth in the estimate does.

### Why the estimate is the main risk

NAO Figure 4 (an HS2 Ltd analysis) attributes the recent cost increase to underestimation (32%), inefficient delivery (23%), scope change (11%) and inflation (34%). So **66% of the increase was not inflation**: the cost grew because there was more work and it was done less efficiently, not mainly because prices rose (NAO, 2026). Splitting the real 2020–2026 growth across these causes, underestimation alone (+40% to +50%) and inefficient delivery alone (+29% to +36%) would each exceed both switching values. See `charts/extra/cost_drivers.png`.

### Our answer: a decision with a stop condition

![Monitoring rule: amber and red thresholds](charts/monitoring_rule.png)

| Indicator (real increase from today) | Amber: re-test and prepare options | Red: reopen the decision |
|---|---:|---:|
| Cost-to-finish estimate | 4.1% (≈ £48.7bn) | 8.1% (≈ £50.6bn) |
| Materials above inflation | 10.1% | 20.3% |
| Labour above inflation | 8.5% | 17.1% |

**How the red line is calculated (case A, benefits 15% lower):** benefits 20.7 × 0.85 = £17.6bn → the BCR reaches 1 at 17.6 + 33 = £50.6bn → (50.6 − 46.8) ÷ 46.8 = **8.1%**. Materials: 8.1 ÷ 0.40 = 20.3%. Labour: 8.1 ÷ 0.475 = 17.1%.

Red does not mean "stop automatically". It means the finish, stop or smaller-scope options must be compared again with the new numbers. The Department for Transport would apply the rule, starting with HS2 Ltd's new cost baseline in spring 2027.

## 4. Assumptions

The presentation slides refer to these as S1–S5.

| | Assumption | Why | If it is wrong |
|---|---|---|---|
| **S1** | **Worst case.** Lowest official BCR (1.5) and lowest cost to stop (£33bn), for both ends of the cost-to-finish range. | If finishing still wins in the worst case, it wins in every case. | Real margins are wider, so our limits are cautious. |
| **S2** | **Cost shares.** Materials at most 40% and labour at most 47.5% of the cost to finish (ONS, 2021). | These weights cover construction inputs only; HS2 also has design, land and management costs. | The real shares are lower, so the real limits are higher. Hillebrandt (1984) gives about 35% for materials as a cross-check. |
| **S3** | **Real terms.** Only rises above general inflation (ONS CPI) count. | The cost to finish and the BCR exclude future inflation; general inflation moves costs and benefits together. | The Green Book prefers the GDP deflator; the two were close over this period. |
| **S4** | **Scenarios.** Past repeats (materials 2019–2025, labour 2025, estimate growth 2020–2026 at its lower end) and our own choices (crisis: materials +30%, labour +10% real; estimate +15%; benefits −15%, supported by NAO Figure 6). | Plausible futures, not predictions (CEG8732 L03). The crisis follows tutor feedback and does not need to be realistic. | Each scenario is a one-off change of a chosen size; a different size would give a different BCR. |
| **S5** | **Monitoring thresholds.** Red = case A switching value with benefits 15% lower. Amber = half of red (our choice). Measured in real terms from today's estimate (2025 prices). | Starts from the situation NAO describes today and gives time to prepare before red. | A different amber fraction changes only the warning time, not the red line. |

Other simplifications: the cost to stop and the benefits are held fixed (except in the benefit scenarios), and the model uses the published BCR rather than rebuilding the appraisal.

## 5. Inputs

All inputs are in [`data/inputs.csv`](data/inputs.csv), each with its unit, description, source and type. The main ones:

| Input | Value | Source |
|---|---:|---|
| Cost to finish (case A / case B) | £46.8bn / £61.7bn, 2025 prices | NAO (2026) |
| Cost to stop (low end of £33–58bn) | £33bn | HS2 Ltd (2026) |
| BCR (low end of 1.5–6.4) | 1.5 | NAO (2026), Figure 6 |
| Cost shares: materials / labour | 40% / 47.5% | ONS (2021) |
| Material prices, 2019–2025 (nominal) | +39% | Specification Online (2026), citing BCIS |
| Labour costs, 2025 (nominal) | +6.4% | Patel (2026) |
| CPI 2019 / 2024 / 2025 | 107.8 / 133.9 / 138.4 | ONS (2026) |
| Cost estimate 2020 → 2026, 2019 prices | £35–45bn → £70.9–82.2bn | NAO (2026), para 2.4 |
| Causes of cost growth | 32% / 23% / 11% / 34% | NAO (2026), Figure 4 |

To test a different assumption, change a value in `data/inputs.csv` and run the model again.

## 6. Limitations and next steps

- **Simple model.** One value per input, and no timing or discounting of costs. A Monte Carlo simulation would show the probability of crossing each line (CEG8732 L07).
- **Weak data points.** The labour figure covers one year and the materials figure comes from a secondary source; both should be checked against official DBT and ONS series.
- **Owner's forecasts.** The cost, BCR and Figure 4 figures come from HS2 Ltd and DfT, and NAO notes that Figure 4 is not audited, so we rate this evidence grade D (L09).
- **Discount rate.** The published BCR uses the previous 3.5% discount rate; HM Treasury has since lowered it to 3.0% (HM Treasury, 2026b).
- **Next steps (individual report):** smaller cuts within the project, such as removing stations, and environmental and social effects, not only cost.

## 7. Repository

```
README.md          this page
hs2_model.py       the calculations, in seven commented steps
charts.py          draws the charts from the results
data/inputs.csv    every input, with its source
tables/            results: results, whatif, thresholds, drivers
charts/            slide charts: stress_test, monitoring_rule
charts/extra/      backup charts: limits_vs_history, bcr_sweep, cost_drivers
```

**Run it:**

```bash
pip install pandas matplotlib
python hs2_model.py
```

The script prints the results and rewrites everything in `tables/` and `charts/`.

## 8. Links to CEG8732

- **Switching values** are the Green Book's sensitivity test: "the values that a key assumption would need to change to, in order to make an option no longer value for money" (HM Treasury, 2026a).
- **Scenarios** are plausible futures, not predictions (L03).
- **The monitoring rule** follows the observational method: monitor against thresholds set in advance and act when one is crossed (L07). It also fills the Monitoring step of ROAMEF (S07).
- **"A decision without a stop condition is a hope"** (L09).

## 9. Use of AI

The code was drafted with GitHub Copilot from our written specification. Every output was checked by hand against our own calculations, and the charts were corrected where needed. The human set the method and assumptions and validated the results; the AI wrote code to that specification (CEG8732 L09).

## References

High Speed Two (HS2) Ltd (2026) *HS2 cancellation cost advice*. 19 May. Available at: https://www.gov.uk/government/publications/hs2-cancellation-cost-advice (Accessed: 11 December 2026).

Hillebrandt, P.M. (1984) *Analysis of the British construction industry*. London: Macmillan.

HM Treasury (2026a) *The Green Book (2026)*. London: HM Treasury. Available at: https://www.gov.uk/government/publications/the-green-book-appraisal-and-evaluation-in-central-government/the-green-book-2026 (Accessed: 11 December 2026).

HM Treasury (2026b) *Green Book discount rate review: HM Treasury response*. London: HM Treasury. Available at: https://www.gov.uk/government/publications/green-book-discount-rate-review-2026/green-book-discount-rate-review-hm-treasury-response (Accessed: 11 December 2026).

National Audit Office (2026) *High Speed Two reset*. HC 52, Session 2026–27. London: NAO. Available at: https://www.nao.org.uk/reports/high-speed-two-reset/ (Accessed: 11 December 2026).

Newcastle University (2026) *CEG8732 Industry, Sustainable Systems and Professionalism: lectures L03, L07, L09 and seminar S07*. Unpublished lecture material.

Office for National Statistics (2021) *Price movements in construction materials and plant hire, UK: 2019 to 2021*. 20 October. Available at: https://www.ons.gov.uk/economy/inflationandpriceindices/articles/pricemovementsinconstructionmaterialsandplanthireuk/2019to2021 (Accessed: 11 December 2026).

Office for National Statistics (2026) *CPI index 00: all items 2015=100 (D7BT)*. Available at: https://www.ons.gov.uk/economy/inflationandpriceindices/timeseries/d7bt/mm23 (Accessed: 11 December 2026).

Patel, N. (2026) 'How wage growth is driving construction cost inflation', *Construction Management*, 2 April. Available at: https://constructionmanagement.co.uk/how-wage-growth-is-driving-construction-cost-inflation/ (Accessed: 11 December 2026).

Specification Online (2026) 'Annual construction material prices more than double in 20 years', 9 February. Available at: https://specificationonline.co.uk/articles/2026-02-09/bcis/annual-construction-material-prices-more-than-double-in-20-years (Accessed: 11 December 2026).
