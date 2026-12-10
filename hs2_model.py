"""A small, transparent HS2 Phase 1 finish-or-stop switching-value model."""

import math

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import PercentFormatter


# Inputs are kept together so the sources and judgement calls are easy to inspect.
INPUTS = [
    {
        "name": "cost_to_finish_A",
        "value": 46.8,
        "unit": "GBP bn, 2025 prices, excluding future inflation",
        "source": "NAO (2026) High Speed Two reset",
        "type": "source",
    },
    {
        "name": "cost_to_finish_B",
        "value": 61.7,
        "unit": "GBP bn, 2025 prices, excluding future inflation",
        "source": "NAO (2026) High Speed Two reset",
        "type": "source",
    },
    {
        "name": "cost_to_stop",
        "value": 33.0,
        "unit": "GBP bn, low end of 33-58",
        "source": "HS2 Ltd (2026) HS2 cancellation cost advice",
        "type": "teammate placeholder (Prasad)",
    },
    {
        "name": "optimism_bias_cost_to_stop",
        "value": 0.66,
        "unit": "fraction",
        "source": "HS2 Ltd (2026) HS2 cancellation cost advice",
        "type": "source",
    },
    {
        "name": "bcr",
        "value": 1.5,
        "unit": "ratio, low end of 1.5-6.4",
        "source": "NAO (2026) Figure 6",
        "type": "assumption (worst case)",
    },
    {
        "name": "benefit_change",
        "value": 0.0,
        "unit": "fraction, e.g. -0.15",
        "source": "Teammate placeholder (Divya)",
        "type": "teammate placeholder (Divya)",
    },
    {
        "name": "share_materials",
        "value": 0.40,
        "unit": "fraction of project cost",
        "source": "ONS (2021) infrastructure weights 40.4",
        "type": "assumption (upper bound)",
    },
    {
        "name": "share_labour",
        "value": 0.475,
        "unit": "fraction of project cost",
        "source": "ONS (2021) infrastructure weights 47.5",
        "type": "assumption (upper bound)",
    },
    {
        "name": "materials_nominal_growth_2019_2025",
        "value": 0.39,
        "unit": "fraction",
        "source": "BCIS via Specification Online (Feb 2026)",
        "type": "source (secondary, to verify)",
    },
    {
        "name": "labour_nominal_growth_2025",
        "value": 0.064,
        "unit": "fraction",
        "source": "Turner & Townsend via Construction Management (Apr 2026)",
        "type": "source (secondary)",
    },
    {
        "name": "severe_materials_real",
        "value": 0.30,
        "unit": "fraction",
        "source": "our hypothetical scenario, following tutor feedback",
        "type": "assumption",
    },
    {
        "name": "severe_labour_real",
        "value": 0.10,
        "unit": "fraction",
        "source": "our hypothetical scenario, following tutor feedback",
        "type": "assumption",
    },
    {
        "name": "cpi_2019",
        "value": 107.8,
        "unit": "index points",
        "source": "ONS CPI D7BT",
        "type": "source",
    },
    {
        "name": "cpi_2024",
        "value": 133.9,
        "unit": "index points",
        "source": "ONS CPI D7BT",
        "type": "source",
    },
    {
        "name": "cpi_2025",
        "value": 138.4,
        "unit": "index points",
        "source": "ONS CPI D7BT",
        "type": "source",
    },
    {
        "name": "estimate_2020_low",
        "value": 35,
        "unit": "GBP bn, 2019 prices",
        "source": "NAO (2026) para 2.4",
        "type": "source",
    },
    {
        "name": "estimate_2020_high",
        "value": 45,
        "unit": "GBP bn, 2019 prices",
        "source": "NAO (2026) para 2.4",
        "type": "source",
    },
    {
        "name": "estimate_2026_low",
        "value": 70.9,
        "unit": "GBP bn, 2019 prices",
        "source": "NAO (2026) para 2.4",
        "type": "source",
    },
    {
        "name": "estimate_2026_high",
        "value": 82.2,
        "unit": "GBP bn, 2019 prices",
        "source": "NAO (2026) para 2.4",
        "type": "source",
    },
    {
        "name": "driver_underestimation",
        "value": 0.32,
        "unit": "share",
        "source": "NAO (2026) Figure 4",
        "type": "source (HS2 Ltd analysis, not audited, evidence grade D)",
    },
    {
        "name": "driver_inefficient_delivery",
        "value": 0.23,
        "unit": "share",
        "source": "NAO (2026) Figure 4",
        "type": "source (HS2 Ltd analysis, not audited, evidence grade D)",
    },
    {
        "name": "driver_scope_change",
        "value": 0.11,
        "unit": "share",
        "source": "NAO (2026) Figure 4",
        "type": "source (HS2 Ltd analysis, not audited, evidence grade D)",
    },
    {
        "name": "driver_inflation",
        "value": 0.34,
        "unit": "share",
        "source": "NAO (2026) Figure 4",
        "type": "source (HS2 Ltd analysis, not audited, evidence grade D)",
    },
    {
        "name": "note",
        "value": (
            "We apply the non-inflation shares to the real (2019 prices) "
            "estimate growth."
        ),
        "unit": "method note",
        "source": "our approximation",
        "type": "assumption",
    },
]


