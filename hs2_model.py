"""HS2 Phase 1: finish or stop? A switching-value model.

Question: how much could the cost of finishing HS2 Phase 1 rise before
stopping becomes better value than finishing?

The model runs in nine steps. Steps 1-7 are the group work; steps 8-9 and the
"no optimism bias" scenario were added for the individual report.

  1. load_inputs            read every number from data/inputs.csv
  2. switching_values       back-calculate the benefits and find how far the
                            cost to finish can rise before the BCR falls to 1
  3. real_increase          remove general inflation from price data
  4. compare_with_history   compare those limits with past real increases
  5. what_if_scenarios      recalculate the BCR under plausible futures
  6. monitoring_thresholds  amber and red lines for the monitoring rule
  7. cost_growth_drivers    split past estimate growth by NAO Figure 4 causes
  8. report_switching_values  one table of limits: cost to finish, cost to stop,
                            benefits in total and by type
  9. checks                 Euston threshold, and case A with case B's benefits

Run:     python hs2_model.py
Output:  tables/*.csv, and charts/*.png drawn by charts.py
Units:   money in GBP billion; increases as fractions (0.15 = 15%).
"""

import math
import os

import pandas as pd

import charts

INPUT_FILE = os.path.join("data", "inputs.csv")
BENEFITS_FILE = os.path.join("data", "benefits.csv")
TABLES = "tables"


# 1. Inputs --------------------------------------------------------------

def load_inputs(path=INPUT_FILE):
    """Return a {name: value} dictionary from the inputs file."""
    table = pd.read_csv(path, float_precision="round_trip")
    return dict(zip(table["name"], table["value"].astype(float)))


def load_benefit_shares(path=BENEFITS_FILE):
    """Return a {benefit type: share of the total} dictionary.

    The values are DfT's 2020 figures for Phase One (present value, 2015
    prices). Only the shares are used, so the price base does not matter,
    but the model assumes the mix of benefits has not changed since 2020.
    """
    table = pd.read_csv(path)
    return dict(zip(table["group"], table["value_gbp_m"] / table["value_gbp_m"].sum()))


def remaining_share(fall):
    """1 - fall, rounded to remove floating-point noise (1 - 0.15 = 0.85)."""
    return round(1 - fall, 6)


# 2. Switching values ----------------------------------------------------

def switching_values(cost_to_finish, inputs, benefit_fall=0.0):
    """How far costs can rise before finishing is no longer value for money.

    NAO publishes the BCR, not the benefits in pounds, so the benefits are
    back-calculated:
        benefits = BCR x (cost to finish - cost to stop)
    The money already spent is sunk: it is lost whether HS2 is finished or stopped,
    so it does not enter the comparison.

    The BCR falls to 1 when cost to finish = benefits + cost to stop, so the
    safety margin (the switching value for the total cost) is
        margin = (benefits + cost to stop - cost to finish) / cost to finish

    A price rise only affects its own share of the cost, so
        limit for one cost item = margin / its share
    """
    cost_to_stop = inputs["cost_to_stop"]
    benefits = (
        inputs["bcr"]
        * (cost_to_finish - cost_to_stop)
        * remaining_share(benefit_fall)
    )
    margin = (benefits + cost_to_stop - cost_to_finish) / cost_to_finish
    return {
        "cost_to_finish": cost_to_finish,
        "benefits": benefits,
        "margin_pct": margin,
        "limit_total_estimate": margin,
        "limit_materials": margin / inputs["share_materials"],
        "limit_labour": margin / inputs["share_labour"],
    }


# 3. Real terms ----------------------------------------------------------

def real_increase(nominal_increase, cpi_start, cpi_end):
    """Price rise above general inflation.

    The cost to finish and the BCR exclude future inflation, and general
    inflation raises costs and benefits together, so only the part of a
    price rise above inflation can change the decision.

    Divide, do not subtract, because prices compound. For example,
    materials +39% while CPI +28.4% gives 1.39 / 1.284 - 1 = +8.3%.
    """
    return (1 + nominal_increase) / (cpi_end / cpi_start) - 1


# 4. Limits compared with history ----------------------------------------

def compare_with_history(cases, historical):
    """Table of the limits for cases A and B against past real increases.

    The verdict compares case A (the tighter limit) with the lower end of
    the historical range.
    """
    limit_keys = {
        "Materials": "limit_materials",
        "Labour": "limit_labour",
        "Total estimate": "limit_total_estimate",
    }
    rows = []
    for driver, past in historical.items():
        key = limit_keys[driver]
        if isinstance(past, tuple):
            past_low = past[0]
            past_label = f"{past[0]:.0%}-{past[1]:.0%}"
        else:
            past_low = past
            past_label = f"{past:.1%}"
        rows.append(
            {
                "Driver": driver,
                "Limit case A": f"{cases['A'][key]:.1%}",
                "Limit case B": f"{cases['B'][key]:.1%}",
                "Historical real increase": past_label,
                "Verdict": (
                    "unlikely" if past_low < cases["A"][key] else "possible"
                ),
            }
        )
    return pd.DataFrame(rows)


