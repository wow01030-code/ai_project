"""複利計算機：文案與 Streamlit UI（不含純計算與圖表建構邏輯）。"""

from __future__ import annotations

import streamlit as st
from plotly.graph_objects import Figure

from calculator import (
    DEFAULT_STRESS_CRASH_PCT,
    DualCompoundResult,
    DualStressPaths,
    STRESS_DROP_LEVELS_PCT,
    SingleCompoundResult,
)
from data_provider import (
    cagr_decimal_to_percent,
    get_stock_annual_return,
    get_stock_annual_return_info,
)

# --- 文案 ---

TITLE_APP = "複利計算機"

SIDEBAR_HIST_TITLE = "### 歷史年化報酬"
LABEL_STOCK_SYMBOL = "股票代號"
PLACEHOLDER_STOCK_SYMBOL = "例如 AAPL、2330.TW、8069.TWO"
CAPTION_TW_SUFFIX = "台股請加後綴，如 2330.TW (上市) 或 8069.TWO (上櫃)"
BTN_FETCH_ANNUAL = "抓取歷史年化報酬率"
ERR_FETCH_SINGLE = "無法取得該代號的報酬率，請確認代號是否正確。"

SIDEBAR_DUAL_TITLE = "### 雙股對照（歷史年化）"
CAPTION_DUAL_SIDEBAR = (
    "一次抓取兩支標的，以相同本金與每年投入，比較複利曲線與資產差距。"
)
LABEL_SYM_A = "股票代號 A"
LABEL_SYM_B = "股票代號 B"
PLACEHOLDER_SYM_A = "例如 0050.TW"
PLACEHOLDER_SYM_B = "例如 2330.TW"
BTN_FETCH_PAIR = "抓取兩支並設定對照"
ERR_FETCH_A = "無法取得 A 之年化報酬，請確認代號。"
ERR_FETCH_B = "無法取得 B 之年化報酬，請確認代號。"

LABEL_INITIAL = "請輸入起始本金（元）："
LABEL_ANNUAL_CONTRIB = "請輸入每年投入本金（元）："
CHECK_DUAL_MODE = "雙股對照（使用側欄「抓取兩支」之年化報酬畫兩條線）"
LABEL_RATE = "請輸入預期年化報酬率（%）："
CAPTION_DUAL_MAIN = "對照模式下，報酬率以上方側欄兩支股票為準。"
LABEL_YEARS = "請輸入投資年限（年）："
CHECK_STRESS_TEST = "壓力測試（漲 3 年跌 1 年：第 4、8、12… 年大跌；與基準對照）"
CAPTION_STRESS_TEST = (
    "大跌固定發生在第 4、8、12… 年（該年先複利與加碼，再依您選的跌幅扣減）。"
    "雙股對照時兩標的共用同一組大跌年份。"
)
LABEL_STRESS_DROP = "壓力測試大跌幅度"
BTN_CALCULATE = "計算"

ERR_DUAL_NOT_READY = (
    "請先在側欄按「抓取兩支並設定對照」成功取得 A、B 年化報酬。"
)

GAP_INFO_WITH_10 = (
    "滿 10 年時資產差距（B − A）：**{gap10:,.2f}** 元；"
    "第 {ny} 年終差距：**{gap_h:,.2f}** 元。"
)
GAP_INFO_NO_10 = (
    "第 {ny} 年終資產差距（B − A）：**{gap_h:,.2f}** 元。"
    "（投資年限少於 10 年，故未顯示「滿 10 年」差距；可將年限調為至少 10 年。）"
)

TITLE_SETTLEMENT_SINGLE = "結算"
LINE_FINAL = "結算總金額：**{amount:,.2f}** 元"
LINE_RATE = "年化報酬率：**{rate:.2f}%**"
LINE_PRINCIPAL = "總投入本金：**{principal:,.2f}** 元"
LINE_PROFIT = "總報酬：**{profit:,.2f}** 元"

TITLE_SETTLEMENT_STRESS = "壓力測試情境（含大跌）"
STRESS_SCENARIO_INFO = (
    "壓力情境為「漲 3 年、跌 1 年」：**第 4、8、12… 年**在複利與加碼後各發生一次約 **{pct:.0f}%** 大跌；"
    "本次區間內共 **{n}** 次（第 **{years_str}** 年）。下方為基準與壓力對照。"
)
STRESS_SCENARIO_NO_CRASH = (
    "投資年限未滿 4 年，本次不觸發大跌年，壓力路徑與基準相同。"
)
STRESS_SHRINK_SINGLE = (
    "相較**基準**期末 **{base:,.2f}** 元，**壓力情境**期末 **{stress:,.2f}** 元，"
    "減少 **{diff:,.2f}** 元（約 **{pct:.1f}%**，以基準期末為分母）。"
)
STRESS_SHRINK_DUAL = (
    "**{la}** 期末較基準少 **{da:,.2f}** 元（約 **{pa:.1f}%**）；"
    "**{lb}** 期末較基準少 **{db:,.2f}** 元（約 **{pb:.1f}%**）。"
)

