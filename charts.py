"""Charts for the HS2 switching-value model.

hs2_model.py does the calculations; this file only draws them.
Main charts are saved to charts/, backup charts to charts/extra/.
Charts carry no title: the caption in the report or README does that job.
"""

import os

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import PercentFormatter

CHARTS = "charts"
EXTRA = os.path.join("charts", "extra")

# Newcastle University palette
NAVY = "#003A65"
BLUE = "#0073BC"
LIGHT_BLUE = "#8ED8F8"
RED = "#C60C30"
TEAL = "#00A39B"
DARK = "#051435"
GREY = "#5B6B7F"
SOURCE_LINE = "Sources: NAO (2026), ONS, DBT. Author's calculation."


def make_all_charts(cases, historical, inputs, whatif, thresholds, drivers):
    """Draw every chart from the model results."""
    for folder in (CHARTS, EXTRA):
        os.makedirs(folder, exist_ok=True)
    # Report charts
    break_even_chart(cases, inputs, thresholds)
    sensitivity_chart(whatif, cases, inputs)
    monitoring_rule_chart(thresholds)
    limits_vs_history_chart(cases, historical)
    # Backup charts
    bcr_sweep_chart(cases["A"], inputs)
    cost_drivers_chart(drivers, cases)


def break_even_chart(cases, inputs, thresholds):
    """Report chart: cost rise and benefit fall together.

    Each line joins the points where the BCR is exactly 1:
        cost rise = ((1 - fall) x benefits + cost to stop) / cost to finish - 1
    Below a line finishing is better value; above it stopping is.
    """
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
    stop = inputs["cost_to_stop"]
    limit_fall = 1 - 1 / inputs["bcr"]

    def break_even(case, fall):
        data = cases[case]
        return ((1 - fall) * data["benefits"] + stop) / data["cost_to_finish"] - 1

    fig, axis = plt.subplots(
        figsize=(12, 6.75), facecolor="white", layout="constrained"
    )
    falls = [0, limit_fall]
    line_a = [break_even("A", fall) for fall in falls]
    line_b = [break_even("B", fall) for fall in falls]
    axis.fill_between(falls, 0, line_a, color=TEAL, alpha=0.18, linewidth=0)
    axis.fill_between(falls, line_a, line_b, color="#FDC82F", alpha=0.28, linewidth=0)
    axis.fill_between(falls, line_b, 0.28, color=RED, alpha=0.10, linewidth=0)
    axis.axvspan(limit_fall, 0.40, color=RED, alpha=0.10, linewidth=0)
    axis.plot(falls, line_a, color=NAVY, linewidth=2.8)
    axis.plot(falls, line_b, color=BLUE, linewidth=2.8)

    axis.text(0.02, 0.02, "Finishing is better in both cases", fontsize=14)
    axis.text(0.036, 0.158, "Depends on\nthe case", fontsize=13, va="center")
    axis.text(0.235, 0.17, "Stopping is better in both cases", fontsize=14, color=RED)
    axis.annotate(
        f"Case A (£{cases['A']['cost_to_finish']:.1f}bn): +{line_a[0]:.1%}",
        (0.006, 0.088), xytext=(0, 0), textcoords="offset points",
        color=NAVY, fontweight="bold", fontsize=13,
    )
    axis.annotate(
        f"Case B (£{cases['B']['cost_to_finish']:.1f}bn): +{line_b[0]:.1%}",
        (0, line_b[0]), xytext=(14, 4), textcoords="offset points",
        color=BLUE, fontweight="bold", fontsize=13,
    )
    fall = inputs["benefit_fall_scenario"]
    red = break_even("A", fall)
    amber = red * inputs["amber_fraction"]
    for value, colour, label, offset, side in (
        (red, RED, f"Red: +{red:.1%}", (-10, -20), "right"),
        (amber, "#FDC82F", f"Amber: +{amber:.1%}", (12, -5), "left"),
    ):
        axis.scatter([fall], [value], s=120, color=colour, edgecolor=DARK, zorder=5)
        axis.annotate(
            label, (fall, value), xytext=offset, textcoords="offset points",
            fontsize=13, ha=side,
        )
    axis.annotate(
        f"−{limit_fall:.1%}", (limit_fall, 0), xytext=(6, 8),
        textcoords="offset points", fontsize=13, fontweight="bold",
    )
    axis.set_xlim(0, 0.40)
    axis.set_ylim(0, 0.28)
    axis.xaxis.set_major_formatter(PercentFormatter(xmax=1.0, decimals=0))
    axis.yaxis.set_major_formatter(PercentFormatter(xmax=1.0, decimals=0))
    axis.set_xlabel("Fall in benefits", fontsize=14)
    axis.set_ylabel("Real rise in cost to finish", fontsize=14)
    axis.tick_params(axis="both", labelsize=13)
    style_axis(axis)
    fig.savefig(
        os.path.join(CHARTS, "break_even.png"), dpi=200, facecolor="white"
    )
    plt.close(fig)