NAVY = "#003A65"
BLUE = "#0073BC"
LIGHT_BLUE = "#8ED8F8"
RED = "#C60C30"
TEAL = "#00A39B"
DARK = "#051435"
SOURCE_LINE = "Sources: NAO (2026), ONS, DBT/BCIS. Our calculation."


def main():
    inputs = {item["name"]: item["value"] for item in INPUTS}
    pd.DataFrame(INPUTS).to_csv("assumptions.csv", index=False)

    materials_real = (
        (1 + inputs["materials_nominal_growth_2019_2025"])
        / (inputs["cpi_2025"] / inputs["cpi_2019"])
        - 1
    )
    labour_real = (
        (1 + inputs["labour_nominal_growth_2025"])
        / (inputs["cpi_2025"] / inputs["cpi_2024"])
        - 1
    )
    estimate_growth_low = (
        inputs["estimate_2026_low"] / inputs["estimate_2020_low"] - 1
    )
    estimate_growth_high = (
        inputs["estimate_2026_high"] / inputs["estimate_2020_high"] - 1
    )
    estimate_range = (
        min(estimate_growth_low, estimate_growth_high),
        max(estimate_growth_low, estimate_growth_high),
    )
    historical = {
        "Materials": materials_real,
        "Labour": labour_real,
        "Total estimate": estimate_range,
    }

    cases = {}
    for label, cost_key in (
        ("A", "cost_to_finish_A"),
        ("B", "cost_to_finish_B"),
    ):
        cost_to_finish = inputs[cost_key]
        extra_cost = cost_to_finish - inputs["cost_to_stop"]
        benefits = (
            inputs["bcr"] * extra_cost * (1 + inputs["benefit_change"])
        )
        max_cost_to_finish = benefits + inputs["cost_to_stop"]
        margin_gbp = max_cost_to_finish - cost_to_finish
        margin_pct = margin_gbp / cost_to_finish
        limit_materials = margin_pct / inputs["share_materials"]
        limit_labour = margin_pct / inputs["share_labour"]
        limit_total_estimate = margin_pct
        years_to_labour_limit = math.log1p(limit_labour) / math.log1p(
            labour_real
        )
        cases[label] = {
            "cost_to_finish": cost_to_finish,
            "benefits": benefits,
            "margin_pct": margin_pct,
            "limit_materials": limit_materials,
            "limit_labour": limit_labour,
            "limit_total_estimate": limit_total_estimate,
            "years_to_labour_limit": years_to_labour_limit,
        }

    rows = []
    for driver, historical_increase in historical.items():
        limit_key = {
            "Materials": "limit_materials",
            "Labour": "limit_labour",
            "Total estimate": "limit_total_estimate",
        }[driver]
        historical_low = (
            historical_increase[0]
            if isinstance(historical_increase, tuple)
            else historical_increase
        )
        historical_label = (
            f"{historical_increase[0]:.0%}-{historical_increase[1]:.0%}"
            if isinstance(historical_increase, tuple)
            else f"{historical_increase:.1%}"
        )
        rows.append(
            {
                "Driver": driver,
                "Limit case A": f"{cases['A'][limit_key]:.1%}",
                "Limit case B": f"{cases['B'][limit_key]:.1%}",
                "Historical real increase": historical_label,
                "Verdict": (
                    "unlikely"
                    if historical_low < cases["A"][limit_key]
                    else "possible"
                ),
            }
        )

    results = pd.DataFrame(rows)
    print(results.to_string(index=False))
    results.to_csv("results.csv", index=False)
    print(
        "\nYears to labour limit: "
        f"case A {cases['A']['years_to_labour_limit']:.1f}, "
        f"case B {cases['B']['years_to_labour_limit']:.1f}"
    )

    whatif = make_whatif_table(
        inputs,
        cases,
        materials_real,
        labour_real,
        estimate_growth_high,
    ).round(
        {"BCR case A": 2, "BCR case B": 2}
    )
    print("\nWhat-if BCR scenarios")
    print(whatif.to_string(index=False))
    whatif.to_csv("whatif.csv", index=False, float_format="%.2f")

    thresholds = make_thresholds(inputs, cases["A"])
    print("\nMonitoring thresholds (benefits fall 15%)")
    print(thresholds.to_string(index=False))
    thresholds.to_csv("thresholds.csv", index=False)

    drivers = make_driver_table(
        inputs,
        estimate_growth_low,
        estimate_growth_high,
        cases,
    )
    print("\nCost growth drivers")
    ratio_columns = [
        "Share of non-inflation causes",
        "Equivalent real growth low",
        "Equivalent real growth high",
        "Limit case A",
        "Limit case B",
    ]
    formatted_drivers = drivers.copy()
    for column in ratio_columns:
        formatted_drivers[column] = formatted_drivers[column].map(
            lambda value: f"{value:.1%}"
        )
    print(formatted_drivers.to_string(index=False))
    formatted_drivers.to_csv("drivers.csv", index=False)

    make_chart(cases, historical)
    make_sweep(cases["A"], inputs)
    make_whatif_chart(whatif)
    make_driver_chart(drivers, cases)
    make_thresholds_chart(thresholds)
    make_whatif_main_chart(whatif)