# 5. What-if scenarios ---------------------------------------------------

def what_if_scenarios(inputs, cases, materials_real, labour_real, estimate_jump):
    """BCR for cases A and B under each scenario.

    Each scenario sets: materials rise and labour rise (both real, applied
    to their cost shares), total estimate rise (applied to the whole cost),
    the share of benefits that remains, and the cost to stop. Then
        new cost to finish = cost to finish x (1 + share x rise + total rise)
        new BCR = benefits x share left / (new cost to finish - cost to stop)
    The cost to stop is held fixed, except in scenarios 8 and 9, which take
    out the 66% optimism bias: 33 / 1.66 = 19.9.

    Scenario 10 of the report (remove Euston) has no BCR, because nobody has
    published Euston's share of the benefits. See checks() for its threshold.

    Returns the results and, for Appendix A2, the values behind each BCR.
    """
    stop = inputs["cost_to_stop"]
    stop_no_bias = stop / (1 + inputs["optimism_bias_cost_to_stop"])
    benefits_left = remaining_share(inputs["benefit_fall_scenario"])
    crisis_materials = inputs["crisis_materials_real"]
    crisis_labour = inputs["crisis_labour_real"]
    scenarios = [
        # name (as in Table 5 of the report), materials rise, labour rise,
        # total rise, benefits left, cost to stop. The number is the position.
        ("Base case", 0.0, 0.0, 0.0, 1.0, stop),
        ("Material cost increase repeat", materials_real, 0.0, 0.0, 1.0, stop),
        ("Labour cost increase repeat", 0.0, labour_real, 0.0, 1.0, stop),
        ("Benefits fall", 0.0, 0.0, 0.0, benefits_left, stop),
        ("Hypothetical: 1st + 3rd", materials_real, 0.0, 0.0, benefits_left, stop),
        (
            "Hypothetical supply crisis",
            crisis_materials, crisis_labour, 0.0, 1.0, stop,
        ),
        (
            "Budget estimation increase",
            0.0, 0.0, inputs["estimate_increase_scenario"], 1.0, stop,
        ),
        ("Budget estimation spike", 0.0, 0.0, estimate_jump, 1.0, stop),
        ("No optimism bias in cost to stop", 0.0, 0.0, 0.0, 1.0, stop_no_bias),
        ("Hypothetical: 3rd + 8th", 0.0, 0.0, 0.0, benefits_left, stop_no_bias),
    ]

    rows = []
    details = []
    for number, scenario in enumerate(scenarios):
        name, materials, labour, total, benefits_factor, cost_to_stop = scenario
        row = {"No.": number, "Scenario": name}
        detail = {"No.": number, "Scenario": name, "Cost to stop": cost_to_stop}
        for case in ("A", "B"):
            new_cost = cases[case]["cost_to_finish"] * (
                1
                + inputs["share_materials"] * materials
                + inputs["share_labour"] * labour
                + total
            )
            benefits = cases[case]["benefits"] * benefits_factor
            bcr = benefits / (new_cost - cost_to_stop)
            row[f"BCR case {case}"] = bcr
            row[f"Decision case {case}"] = (
                "stop is better" if bcr < 1.0 else "finish is better"
            )
            detail[f"Cost to finish {case}"] = new_cost
            detail[f"Benefits {case}"] = benefits
            detail[f"BCR {case}"] = bcr
        rows.append(row)
        details.append(detail)
    return pd.DataFrame(rows), pd.DataFrame(details)


# 6. Monitoring rule -----------------------------------------------------

def monitoring_thresholds(inputs):
    """Amber and red thresholds for the monitoring rule.

    Red is the case A switching value when benefits are already 15% lower
    (NAO Figure 6 suggests they are). Amber is a fixed fraction of red
    (half), to give time to prepare options before red is reached.
    """
    reduced = switching_values(
        inputs["cost_to_finish_A"], inputs, inputs["benefit_fall_scenario"]
    )
    red_lines = {
        "Total estimate": reduced["limit_total_estimate"],
        "Materials": reduced["limit_materials"],
        "Labour": reduced["limit_labour"],
    }
    action = (
        "Below amber: Continue; at amber: Re-test BCR and prepare options "
        "(pause or smaller scope); at red: Reopen the finish-or-stop decision"
    )
    return pd.DataFrame(
        [
            {
                "Indicator": indicator,
                "Amber threshold": f"{red * inputs['amber_fraction']:.1%}",
                "Red threshold": f"{red:.1%}",
                "Action": action,
            }
            for indicator, red in red_lines.items()
        ]
    )