def sensitivity_chart(whatif, cases, inputs):
    """Report chart: BCR under all ten scenarios of Table 5, cases A and B.

    Scenario 10 (remove Euston) has no single BCR, because Euston's share of
    the benefits is not published, so its row shows the threshold as text.
    """
    # Numbers are those of Table 5 in the report
    scenario_labels = {
        0: "Today (worst-case BCR selected)",
        1: "1. Materials +8.3%",
        2: "2. Labour +2.9%",
        3: "3. Benefits −15%",
        4: "4. Benefits −15%, materials +8.3%",
        5: "5. Supply crisis",
        6: "6. Total cost +15%",
        7: "7. Total cost +83%",
        8: "8. Cost to stop £19.9bn",
        9: "9. Benefits −15%, cost to stop £19.9bn",
    }
    scenario_colors = {
        0: NAVY, 1: BLUE, 2: BLUE, 3: TEAL, 4: TEAL,
        5: "#FDC82F", 6: RED, 7: RED, 8: GREY, 9: GREY,
    }

    chart_data = whatif.copy()
    chart_data["Short label"] = chart_data["No."].map(scenario_labels)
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
        color=[scenario_colors[number] for number in chart_data["No."]],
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
            if chart_data.iloc[position]["No."] == 5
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
        0.98,
        len(chart_data) - 1,
        "Stopping is better",
        ha="right",
        va="center",
        fontsize=12,
        color=RED,
    )
    saving = inputs["euston_public_funding"]
    euston_row = len(chart_data)
    # White strip: this row has no BCR, so the zones do not apply to it
    axis.axhspan(euston_row - 0.45, euston_row + 0.6, color="white", zorder=3.5)
    axis.text(
        0.02,
        euston_row,
        "No single BCR. Better value only if Euston adds less than "
        f"{saving / cases['A']['benefits']:.1%} (case A)\n"
        f"or {saving / cases['B']['benefits']:.1%} (case B) of the total benefits",
        va="center",
        fontsize=11,
        color=DARK,
        zorder=5,
    )
    axis.set_yticks(y_positions + [euston_row])
    axis.set_yticklabels(list(chart_data["Short label"]) + ["10. Without Euston"])
    axis.set_ylim(-0.6, euston_row + 0.6)
    axis.invert_yaxis()
    axis.set_xlim(0, x_max)
    axis.set_xlabel("Benefit-cost ratio (BCR)", fontsize=14, color=DARK)
    axis.tick_params(axis="both", labelsize=13, colors=DARK)
    axis.grid(axis="x", color="#D9DEE5", linewidth=0.8, zorder=1)
    axis.set_axisbelow(True)
    style_axis(axis)

    legend_handles = [
        Patch(facecolor=BLUE, label="Price"),
        Patch(facecolor=TEAL, label="Benefits"),
        Patch(facecolor="#FDC82F", label="Supply crisis"),
        Patch(facecolor=RED, label="Estimate and delivery"),
        Patch(facecolor=GREY, label="Cost to stop"),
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
        bbox_to_anchor=(0.995, 0.09),
        frameon=False,
        fontsize=9,
    )
    fig.text(
        0.01,
        0.005,
        "Author's calculation. Sources: NAO (2026), ONS, DBT, HS2 Ltd (2026).",
        ha="left",
        va="bottom",
        fontsize=10,
        color=DARK,
    )
    fig.savefig(
        os.path.join(CHARTS, "sensitivity_analysis.png"), dpi=200, facecolor="white"
    )
    plt.close(fig)