def make_chart(cases, historical):
    drivers = ["Materials", "Labour", "Total estimate"]
    y_positions = list(range(len(drivers)))
    bar_height = 0.22
    offsets = [-bar_height, 0, bar_height]
    limit_colors = {"A": NAVY, "B": BLUE}
    plt.rcParams.update(
        {
            "font.family": ["Arial", "DejaVu Sans"],
            "font.size": 14,
            "text.color": DARK,
            "axes.labelcolor": DARK,
            "xtick.color": DARK,
            "ytick.color": DARK,
        }
    )
    fig, axis = plt.subplots(
        figsize=(12, 6.75), facecolor="white", layout="constrained"
    )
    axis.set_facecolor("white")
    for case_index, case in enumerate(("A", "B")):
        values = [
            cases[case][
                {
                    "Materials": "limit_materials",
                    "Labour": "limit_labour",
                    "Total estimate": "limit_total_estimate",
                }[driver]
            ]
            * 100
            for driver in drivers
        ]
        positions = [position + offsets[case_index] for position in y_positions]
        axis.barh(
            positions,
            values,
            height=bar_height,
            color=limit_colors[case],
            label=(
                "Limit (cost to finish £46.8bn)"
                if case == "A"
                else "Limit (cost to finish £61.7bn)"
            ),
        )
        for position, value in zip(positions, values):
            axis.text(
                value + 1,
                position,
                f"{value:.1f}%",
                va="center",
                fontsize=12,
                color=DARK,
            )

    historical_values = [
        historical[driver]
        if isinstance(historical[driver], tuple)
        else (historical[driver], historical[driver])
        for driver in drivers
    ]
    historical_midpoints = [
        (low + high) * 50 for low, high in historical_values
    ]
    historical_positions = [
        position + offsets[2] for position in y_positions
    ]
    axis.barh(
        historical_positions[:2],
        historical_midpoints[:2],
        height=bar_height,
        color=RED,
        label="Historical real increase",
    )
    total_low, total_high = historical_values[2]
    total_error = (total_high - total_low) * 50
    axis.barh(
        [historical_positions[2]],
        [historical_midpoints[2]],
        xerr=[[total_error], [total_error]],
        height=bar_height,
        color=RED,
        capsize=4,
        label="_nolegend_",
    )
    for position, (low, high) in zip(historical_positions, historical_values):
        label = f"{low:.0%}-{high:.0%}" if low != high else f"{low:.1%}"
        axis.text(
            high * 100 + 1,
            position,
            label,
            va="center",
            fontsize=12,
            color=DARK,
        )

    axis.set_yticks(y_positions)
    axis.set_yticklabels(drivers)
    axis.invert_yaxis()
    axis.set_xlabel("Real cost increase (%)", fontsize=14, color=DARK)
    axis.set_title("HS2 finish-cost increase thresholds", color=DARK)
    axis.tick_params(axis="both", labelsize=13, colors=DARK)
    axis.set_xlim(0, 115)
    axis.grid(axis="x", color="#D9DEE5", linewidth=0.8)
    axis.set_axisbelow(True)
    style_axis(axis)
    axis.legend(loc="upper right", frameon=False, fontsize=12)
    add_source_line(fig)
    fig.savefig("chart.png", dpi=200, facecolor="white")
    plt.close(fig)


