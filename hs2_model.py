"""A small, transparent HS2 Phase 1 finish-or-stop switching-value model."""

import math

import matplotlib.pyplot as plt
import pandas as pd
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
    )
    print("\nWhat-if BCR scenarios")
    print(whatif.to_string(index=False))
    whatif.to_csv("whatif.csv", index=False)

    make_chart(cases, historical)
    make_sweep(cases["A"], inputs)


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
        ),
        ("Total estimate +15%", 0.0, 0.0, 0.15, 1.0),
        ("2020-2026 estimate jump repeats", 0.0, 0.0, estimate_growth, 1.0),
    ]

    rows = []
    for (
        name,
        materials_increase,
        labour_increase,
        total_increase,
        benefit_factor,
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
            denominator = cost - inputs["cost_to_stop"]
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
    axis.axhline(
        1.0,
        color=DARK,
        linestyle="--",
        linewidth=1.5,
        label="Below this line, stopping is better",
    )
    axis.set_xlim(0, 0.60)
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