def monitoring_rule_chart(thresholds):
    """Slide chart: amber and red monitoring thresholds as traffic-light bands."""
    indicator_names = {
        "Total estimate": "Cost to finish",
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
        ("Cost to finish", *threshold_values["Total estimate"]),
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
    axis.xaxis.set_major_formatter(PercentFormatter(xmax=1.0, decimals=0))
    axis.set_xlabel("Real rise from today (case A)", fontsize=14, color=DARK)
    axis.tick_params(axis="both", labelsize=13, colors=DARK)
    axis.grid(axis="x", color="#D9DEE5", linewidth=0.8)
    axis.set_axisbelow(True)
    style_axis(axis)
    fig.text(
        0.01,
        0.012,
        "Author's calculation. Red = switching value if benefits also fall 15% "
        "(NAO Fig. 6 suggests they already have). Amber = half.",
        ha="left",
        va="bottom",
        fontsize=10,
        color=DARK,
    )
    fig.tight_layout(rect=(0, 0.075, 1, 0.98))
    fig.savefig(
        os.path.join(CHARTS, "monitoring_rule.png"), dpi=200, facecolor="white"
    )
    plt.close(fig)


def limits_vs_history_chart(cases, historical):
    """Report chart: switching limits compared with historical real increases."""
    drivers = ["Materials", "Labour", "Total estimate"]
    driver_names = ["Materials", "Labour", "Total cost"]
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
                "Limit, case A (£46.8bn)"
                if case == "A"
                else "Limit, case B (£61.7bn)"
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
        label="Past real rise",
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
        label = f"{low:.0%}–{high:.0%}" if low != high else f"{low:.1%}"
        axis.text(
            high * 100 + 1,
            position,
            label,
            va="center",
            fontsize=12,
            color=DARK,
        )

    axis.set_yticks(y_positions)
    axis.set_yticklabels(driver_names)
    axis.invert_yaxis()
    axis.set_xlabel("Real rise (%)", fontsize=14, color=DARK)
    axis.tick_params(axis="both", labelsize=13, colors=DARK)
    axis.set_xlim(0, 115)
    axis.grid(axis="x", color="#D9DEE5", linewidth=0.8)
    axis.set_axisbelow(True)
    style_axis(axis)
    axis.legend(loc="upper right", frameon=False, fontsize=12)
    add_source_line(fig)
    fig.savefig(
        os.path.join(CHARTS, "limits_vs_history.png"), dpi=200, facecolor="white"
    )
    plt.close(fig)


def bcr_sweep_chart(case, inputs):
    """Backup chart: BCR as each cost driver rises (case A)."""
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
    fig.savefig(
        os.path.join(EXTRA, "bcr_sweep.png"), dpi=200, facecolor="white"
    )
    plt.close(fig)


def cost_drivers_chart(drivers, cases):
    """Backup chart: NAO Figure 4 cost growth drivers against the limits."""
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
        "Why did the total nearly double? Non-price causes vs the limits",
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
    fig.savefig(
        os.path.join(EXTRA, "cost_drivers.png"), dpi=200, facecolor="white"
    )
    plt.close(fig)


def style_axis(axis):
    """Remove top and right spines and colour the rest."""
    axis.spines["top"].set_visible(False)
    axis.spines["right"].set_visible(False)
    axis.spines["left"].set_color(DARK)
    axis.spines["bottom"].set_color(DARK)


def add_source_line(fig):
    """Add the source note at the bottom of a chart."""
    fig.text(
        0.01,
        0.005,
        SOURCE_LINE,
        ha="left",
        va="bottom",
        fontsize=10,
        color=DARK,
    )