def make_whatif_table(
    inputs, cases, materials_real, labour_real, estimate_growth
):
    scenarios = [
        ("Base case", 0.0, 0.0, 0.0, 1.0),
        ("Materials repeat 2019-2025", materials_real, 0.0, 0.0, 1.0),
        ("Labour repeats 2025 for one year", 0.0, labour_real, 0.0, 1.0),
        ("Benefits fall 15%", 0.0, 0.0, 0.0, 0.85),
        (
            "Benefits fall 15% and materials repeat",
            materials_real,
            0.0,
            0.0,
            0.85,
        ),
        (
            "Severe geopolitical shock",
            inputs["severe_materials_real"],
            inputs["severe_labour_real"],
            0.0,
            1.0,
            1.0,
        ),
        (
            "Cost to stop without optimism bias",
            0.0,
            0.0,
            0.0,
            1.0,
            1 / (1 + inputs["optimism_bias_cost_to_stop"]),
        ),
        ("Total estimate +15%", 0.0, 0.0, 0.15, 1.0, 1.0),
        (
            "2020-2026 estimate jump repeats",
            0.0,
            0.0,
            estimate_growth,
            1.0,
            1.0,
        ),
    ]
    scenarios = [
        scenario + (1.0,) if len(scenario) == 5 else scenario
        for scenario in scenarios
    ]

    rows = []
    for (
        name,
        materials_increase,
        labour_increase,
        total_increase,
        benefit_factor,
        cost_to_stop_factor,
    ) in scenarios:
        row = {"Scenario": name}
        for case in ("A", "B"):
            cost = cases[case]["cost_to_finish"] * (
                1
                + inputs["share_materials"] * materials_increase
                + inputs["share_labour"] * labour_increase
                + total_increase
            )
            benefits = cases[case]["benefits"] * benefit_factor
            scenario_cost_to_stop = (
                inputs["cost_to_stop"] * cost_to_stop_factor
            )
            denominator = cost - scenario_cost_to_stop
            new_bcr = benefits / denominator
            row[f"BCR case {case}"] = new_bcr
            row[f"Decision case {case}"] = (
                "stop is better" if new_bcr < 1.0 else "finish is better"
            )
        rows.append(row)
    return pd.DataFrame(rows)


def make_sweep(case, inputs):
    increases = [step / 1000 for step in range(0, 601, 5)]
    baseline_benefits = case["benefits"]
    baseline_cost = case["cost_to_finish"]
    cost_stop = inputs["cost_to_stop"]

    def bcr_over_increases(share, total_cost_increase=False):
        ratios = []
        for increase in increases:
            multiplier = (
                1 + increase
                if total_cost_increase
                else 1 + share * increase
            )
            ratios.append(
                baseline_benefits / (baseline_cost * multiplier - cost_stop)
            )
        return ratios

    plt.rcParams.update(
        {
            "font.family": ["Arial", "DejaVu Sans"],
            "font.size": 14,
            "text.color": DARK,
            "axes.labelcolor": DARK,
            "xtick.color": DARK,
            "ytick.color": DARK,
        }
    )
    fig, axis = plt.subplots(
        figsize=(12, 6.75), facecolor="white", layout="constrained"
    )
    axis.set_facecolor("white")
    axis.plot(
        increases,
        bcr_over_increases(inputs["share_materials"]),
        color=BLUE,
        linewidth=2.5,
        label="Materials only",
    )
    axis.plot(
        increases,
        bcr_over_increases(inputs["share_labour"]),
        color=TEAL,
        linewidth=2.5,
        label="Labour only",
    )
    axis.plot(
        increases,
        bcr_over_increases(1.0, total_cost_increase=True),
        color=RED,
        linewidth=2.5,
        label="Total estimate",
    )
    crossing_points = {
        "Materials only": case["margin_pct"] / inputs["share_materials"],
        "Labour only": case["margin_pct"] / inputs["share_labour"],
        "Total estimate": case["margin_pct"],
    }
    crossing_colors = {
        "Materials only": BLUE,
        "Labour only": TEAL,
        "Total estimate": RED,
    }
    axis.axhline(
        1.0,
        color=DARK,
        linestyle="--",
        linewidth=1.5,
        label="Below this line, stopping is better",
    )
    for driver, increase in crossing_points.items():
        axis.vlines(
            increase,
            0,
            1.0,
            color=crossing_colors[driver],
            linestyle=":",
            linewidth=1.8,
        )
        axis.text(
            increase + 0.006,
            0.02,
            f"{increase:.0%}",
            transform=axis.get_xaxis_transform(),
            ha="left",
            va="bottom",
            fontsize=12,
            color=crossing_colors[driver],
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.0},
        )
    axis.set_xlim(0, 0.60)
    axis.set_ylim(bottom=0)
    axis.set_xlabel("Real increase (%)", fontsize=14, color=DARK)
    axis.set_ylabel("Benefit-cost ratio (BCR)", fontsize=14, color=DARK)
    axis.set_title(
        "How far can costs rise before stopping is better? "
        "(cost to finish £46.8bn)",
        color=DARK,
    )
    axis.xaxis.set_major_formatter(PercentFormatter(xmax=1.0))
    axis.tick_params(axis="both", labelsize=13, colors=DARK)
    axis.grid(axis="y", color="#D9DEE5", linewidth=0.8)
    axis.set_axisbelow(True)
    style_axis(axis)
    axis.legend(loc="upper right", frameon=False, fontsize=12)
    add_source_line(fig)
    fig.savefig("sweep.png", dpi=200, facecolor="white")
    plt.close(fig)


