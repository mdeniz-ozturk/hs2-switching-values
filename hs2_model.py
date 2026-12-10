"""A small, transparent HS2 Phase 1 finish-or-stop switching-value model."""

import math

import matplotlib.pyplot as plt
import pandas as pd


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

    make_chart(cases, historical)


def make_chart(cases, historical):
    drivers = ["Materials", "Labour", "Total estimate"]
    y_positions = list(range(len(drivers)))
    bar_height = 0.22
    offsets = [-bar_height, 0, bar_height]
    colors = ["#3973ac", "#e08b36", "#4b9560"]

    fig, axis = plt.subplots(figsize=(10, 5.5))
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
            color=colors[case_index],
            label=(
                "Limit (cost to finish £46.8bn)"
                if case == "A"
                else "Limit (cost to finish £61.7bn)"
            ),
        )
        for position, value in zip(positions, values):
            axis.text(value + 1, position, f"{value:.1f}%", va="center")

    historical_values = [
        historical[driver]
        if isinstance(historical[driver], tuple)
        else (historical[driver], historical[driver])
        for driver in drivers
    ]
    historical_midpoints = [
        (low + high) * 50 for low, high in historical_values
    ]
    historical_errors = [
        [(high - low) * 50 for low, high in historical_values],
        [(high - low) * 50 for low, high in historical_values],
    ]
    historical_positions = [
        position + offsets[2] for position in y_positions
    ]
    axis.barh(
        historical_positions,
        historical_midpoints,
        xerr=historical_errors,
        height=bar_height,
        color=colors[2],
        capsize=4,
        label="Historical real increase",
    )
    for position, (low, high) in zip(historical_positions, historical_values):
        label = f"{low:.0%}-{high:.0%}" if low != high else f"{low:.1%}"
        axis.text(high * 100 + 1, position, label, va="center")

    axis.set_yticks(y_positions)
    axis.set_yticklabels(drivers)
    axis.invert_yaxis()
    axis.set_xlabel("Increase (%)")
    axis.set_title("What would flip the decision to finish HS2?")
    axis.set_xlim(0, 115)
    axis.grid(axis="x", linestyle=":", alpha=0.5)
    axis.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig("chart.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
