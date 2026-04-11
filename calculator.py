"""複利與相關財務計算（純邏輯，不依賴 Streamlit）。"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class SingleCompoundResult:
    final_amount: float
    year_list: list[int]
    amount_list: list[float]
    total_principal: float
    profit: float


@dataclass(frozen=True)
class DualCompoundResult:
    year_list: list[int]
    amount_a: list[float]
    amount_b: list[float]
    final_a: float
    final_b: float
    gap_at_horizon: float
    gap_at_10: Optional[float]
    total_principal: float
    profit_a: float
    profit_b: float


def total_invested_principal(
    initial_principal: float, annual_contribution: float, years: int
) -> float:
    """起始本金 + 每年定額投入 × 年數。"""
    return initial_principal + annual_contribution * int(years)


def compound_growth_series(
    initial_principal: float,
    annual_contribution: float,
    rate_percent: float,
    years: int,
) -> tuple[float, list[int], list[float]]:
    """
    依年化報酬率與每年定額投入，逐年計算複利後總額。

    回傳 (期末總額, 年份列表, 各年總額列表)；第 0 年為起始本金。
    """
    final_amount = initial_principal
    year_list = [0]
    amount_list = [initial_principal]
    n = int(years)
    for i in range(1, n + 1):
        final_amount = final_amount * (1 + rate_percent / 100) + annual_contribution
        year_list.append(i)
        amount_list.append(final_amount)
    return final_amount, year_list, amount_list


def run_single_compound(
    initial_principal: float,
    annual_contribution: float,
    rate_percent: float,
    years: int,
) -> SingleCompoundResult:
    n = int(years)
    final_amount, year_list, amount_list = compound_growth_series(
        initial_principal, annual_contribution, rate_percent, n
    )
    tp = total_invested_principal(initial_principal, annual_contribution, n)
    return SingleCompoundResult(
        final_amount=final_amount,
        year_list=year_list,
        amount_list=amount_list,
        total_principal=tp,
        profit=final_amount - tp,
    )


def dual_chart_labels(
    name_a: str, rate_a_pct: float, name_b: str, rate_b_pct: float
) -> tuple[str, str]:
    """圖例用：標的名稱 + 年化 %。"""
    return (
        f"{name_a}（{rate_a_pct:.2f}%）",
        f"{name_b}（{rate_b_pct:.2f}%）",
    )


def run_dual_compound_comparison(
    initial_principal: float,
    annual_contribution: float,
    rate_a_percent: float,
    rate_b_percent: float,
    years: int,
) -> DualCompoundResult:
    n = int(years)
    _, year_list, amt_a = compound_growth_series(
        initial_principal, annual_contribution, rate_a_percent, n
    )
    _, _, amt_b = compound_growth_series(
        initial_principal, annual_contribution, rate_b_percent, n
    )
    final_a = amt_a[-1]
    final_b = amt_b[-1]
    gap_end = amt_b[-1] - amt_a[-1]
    gap_10 = amt_b[10] - amt_a[10] if n >= 10 else None
    tp = total_invested_principal(initial_principal, annual_contribution, n)
    return DualCompoundResult(
        year_list=year_list,
        amount_a=amt_a,
        amount_b=amt_b,
        final_a=final_a,
        final_b=final_b,
        gap_at_horizon=gap_end,
        gap_at_10=gap_10,
        total_principal=tp,
        profit_a=final_a - tp,
        profit_b=final_b - tp,
    )