def make_thresholds(inputs, base_case):
    benefit_change = -0.15
    reduced_benefits = base_case["benefits"] * (1 + benefit_change)
    max_cost_to_finish = reduced_benefits + inputs["cost_to_stop"]
    margin_pct = (
        max_cost_to_finish - base_case["cost_to_finish"]
    ) / base_case["cost_to_finish"]
    red_thresholds = {
        "Total estimate": margin_pct,
        "Materials": margin_pct / inputs["share_materials"],
        "Labour": margin_pct / inputs["share_labour"],
    }
    action = (
        "Below amber: Continue; at amber: Re-test BCR and prepare options "
        "(pause or smaller scope); at red: Reopen the finish-or-stop decision"
    )
    return pd.DataFrame(
        [
            {
                "Indicator": indicator,
                "Amber threshold": f"{threshold / 2:.1%}",
                "Red threshold": f"{threshold:.1%}",
                "Action": action,
            }
            for indicator, threshold in red_thresholds.items()
        ]
    )


def make_driver_table(inputs, estimate_growth_low, estimate_growth_high, cases):
    non_inflation_total = (
        inputs["driver_underestimation"]
        + inputs["driver_inefficient_delivery"]
        + inputs["driver_scope_change"]
    )
    drivers = [
        ("Underestimation", inputs["driver_underestimation"]),
        ("Inefficient delivery", inputs["driver_inefficient_delivery"]),
        ("Scope change", inputs["driver_scope_change"]),
    ]
    rows = []
    for name, driver_share in drivers:
        share_of_real_growth = driver_share / non_inflation_total
        growth_low = share_of_real_growth * estimate_growth_high
        growth_high = share_of_real_growth * estimate_growth_low
        lower = min(growth_low, growth_high)
        upper = max(growth_low, growth_high)
        if lower > cases["B"]["limit_total_estimate"]:
            verdict = "above both limits"
        elif upper >= cases["A"]["limit_total_estimate"]:
            verdict = "around case A limit"
        else:
            verdict = "below both limits"
        rows.append(
            {
                "Driver": name,
                "Share of non-inflation causes": share_of_real_growth,
                "Equivalent real growth low": growth_low,
                "Equivalent real growth high": growth_high,
                "Limit case A": cases["A"]["limit_total_estimate"],
                "Limit case B": cases["B"]["limit_total_estimate"],
                "Verdict": verdict,
            }
        )
    return pd.DataFrame(rows)


