from typing import Optional

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def single_compound_dataframe(
    year_list: list[int], amount_list: list[float]
) -> pd.DataFrame:
    """單一標的複利折線圖用欄位：年份、總金額。"""
    return pd.DataFrame({"年份": year_list, "總金額": amount_list})


def dual_compound_dataframe(
    year_list: list[int], amount_a: list[float], amount_b: list[float]
) -> pd.DataFrame:
    """雙股對照圖用欄位：年份、金額A、金額B。"""
    return pd.DataFrame({"年份": year_list, "金額A": amount_a, "金額B": amount_b})


def make_compound_growth_chart(df: pd.DataFrame):
    """根據複利模擬的 DataFrame（欄位：年份、總金額）產生折線圖。"""
    return px.line(df, x="年份", y="總金額", markers=True, title="每年總金額變化")


def single_stress_compare_dataframe(
    year_list: list[int], baseline: list[float], stress: list[float]
) -> pd.DataFrame:
    return pd.DataFrame(
        {"年份": year_list, "基準（無大跌）": baseline, "壓力測試": stress}
    )


def make_single_baseline_stress_chart(df: pd.DataFrame) -> go.Figure:
    """欄位：年份、基準（無大跌）、壓力測試。"""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["年份"],
            y=df["基準（無大跌）"],
            mode="lines+markers",
            name="基準（無大跌）",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["年份"],
            y=df["壓力測試"],
            mode="lines+markers",
            name="壓力測試",
        )
    )
    fig.update_layout(
        title="每年總金額：基準 vs 壓力測試",
        xaxis_title="年份",
        yaxis_title="總金額（元）",
        legend_title="情境",
        hovermode="x unified",
    )
    return fig


def dual_stress_dataframe(
    year_list: list[int],
    base_a: list[float],
    base_b: list[float],
    stress_a: list[float],
    stress_b: list[float],
) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "年份": year_list,
            "A基準": base_a,
            "B基準": base_b,
            "A壓力": stress_a,
            "B壓力": stress_b,
        }
    )


def make_dual_baseline_stress_chart(
    df: pd.DataFrame,
    label_a: str,
    label_b: str,
    crash_years: tuple[int, ...],
    crash_pct: float,
) -> go.Figure:
    """四條線：A/B 基準與同大跌年份下之 A/B 壓力路徑。"""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["年份"],
            y=df["A基準"],
            mode="lines+markers",
            name=f"{label_a}（基準）",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["年份"],
            y=df["B基準"],
            mode="lines+markers",
            name=f"{label_b}（基準）",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["年份"],
            y=df["A壓力"],
            mode="lines+markers",
            name=f"{label_a}（壓力）",
            line=dict(dash="dash"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["年份"],
            y=df["B壓力"],
            mode="lines+markers",
            name=f"{label_b}（壓力）",
            line=dict(dash="dash"),
        )
    )
    cy = "、".join(str(y) for y in crash_years)
    if crash_years:
        sub = (
            f"大跌約 {abs(crash_pct):.0f}% 於第 {cy} 年（共 {len(crash_years)} 次）"
        )
    else:
        sub = "本次年限內無大跌年（未滿 4 年）"
    fig.update_layout(
        title=f"雙股對照：基準 vs 壓力測試<br><sup>{sub}</sup>",
        xaxis_title="年份",
        yaxis_title="總金額（元）",
        legend_title="標的 / 情境",
        hovermode="x unified",
    )
    return fig


def make_dual_compound_chart(
    df: pd.DataFrame,
    label_a: str,
    label_b: str,
    gap_at_10: Optional[float],
    horizon_years: int,
    gap_at_horizon: float,
) -> go.Figure:
    """
    df 需含欄位：年份、金額A、金額B。
    gap_at_10：滿 10 年時 B−A（或較高−較低）之差距，若年限不足 10 則為 None。
    """
    col_a, col_b = "金額A", "金額B"
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["年份"],
            y=df[col_a],
            mode="lines+markers",
            name=label_a,
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["年份"],
            y=df[col_b],
            mode="lines+markers",
            name=label_b,
        )
    )
    subtitle_parts = []
    if gap_at_10 is not None:
        subtitle_parts.append(f"滿 10 年資產差距（B − A）：{gap_at_10:,.2f} 元")
    subtitle_parts.append(
        f"第 {horizon_years} 年資產差距（B − A）：{gap_at_horizon:,.2f} 元"
    )
    fig.update_layout(
        title="<br>".join(["雙股複利對照", *subtitle_parts]),
        xaxis_title="年份",
        yaxis_title="總金額（元）",
        legend_title="標的",
        hovermode="x unified",
    )
    return fig