# 7. Cost growth drivers -------------------------------------------------

def cost_growth_drivers(inputs, growth_lower, growth_upper, cases):
    """Split the real 2020-2026 estimate growth across NAO Figure 4 causes.

    NAO Figure 4 gives each cause's share of the cost increase; 66% is not
    inflation. Each non-inflation share is divided by that 66% and applied
    to the real estimate growth (+83% to +103%), then compared with the
    switching values. This is an approximation, not an audited split.
    """
    causes = [
        ("Underestimation", inputs["driver_underestimation"]),
        ("Inefficient delivery", inputs["driver_inefficient_delivery"]),
        ("Scope change", inputs["driver_scope_change"]),
    ]
    non_inflation_total = sum(share for _, share in causes)
    limit_a = cases["A"]["limit_total_estimate"]
    limit_b = cases["B"]["limit_total_estimate"]

    rows = []
    for name, share in causes:
        share_of_growth = share / non_inflation_total
        growth_low = share_of_growth * growth_lower
        growth_high = share_of_growth * growth_upper
        if growth_low > limit_b:
            verdict = "above both limits"
        elif growth_high >= limit_a:
            verdict = "around case A limit"
        else:
            verdict = "below both limits"
        rows.append(
            {
                "Driver": name,
                "Share of non-inflation causes": share_of_growth,
                "Equivalent real growth low": growth_low,
                "Equivalent real growth high": growth_high,
                "Limit case A": limit_a,
                "Limit case B": limit_b,
                "Verdict": verdict,
            }
        )
    return pd.DataFrame(rows)


# 8. Switching values used in the report ---------------------------------

def report_switching_values(inputs, cases, benefit_shares):
    """How far each input can move before stopping becomes better value.

        cost to finish:  margin (step 2)
        cost to stop:    lowest value = cost to finish - benefits
        benefits:        margin = 1 - 1 / BCR
        benefit type:    benefit margin / its share of the benefits

    A limit above 100% means that losing the whole benefit type would not
    flip the decision on its own.
    """
    benefit_margin = 1 - 1 / inputs["bcr"]
    stop = inputs["cost_to_stop"]
    rows = []

    def add(name, value_a, value_b):
        rows.append({"Input": name, "Case A": value_a, "Case B": value_b})

    add("Cost to finish", cases["A"]["margin_pct"], cases["B"]["margin_pct"])
    add("Materials", cases["A"]["limit_materials"], cases["B"]["limit_materials"])
    add("Labour", cases["A"]["limit_labour"], cases["B"]["limit_labour"])
    lowest_stop = {
        case: cases[case]["cost_to_finish"] - cases[case]["benefits"]
        for case in ("A", "B")
    }
    # Everything else in the ONS weights, mainly plant hire (weight 12.1)
    rest = 1 - inputs["share_materials"] - inputs["share_labour"]
    add("All other items", *(cases[c]["margin_pct"] / rest for c in ("A", "B")))
    add("Cost to stop", *(lowest_stop[c] / stop - 1 for c in ("A", "B")))
    add("Benefits (total)", -benefit_margin, -benefit_margin)
    for name, share in benefit_shares.items():
        if share > 0:
            add(f"Benefits: {name}", -benefit_margin / share, -benefit_margin / share)
    return pd.DataFrame(rows), lowest_stop


def benefit_losses(inputs, benefit_shares):
    """BCR if one benefit type is lost completely and nothing else changes.

        BCR = 1.5 x (1 - share of the benefit)

    The result is the same for both cases, because both start from 1.5.
    """
    rows = [
        {
            "Benefit": name,
            "Share": share,
            "BCR if lost": inputs["bcr"] * (1 - share),
        }
        for name, share in benefit_shares.items()
        if share > 0
    ]
    return pd.DataFrame(rows)


# 9. Checks --------------------------------------------------------------

def checks(inputs, cases, lowest_stop):
    """Results that do not fit the tables above.

    Euston: cutting it saves the public funding still needed, so it pays only
    if Euston adds less than funding / benefits of the total benefits. The
    cost of closing the Euston site is not known and is left out.

    Case A with case B's benefits: NAO does not say which cost goes with the
    BCR of 1.5, so the model uses it for both and the two cases imply
    different benefits. This check shows how cautious case A is.
    """
    saving = inputs["euston_public_funding"]
    extra_a = cases["A"]["cost_to_finish"] - inputs["cost_to_stop"]
    rows = [
        ("Benefits, GBP bn", cases["A"]["benefits"], cases["B"]["benefits"]),
        ("Lowest cost to stop, GBP bn", lowest_stop["A"], lowest_stop["B"]),
        (
            "Euston pays to cut if it adds less than (share of benefits)",
            saving / cases["A"]["benefits"],
            saving / cases["B"]["benefits"],
        ),
        (
            "BCR if case B's benefits apply to both cases",
            cases["B"]["benefits"] / extra_a,
            inputs["bcr"],
        ),
    ]
    return pd.DataFrame(rows, columns=["Check", "Case A", "Case B"])