def make_whatif_chart(whatif):
    plt.rcParams.update(
        {
            "font.family": ["Arial", "DejaVu Sans"],
            "font.size": 14,
            "text.color": DARK,
            "axes.labelcolor": DARK,
            "xtick.color": DARK,
            "ytick.color": DARK,
        }
    )
    scenarios = whatif["Scenario"].tolist()
    y_positions = list(range(len(scenarios)))
    bar_height = 0.34
    offsets = [-bar_height / 2, bar_height / 2]
    fig, axis = plt.subplots(
        figsize=(12, 6.75), facecolor="white", layout="constrained"
    )
    axis.set_facecolor("white")

    for case_index, case in enumerate(("A", "B")):
        values = whatif[f"BCR case {case}"].tolist()
        positions = [
            position + offsets[case_index] for position in y_positions
        ]
        colors = [
            RED if value < 1.0 else (NAVY if case == "A" else BLUE)
            for value in values
        ]
        axis.barh(
            positions,
            values,
            height=bar_height,
            color=colors,
            label=f"Case {case}",
        )
        for position, value in zip(positions, values):
            label_x = 1.025 if value < 1.0 else value + 0.025
            axis.text(
                label_x,
                position,
                f"{value:.2f}",
                va="center",
                fontsize=12,
                color=DARK,
            )

    axis.axvline(
        1.0,
        color=DARK,
        linestyle="--",
        linewidth=1.5,
        label="Below 1.0: stopping is better",
    )
    axis.set_yticks(y_positions)
    axis.set_yticklabels(scenarios)
    axis.invert_yaxis()
    axis.set_xlabel("Benefit-cost ratio (BCR)", fontsize=14, color=DARK)
    axis.set_title("What if...? BCR under each scenario", color=DARK)
    axis.tick_params(axis="both", labelsize=13, colors=DARK)
    axis.set_xlim(0, max(1.75, max(whatif["BCR case B"]) + 0.2))
    axis.grid(axis="x", color="#D9DEE5", linewidth=0.8)
    axis.set_axisbelow(True)
    style_axis(axis)
    axis.legend(loc="lower right", frameon=False, fontsize=12)
    add_source_line(fig)
    fig.savefig("whatif.png", dpi=200, facecolor="white")
    plt.close(fig)


def make_driver_chart(drivers, cases):
    plt.rcParams.update(
        {
            "font.family": ["Arial", "DejaVu Sans"],
            "font.size": 14,
            "text.color": DARK,
            "axes.labelcolor": DARK,
            "xtick.color": DARK,
            "ytick.color": DARK,
        }
    )
    names = drivers["Driver"].tolist()
    lows = [
        min(low, high)
        for low, high in zip(
            drivers["Equivalent real growth low"],
            drivers["Equivalent real growth high"],
        )
    ]
    highs = [
        max(low, high)
        for low, high in zip(
            drivers["Equivalent real growth low"],
            drivers["Equivalent real growth high"],
        )
    ]
    midpoints = [(low + high) / 2 for low, high in zip(lows, highs)]
    errors = [
        [middle - low for middle, low in zip(midpoints, lows)],
        [high - middle for high, middle in zip(highs, midpoints)],
    ]
    y_positions = list(range(len(names)))
    fig, axis = plt.subplots(
        figsize=(12, 6.75), facecolor="white", layout="constrained"
    )
    axis.set_facecolor("white")
    axis.barh(
        y_positions,
        midpoints,
        xerr=errors,
        height=0.48,
        color=BLUE,
        capsize=5,
        label="Equivalent real growth range",
    )
    for position, low, high in zip(y_positions, lows, highs):
        axis.text(
            high + 0.01,
            position,
            f"{low:.1%}-{high:.1%}",
            va="center",
            fontsize=12,
            color=DARK,
        )

    for case, color in (("A", NAVY), ("B", BLUE)):
        limit = cases[case]["limit_total_estimate"]
        axis.axvline(
            limit,
            color=color,
            linestyle="--",
            linewidth=1.8,
            label=f"Case {case} limit ({limit:.1%})",
        )

    axis.set_yticks(y_positions)
    axis.set_yticklabels(names)
    axis.invert_yaxis()
    axis.set_xlabel("Equivalent real growth (%)", fontsize=14, color=DARK)
    axis.set_title(
        "Why did the total nearly double? Non-price causes vs our limits",
        color=DARK,
    )
    axis.xaxis.set_major_formatter(PercentFormatter(xmax=1.0))
    axis.tick_params(axis="both", labelsize=13, colors=DARK)
    axis.grid(axis="x", color="#D9DEE5", linewidth=0.8)
    axis.set_axisbelow(True)
    axis.set_xlim(left=0, right=max(highs) + 0.15)
    style_axis(axis)
    axis.legend(loc="lower right", frameon=False, fontsize=12)
    add_source_line(fig)
    fig.savefig("drivers.png", dpi=200, facecolor="white")
    plt.close(fig)


