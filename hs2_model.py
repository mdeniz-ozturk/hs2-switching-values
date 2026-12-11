"""HS2 Phase 1: finish or stop? A switching-value model.

Question: how much could the cost of finishing HS2 Phase 1 rise before
stopping becomes better value than finishing?

The model runs in seven steps, one function each:

  1. load_inputs            read every number from data/inputs.csv
  2. switching_values       back-calculate the benefits and find how far the
                            cost to finish can rise before the BCR falls to 1
  3. real_increase          remove general inflation from price data
  4. compare_with_history   compare those limits with past real increases
  5. what_if_scenarios      recalculate the BCR under plausible futures
  6. monitoring_thresholds  amber and red lines for the monitoring rule
  7. cost_growth_drivers    split past estimate growth by NAO Figure 4 causes

Run:     python hs2_model.py
Output:  tables/*.csv, and charts/*.png drawn by charts.py
Units:   money in GBP billion; increases as fractions (0.15 = 15%).
"""

import math
import os

import pandas as pd

import charts

INPUT_FILE = os.path.join("data", "inputs.csv")
TABLES = "tables"


# 1. Inputs --------------------------------------------------------------

def load_inputs(path=INPUT_FILE):
    """Return a {name: value} dictionary from the inputs file."""
    table = pd.read_csv(path, float_precision="round_trip")
    return dict(zip(table["name"], table["value"].astype(float)))


def remaining_share(fall):
    """1 - fall, rounded to remove floating-point noise (1 - 0.15 = 0.85)."""
    return round(1 - fall, 6)


# 2. Switching values ----------------------------------------------------

def switching_values(cost_to_finish, inputs, benefit_fall=0.0):
    """How far costs can rise before finishing is no longer value for money.

    NAO publishes the BCR, not the benefits in pounds, so the benefits are
    back-calculated:
        benefits = BCR x (cost to finish - cost to stop)
    The money already spent is sunk: it is lost whether we finish or stop,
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
    and the share of benefits that remains. Then
        new cost to finish = cost to finish x (1 + share x rise + total rise)
        new BCR = benefits x share left / (new cost to finish - cost to stop)
    The cost to stop is held fixed.
    """
    benefits_left = remaining_share(inputs["benefit_fall_scenario"])
    scenarios = [
        # name, materials rise, labour rise, total rise, benefits left
        ("Base case", 0.0, 0.0, 0.0, 1.0),
        ("Materials repeat 2019-2025", materials_real, 0.0, 0.0, 1.0),
        ("Labour repeats 2025 for one year", 0.0, labour_real, 0.0, 1.0),
        ("Benefits fall 15%", 0.0, 0.0, 0.0, benefits_left),
        (
            "Benefits fall 15% and materials repeat",
            materials_real, 0.0, 0.0, benefits_left,
        ),
        (
            "Severe geopolitical shock",
            inputs["crisis_materials_real"],
            inputs["crisis_labour_real"],
            0.0,
            1.0,
        ),
        (
            "Total estimate +15%",
            0.0, 0.0, inputs["estimate_increase_scenario"], 1.0,
        ),
        ("2020-2026 estimate jump repeats", 0.0, 0.0, estimate_jump, 1.0),
    ]

    rows = []
    for name, materials, labour, total, benefits_factor in scenarios:
        row = {"Scenario": name}
        for case in ("A", "B"):
            new_cost = cases[case]["cost_to_finish"] * (
                1
                + inputs["share_materials"] * materials
                + inputs["share_labour"] * labour
                + total
            )
            benefits = cases[case]["benefits"] * benefits_factor
            bcr = benefits / (new_cost - inputs["cost_to_stop"])
            row[f"BCR case {case}"] = bcr
            row[f"Decision case {case}"] = (
                "stop is better" if bcr < 1.0 else "finish is better"
            )
        rows.append(row)
    return pd.DataFrame(rows)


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
    whatif = what_if_scenarios(
        inputs, cases, materials_real, labour_real, growth_lower
    ).round({"BCR case A": 2, "BCR case B": 2})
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

    charts.make_all_charts(
        cases, historical, inputs, whatif, thresholds, drivers
    )


if __name__ == "__main__":
    main()
