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


@dataclass(frozen=True)
class DualStressPaths:
    """與 DualCompoundResult 同年份；雙股共用同一組大跌年份。"""

    stress_amount_a: list[float]
    stress_amount_b: list[float]
    crash_years: tuple[int, ...]
    crash_pct: float
    final_a_stress: float
    final_b_stress: float
    gap_at_horizon: float
    gap_at_10: Optional[float]
    profit_a_stress: float
    profit_b_stress: float


# 壓力測試：大跌以「負的百分比」傳入 compound，例如 -20 表示該年結束再乘以 0.8
DEFAULT_STRESS_CRASH_PCT = -20.0
# 可選跌幅檔位（正數，供介面顯示）；實際計算請用負值，如 -drop_pct
STRESS_DROP_LEVELS_PCT: tuple[int, ...] = (5, 10, 20)
# 固定節奏：漲 3 年、跌 1 年 → 第 4、8、12… 年為大跌年
STRESS_CRASH_CYCLE = 4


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


def quadrennial_stress_crash_years(num_years: int) -> frozenset[int]:
    """
    漲 3 年、跌 1 年：第 4、8、12… 年（4 的倍數）在該年複利與加碼後套用大跌。
    投資年限小於 4 時不發生大跌。
    """
    n = int(num_years)
    if n < STRESS_CRASH_CYCLE:
        return frozenset()
    return frozenset(range(STRESS_CRASH_CYCLE, n + 1, STRESS_CRASH_CYCLE))


def stress_drop_pct_to_crash_pct(drop_pct: float) -> float:
    """介面選正數跌幅（如 10）→ 計算用負數（-10）。"""
    return -abs(float(drop_pct))


def compound_growth_series_with_crashes(
    initial_principal: float,
    annual_contribution: float,
    rate_percent: float,
    years: int,
    crash_years: set[int],
    crash_pct: float = DEFAULT_STRESS_CRASH_PCT,
) -> tuple[float, list[int], list[float]]:
    """
    與 compound_growth_series 相同，但在指定「年份」結束時多乘上 (1 + crash_pct/100)。
    該年流程：先複利與加碼，再套用大跌。
    """
    final_amount = initial_principal
    year_list = [0]
    amount_list = [initial_principal]
    n = int(years)
    mult = 1.0 + float(crash_pct) / 100.0
    for i in range(1, n + 1):
        final_amount = final_amount * (1 + rate_percent / 100) + annual_contribution
        if i in crash_years:
            final_amount *= mult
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


def run_single_stress_comparison(
    initial_principal: float,
    annual_contribution: float,
    rate_percent: float,
    years: int,
    crash_pct: float = DEFAULT_STRESS_CRASH_PCT,
) -> tuple[SingleCompoundResult, SingleCompoundResult, tuple[int, ...]]:
    """
    回傳 (基準結果, 壓力測試結果, 大跌發生年份由小到大)。
    大跌年：固定為第 4、8、12… 年。
    """
    n = int(years)
    baseline = run_single_compound(
        initial_principal, annual_contribution, rate_percent, n
    )
    crash_years = quadrennial_stress_crash_years(n)
    final_s, year_list, amount_list = compound_growth_series_with_crashes(
        initial_principal,
        annual_contribution,
        rate_percent,
        n,
        set(crash_years),
        crash_pct,
    )
    tp = total_invested_principal(initial_principal, annual_contribution, n)
    stress = SingleCompoundResult(
        final_amount=final_s,
        year_list=year_list,
        amount_list=amount_list,
        total_principal=tp,
        profit=final_s - tp,
    )
    ordered = tuple(sorted(crash_years))
    return baseline, stress, ordered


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


def run_dual_stress_comparison(
    initial_principal: float,
    annual_contribution: float,
    rate_a_percent: float,
    rate_b_percent: float,
    years: int,
    crash_pct: float = DEFAULT_STRESS_CRASH_PCT,
) -> tuple[DualCompoundResult, DualStressPaths]:
    baseline = run_dual_compound_comparison(
        initial_principal,
        annual_contribution,
        rate_a_percent,
        rate_b_percent,
        years,
    )
    n = int(years)
    crash_years = quadrennial_stress_crash_years(n)
    cy = set(crash_years)
    _, _, sa = compound_growth_series_with_crashes(
        initial_principal,
        annual_contribution,
        rate_a_percent,
        n,
        cy,
        crash_pct,
    )
    _, _, sb = compound_growth_series_with_crashes(
        initial_principal,
        annual_contribution,
        rate_b_percent,
        n,
        cy,
        crash_pct,
    )
    fa_s, fb_s = sa[-1], sb[-1]
    gap_h = fb_s - fa_s
    gap_10 = sb[10] - sa[10] if n >= 10 else None
    tp = baseline.total_principal
    paths = DualStressPaths(
        stress_amount_a=sa,
        stress_amount_b=sb,
        crash_years=tuple(sorted(crash_years)),
        crash_pct=crash_pct,
        final_a_stress=fa_s,
        final_b_stress=fb_s,
        gap_at_horizon=gap_h,
        gap_at_10=gap_10,
        profit_a_stress=fa_s - tp,
        profit_b_stress=fb_s - tp,
    )
    return baseline, paths