def make_thresholds_chart(thresholds):
    indicator_names = {
        "Total estimate": "Cost to finish estimate",
        "Materials": "Materials above inflation",
        "Labour": "Labour above inflation",
    }
    threshold_values = {
        row["Indicator"]: (
            float(row["Amber threshold"].rstrip("%")) / 100,
            float(row["Red threshold"].rstrip("%")) / 100,
        )
        for row in thresholds.to_dict("records")
    }
    bands = [
        ("Cost to finish estimate", *threshold_values["Total estimate"]),
        ("Materials above inflation", *threshold_values["Materials"]),
        ("Labour above inflation", *threshold_values["Labour"]),
    ]
    axis_max = 0.25
    green = TEAL
    amber = "#FDC82F"

    plt.rcParams.update(
        {
            "font.family": ["Arial", "DejaVu Sans"],
            "font.size": 14,
            "text.color": DARK,
            "axes.labelcolor": DARK,
            "xtick.color": DARK,
            "ytick.color": DARK,
        }
    )
    fig, axis = plt.subplots(figsize=(12, 6.75), facecolor="white")
    axis.set_facecolor("white")

    for position, (indicator, amber_threshold, red_threshold) in enumerate(bands):
        axis.barh(
            [position],
            [amber_threshold],
            left=[0],
            height=0.58,
            color=green,
        )
        axis.barh(
            [position],
            [red_threshold - amber_threshold],
            left=[amber_threshold],
            height=0.58,
            color=amber,
        )
        axis.barh(
            [position],
            [axis_max - red_threshold],
            left=[red_threshold],
            height=0.58,
            color=RED,
        )
        axis.text(
            amber_threshold,
            position,
            f"{amber_threshold:.1%}",
            ha="center",
            va="center",
            fontsize=12,
            color=DARK,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5},
        )
        axis.text(
            red_threshold,
            position,
            f"{red_threshold:.1%}",
            ha="center",
            va="center",
            fontsize=12,
            color=DARK,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5},
        )

    top_amber, top_red = bands[0][1:]
    zone_labels = [
        (top_amber / 2, "Continue"),
        ((top_amber + top_red) / 2, "Re-test and prepare\noptions"),
        ((top_red + axis_max) / 2, "Reopen the decision"),
    ]
    for x_position, label in zone_labels:
        axis.text(
            x_position,
            -0.45,
            label,
            ha="center",
            va="bottom",
            fontsize=12,
            color=DARK,
            clip_on=False,
        )

    axis.set_yticks(range(len(bands)))
    axis.set_yticklabels([indicator_names.get(name, name) for name, _, _ in bands])
    axis.invert_yaxis()
    axis.set_ylim(2.5, -0.85)
    axis.set_xlim(0, axis_max)
    axis.xaxis.set_major_formatter(PercentFormatter(xmax=1.0))
    axis.set_xlabel("Real increase from today (%)", fontsize=14, color=DARK)
    axis.set_title("Monitoring rule: when to reopen the decision", color=DARK)
    axis.tick_params(axis="both", labelsize=13, colors=DARK)
    axis.grid(axis="x", color="#D9DEE5", linewidth=0.8)
    axis.set_axisbelow(True)
    style_axis(axis)
    fig.text(
        0.01,
        0.012,
        "Our calculation. Red = switching value if benefits also fall 15% "
        "(NAO Fig. 6 suggests they already have). Amber = half.",
        ha="left",
        va="bottom",
        fontsize=10,
        color=DARK,
    )
    fig.tight_layout(rect=(0, 0.075, 1, 0.98))
    fig.savefig("thresholds.png", dpi=200, facecolor="white")
    plt.close(fig)