STRESS_DUAL_GAP_WITH_10 = (
    "**壓力情境** — 滿 10 年時資產差距（B − A）：**{gap10:,.2f}** 元；"
    "第 {ny} 年終差距：**{gap_h:,.2f}** 元。"
)
STRESS_DUAL_GAP_NO_10 = (
    "**壓力情境** — 第 {ny} 年終資產差距（B − A）：**{gap_h:,.2f}** 元。"
    "（投資年限少於 10 年，故未顯示「滿 10 年」差距。）"
)


def init_session_state() -> None:
    if "expected_annual_return_pct" not in st.session_state:
        st.session_state.expected_annual_return_pct = 5.0
    if "compare_label_a" not in st.session_state:
        st.session_state.compare_label_a = None
    if "compare_label_b" not in st.session_state:
        st.session_state.compare_label_b = None
    if "compare_rate_a_pct" not in st.session_state:
        st.session_state.compare_rate_a_pct = None
    if "compare_rate_b_pct" not in st.session_state:
        st.session_state.compare_rate_b_pct = None


def render_page_title() -> None:
    st.title(TITLE_APP)


def render_sidebar() -> None:
    with st.sidebar:
        st.markdown(SIDEBAR_HIST_TITLE)
        stock_symbol = st.text_input(
            LABEL_STOCK_SYMBOL,
            placeholder=PLACEHOLDER_STOCK_SYMBOL,
        )
        st.caption(CAPTION_TW_SUFFIX)
        if st.button(BTN_FETCH_ANNUAL):
            annual_ret = get_stock_annual_return(stock_symbol)
            if annual_ret is not None:
                st.session_state.expected_annual_return_pct = cagr_decimal_to_percent(
                    annual_ret, 2
                )
                st.rerun()
            else:
                st.error(ERR_FETCH_SINGLE)

        st.markdown("---")
        st.markdown(SIDEBAR_DUAL_TITLE)
        st.caption(CAPTION_DUAL_SIDEBAR)
        sym_a = st.text_input(
            LABEL_SYM_A, key="compare_sym_a", placeholder=PLACEHOLDER_SYM_A
        )
        sym_b = st.text_input(
            LABEL_SYM_B, key="compare_sym_b", placeholder=PLACEHOLDER_SYM_B
        )
        if st.button(BTN_FETCH_PAIR):
            r_a, resolved_a = get_stock_annual_return_info(sym_a)
            r_b, resolved_b = get_stock_annual_return_info(sym_b)
            if r_a is None:
                st.error(ERR_FETCH_A)
            elif r_b is None:
                st.error(ERR_FETCH_B)
            else:
                st.session_state.compare_label_a = resolved_a
                st.session_state.compare_label_b = resolved_b
                st.session_state.compare_rate_a_pct = cagr_decimal_to_percent(
                    r_a, 4
                )
                st.session_state.compare_rate_b_pct = cagr_decimal_to_percent(
                    r_b, 4
                )
                st.rerun()

        if st.session_state.compare_rate_a_pct is not None:
            st.info(
                f"A：**{st.session_state.compare_label_a}** 約 "
                f"{st.session_state.compare_rate_a_pct:.2f}% / 年\n\n"
                f"B：**{st.session_state.compare_label_b}** 約 "
                f"{st.session_state.compare_rate_b_pct:.2f}% / 年"
            )


def render_main_inputs() -> tuple[float, float, bool, float, int, bool, int]:
    initial_principal = st.number_input(
        LABEL_INITIAL, min_value=0.0, step=1000.0, format="%.2f"
    )
    annual_contribution = st.number_input(
        LABEL_ANNUAL_CONTRIB, min_value=0.0, step=1000.0, format="%.2f"
    )
    dual_mode = st.checkbox(CHECK_DUAL_MODE, value=False)
    rate = st.number_input(
        LABEL_RATE,
        min_value=0.0,
        format="%.2f",
        key="expected_annual_return_pct",
        disabled=dual_mode,
    )
    if dual_mode:
        st.caption(CAPTION_DUAL_MAIN)
    years = st.number_input(LABEL_YEARS, min_value=1, step=1, format="%d")
    stress_mode = st.checkbox(CHECK_STRESS_TEST, value=False)
    if stress_mode:
        st.caption(CAPTION_STRESS_TEST)
        stress_drop_pct = st.radio(
            LABEL_STRESS_DROP,
            options=list(STRESS_DROP_LEVELS_PCT),
            format_func=lambda x: f"{x}%",
            horizontal=True,
            index=2,
            key="stress_drop_choice",
        )
    else:
        stress_drop_pct = STRESS_DROP_LEVELS_PCT[-1]
    return (
        initial_principal,
        annual_contribution,
        dual_mode,
        rate,
        int(years),
        stress_mode,
        int(stress_drop_pct),
    )


def calculation_triggered() -> bool:
    return st.button(BTN_CALCULATE)


def error_dual_rates_not_ready() -> None:
    st.error(ERR_DUAL_NOT_READY)