# Run everything ---------------------------------------------------------

def main():
    os.makedirs(TABLES, exist_ok=True)
    inputs = load_inputs()

    # Step 2: switching values for both ends of the cost-to-finish range
    cases = {
        "A": switching_values(inputs["cost_to_finish_A"], inputs),
        "B": switching_values(inputs["cost_to_finish_B"], inputs),
    }

    # Step 3: historical increases in real terms
    materials_real = real_increase(
        inputs["materials_nominal_growth_2019_2025"],
        inputs["cpi_2019"],
        inputs["cpi_2025"],
    )
    labour_real = real_increase(
        inputs["labour_nominal_growth_2025"],
        inputs["cpi_2024"],
        inputs["cpi_2025"],
    )
    # Both estimates are in 2019 prices, so this growth is already real.
    growth_from_low_ends = (
        inputs["estimate_2026_low"] / inputs["estimate_2020_low"] - 1
    )
    growth_from_high_ends = (
        inputs["estimate_2026_high"] / inputs["estimate_2020_high"] - 1
    )
    growth_lower = min(growth_from_low_ends, growth_from_high_ends)
    growth_upper = max(growth_from_low_ends, growth_from_high_ends)
    historical = {
        "Materials": materials_real,
        "Labour": labour_real,
        "Total estimate": (growth_lower, growth_upper),
    }

    # Step 4
    results = compare_with_history(cases, historical)
    results.to_csv(os.path.join(TABLES, "results.csv"), index=False)
    print(results.to_string(index=False))
    for case in ("A", "B"):
        years = math.log1p(cases[case]["limit_labour"]) / math.log1p(
            labour_real
        )
        print(
            "Years of 2025-style labour rises to reach the limit, "
            f"case {case}: {years:.1f}"
        )

    # Step 5 (the estimate-jump scenario uses the lower end, to be cautious)
    whatif, details = what_if_scenarios(
        inputs, cases, materials_real, labour_real, growth_lower
    )
    details.round(2).to_csv(
        os.path.join(TABLES, "scenario_details.csv"), index=False
    )
    whatif = whatif.round({"BCR case A": 2, "BCR case B": 2})
    whatif.to_csv(
        os.path.join(TABLES, "whatif.csv"), index=False, float_format="%.2f"
    )
    print("\nWhat-if BCR scenarios")
    print(whatif.to_string(index=False))

    # Step 6
    thresholds = monitoring_thresholds(inputs)
    thresholds.to_csv(os.path.join(TABLES, "thresholds.csv"), index=False)
    print("\nMonitoring thresholds (benefits 15% lower)")
    print(thresholds.to_string(index=False))

    # Step 7
    drivers = cost_growth_drivers(inputs, growth_lower, growth_upper, cases)
    drivers_table = drivers.copy()
    for column in drivers_table.columns:
        if column not in ("Driver", "Verdict"):
            drivers_table[column] = drivers_table[column].map(
                lambda value: f"{value:.1%}"
            )
    drivers_table.to_csv(os.path.join(TABLES, "drivers.csv"), index=False)
    print("\nCost growth drivers")
    print(drivers_table.to_string(index=False))

    # Step 8
    benefit_shares = load_benefit_shares()
    limits, lowest_stop = report_switching_values(inputs, cases, benefit_shares)
    losses = benefit_losses(inputs, benefit_shares)
    losses.to_csv(
        os.path.join(TABLES, "benefit_losses.csv"),
        index=False,
        float_format="%.3f",
    )
    print("\nBCR if one benefit type is lost completely")
    print(losses.to_string(index=False, float_format="%.3f"))

    limits_table = limits.copy()
    for column in ("Case A", "Case B"):
        limits_table[column] = limits_table[column].map(
            lambda value: f"{value:+.1%}"
        )
    limits_table.to_csv(
        os.path.join(TABLES, "switching_values.csv"), index=False
    )
    print("\nSwitching values")
    print(limits_table.to_string(index=False))

    # Step 9
    check_table = checks(inputs, cases, lowest_stop)
    check_table.to_csv(
        os.path.join(TABLES, "checks.csv"), index=False, float_format="%.3f"
    )
    print("\nChecks")
    print(check_table.to_string(index=False, float_format="%.3f"))

    charts.make_all_charts(
        cases, historical, inputs, whatif, thresholds, drivers
    )


if __name__ == "__main__":
    main()