def make_whatif_main_chart(whatif):
    scenario_labels = {
        "Base case": "Today",
        "Labour repeats 2025 for one year": "Labour costs rise again (like 2025)",
        "Materials repeat 2019-2025": "Material prices rise again (like 2019-25)",
        "Benefits fall 15%": "Benefits 15% lower",
        "Benefits fall 15% and materials repeat": "Benefits lower + materials rise",
        "Total estimate +15%": "Cost estimate +15%",
        "Severe geopolitical shock": (
            "Hypothetical crisis (materials +30%, labour +10%)"
        ),
        "Cost to stop without optimism bias": (
            "Cost to stop lower (no optimism bias)"
        ),
        "2020-2026 estimate jump repeats": (
            "Estimate jumps again (like 2020-26)"
        ),
    }
    scenario_colors = {
        "Base case": NAVY,
        "Labour repeats 2025 for one year": BLUE,
        "Materials repeat 2019-2025": BLUE,
        "Benefits fall 15%": TEAL,
        "Benefits fall 15% and materials repeat": TEAL,
        "Severe geopolitical shock": "#FDC82F",
        "Cost to stop without optimism bias": "#7F8C9A",
        "Total estimate +15%": RED,
        "2020-2026 estimate jump repeats": RED,
    }

    chart_data = whatif.copy()
    chart_data["Short label"] = chart_data["Scenario"].map(scenario_labels)
    chart_data = chart_data.sort_values("BCR case A", ascending=False)
    y_positions = list(range(len(chart_data)))

    plt.rcParams.update(
        {
            "font.family": ["Arial", "DejaVu Sans"],
            "font.size": 14,
            "text.color": DARK,
            "axes.labelcolor": DARK,
            "xtick.color": DARK,
            "ytick.color": DARK,
        }
    )
    fig, axis = plt.subplots(
        figsize=(12, 6.75), facecolor="white", layout="constrained"
    )
    axis.set_facecolor("white")

    x_max = 1.75
    axis.axvspan(0, 1.0, color=RED, alpha=0.08, zorder=0)
    axis.barh(
        y_positions,
        chart_data["BCR case A"],
        height=0.56,
        color=[scenario_colors[name] for name in chart_data["Scenario"]],
        zorder=2,
    )
    axis.scatter(
        chart_data["BCR case B"],
        y_positions,
        marker="D",
        s=42,
        color=DARK,
        zorder=4,
    )

    for position, value, case_b_value in zip(
        y_positions,
        chart_data["BCR case A"],
        chart_data["BCR case B"],
    ):
        label_color = (
            DARK
            if chart_data.iloc[position]["Scenario"] == "Severe geopolitical shock"
            else "white"
        )
        axis.text(
            value - 0.02,
            position,
            f"{value:.2f}",
            ha="right",
            va="center",
            fontsize=12,
            fontweight="bold",
            color=label_color,
            zorder=5,
        )

    axis.axvline(1.0, color=DARK, linestyle="--", linewidth=1.5, zorder=3)
    axis.text(
        0.04,
        0.015,
        "Stopping is better",
        transform=axis.transAxes,
        ha="left",
        va="bottom",
        fontsize=12,
        color=RED,
    )
    axis.set_yticks(y_positions)
    axis.set_yticklabels(chart_data["Short label"])
    axis.invert_yaxis()
    axis.set_xlim(0, x_max)
    axis.set_xlabel("Benefit-cost ratio (BCR)", fontsize=14, color=DARK)
    fig.suptitle(
        "What flips the decision? (worst case: cost to finish £46.8bn)",
        color=DARK,
        y=0.98,
    )
    axis.tick_params(axis="both", labelsize=13, colors=DARK)
    axis.grid(axis="x", color="#D9DEE5", linewidth=0.8, zorder=1)
    axis.set_axisbelow(True)
    style_axis(axis)

    legend_handles = [
        Patch(facecolor=BLUE, label="Price"),
        Patch(facecolor=TEAL, label="Benefits"),
        Patch(facecolor="#FDC82F", label="Hypothetical crisis"),
        Patch(facecolor="#7F8C9A", label="Cost to stop"),
        Patch(facecolor=RED, label="Estimate and delivery"),
        Line2D(
            [0],
            [0],
            marker="D",
            color="none",
            markerfacecolor=DARK,
            markeredgecolor=DARK,
            label="Case B (£61.7bn)",
        ),
    ]
    axis.legend(
        handles=legend_handles,
        loc="lower right",
        bbox_to_anchor=(0.99, 0.04),
        frameon=False,
        fontsize=9,
    )
    fig.text(
        0.01,
        0.005,
        "Our calculation. Sources: NAO (2026), ONS, DBT/BCIS, HS2 Ltd (2026).",
        ha="left",
        va="bottom",
        fontsize=10,
        color=DARK,
    )
    fig.savefig("whatif_main.png", dpi=200, facecolor="white")
    plt.close(fig)


def style_axis(axis):
    axis.spines["top"].set_visible(False)
    axis.spines["right"].set_visible(False)
    axis.spines["left"].set_color(DARK)
    axis.spines["bottom"].set_color(DARK)


def add_source_line(fig):
    fig.text(
        0.01,
        0.005,
        SOURCE_LINE,
        ha="left",
        va="bottom",
        fontsize=10,
        color=DARK,
    )


if __name__ == "__main__":
    main()