def _settlement_block(
    title: str,
    final_amount: float,
    rate_pct: float,
    total_principal: float,
    profit: float,
) -> None:
    st.success(
        f"**{title}**\n\n"
        f"- {LINE_FINAL.format(amount=final_amount)}\n"
        f"- {LINE_RATE.format(rate=rate_pct)}\n"
        f"- {LINE_PRINCIPAL.format(principal=total_principal)}\n"
        f"- {LINE_PROFIT.format(profit=profit)}"
    )


def show_single_settlement(s: SingleCompoundResult, rate_pct: float) -> None:
    _settlement_block(
        TITLE_SETTLEMENT_SINGLE,
        s.final_amount,
        rate_pct,
        s.total_principal,
        s.profit,
    )


def show_dual_settlement(
    d: DualCompoundResult,
    label_a: str,
    label_b: str,
    rate_a_pct: float,
    rate_b_pct: float,
) -> None:
    _settlement_block(
        label_a, d.final_a, rate_a_pct, d.total_principal, d.profit_a
    )
    _settlement_block(
        label_b, d.final_b, rate_b_pct, d.total_principal, d.profit_b
    )


def _stress_years_str(crash_years: tuple[int, ...]) -> str:
    return "、".join(str(y) for y in crash_years)


def show_stress_scenario_banner(
    crash_years: tuple[int, ...], crash_pct: float = DEFAULT_STRESS_CRASH_PCT
) -> None:
    if len(crash_years) == 0:
        st.info(STRESS_SCENARIO_NO_CRASH)
        return
    st.info(
        STRESS_SCENARIO_INFO.format(
            years_str=_stress_years_str(crash_years),
            n=len(crash_years),
            pct=abs(crash_pct),
        )
    )


def show_single_stress_comparison(
    baseline: SingleCompoundResult,
    stress: SingleCompoundResult,
    rate_pct: float,
    crash_years: tuple[int, ...],
    crash_pct: float = DEFAULT_STRESS_CRASH_PCT,
) -> None:
    show_stress_scenario_banner(crash_years, crash_pct)
    show_single_settlement(baseline, rate_pct)
    _settlement_block(
        TITLE_SETTLEMENT_STRESS,
        stress.final_amount,
        rate_pct,
        stress.total_principal,
        stress.profit,
    )
    diff = baseline.final_amount - stress.final_amount
    pct = (
        (diff / baseline.final_amount * 100.0)
        if baseline.final_amount > 0
        else 0.0
    )
    st.warning(
        STRESS_SHRINK_SINGLE.format(
            base=baseline.final_amount,
            stress=stress.final_amount,
            diff=diff,
            pct=pct,
        )
    )


def show_dual_stress_comparison(
    baseline: DualCompoundResult,
    paths: DualStressPaths,
    label_a: str,
    label_b: str,
    rate_a_pct: float,
    rate_b_pct: float,
    horizon_years: int,
) -> None:
    show_stress_scenario_banner(paths.crash_years, paths.crash_pct)
    show_dual_settlement(baseline, label_a, label_b, rate_a_pct, rate_b_pct)
    show_dual_gap_info(baseline, horizon_years)
    _settlement_block(
        f"{label_a}（{TITLE_SETTLEMENT_STRESS}）",
        paths.final_a_stress,
        rate_a_pct,
        baseline.total_principal,
        paths.profit_a_stress,
    )
    _settlement_block(
        f"{label_b}（{TITLE_SETTLEMENT_STRESS}）",
        paths.final_b_stress,
        rate_b_pct,
        baseline.total_principal,
        paths.profit_b_stress,
    )
    if paths.gap_at_10 is not None:
        st.info(
            STRESS_DUAL_GAP_WITH_10.format(
                gap10=paths.gap_at_10,
                ny=horizon_years,
                gap_h=paths.gap_at_horizon,
            )
        )
    else:
        st.info(
            STRESS_DUAL_GAP_NO_10.format(
                ny=horizon_years, gap_h=paths.gap_at_horizon
            )
        )
    da = baseline.final_a - paths.final_a_stress
    db = baseline.final_b - paths.final_b_stress
    pa = (
        (da / baseline.final_a * 100.0) if baseline.final_a > 0 else 0.0
    )
    pb = (
        (db / baseline.final_b * 100.0) if baseline.final_b > 0 else 0.0
    )
    st.warning(
        STRESS_SHRINK_DUAL.format(
            la=label_a, lb=label_b, da=da, db=db, pa=pa, pb=pb
        )
    )


def show_dual_gap_info(d: DualCompoundResult, horizon_years: int) -> None:
    if d.gap_at_10 is not None:
        st.info(
            GAP_INFO_WITH_10.format(
                gap10=d.gap_at_10, ny=horizon_years, gap_h=d.gap_at_horizon
            )
        )
    else:
        st.info(
            GAP_INFO_NO_10.format(ny=horizon_years, gap_h=d.gap_at_horizon)
        )


def show_plotly_chart(fig: Figure) -> None:
    st.plotly_chart(fig, use_container_width=True)
