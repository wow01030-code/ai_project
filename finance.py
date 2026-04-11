import streamlit as st
import pandas as pd

from calculator import compound_growth_series
from compound_charts import make_compound_growth_chart, make_dual_compound_chart
from data_provider import get_stock_annual_return, get_stock_annual_return_info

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

st.title("複利計算機")

with st.sidebar:
    st.markdown("### 歷史年化報酬")
    stock_symbol = st.text_input(
        "股票代號",
        placeholder="例如 AAPL、2330.TW、8069.TWO",
    )
    st.caption("台股請加後綴，如 2330.TW (上市) 或 8069.TWO (上櫃)")
    if st.button("抓取歷史年化報酬率"):
        annual_ret = get_stock_annual_return(stock_symbol)
        if annual_ret is not None:
            st.session_state.expected_annual_return_pct = round(annual_ret * 100, 2)
            st.rerun()
        else:
            st.error("無法取得該代號的報酬率，請確認代號是否正確。")

    st.markdown("---")
    st.markdown("### 雙股對照（歷史年化）")
    st.caption("一次抓取兩支標的，以相同本金與每年投入，比較複利曲線與資產差距。")
    sym_a = st.text_input("股票代號 A", key="compare_sym_a", placeholder="例如 0050.TW")
    sym_b = st.text_input("股票代號 B", key="compare_sym_b", placeholder="例如 2330.TW")
    if st.button("抓取兩支並設定對照"):
        r_a, resolved_a = get_stock_annual_return_info(sym_a)
        r_b, resolved_b = get_stock_annual_return_info(sym_b)
        if r_a is None:
            st.error("無法取得 A 之年化報酬，請確認代號。")
        elif r_b is None:
            st.error("無法取得 B 之年化報酬，請確認代號。")
        else:
            st.session_state.compare_label_a = resolved_a
            st.session_state.compare_label_b = resolved_b
            st.session_state.compare_rate_a_pct = round(r_a * 100, 4)
            st.session_state.compare_rate_b_pct = round(r_b * 100, 4)
            st.rerun()
    if st.session_state.compare_rate_a_pct is not None:
        st.info(
            f"A：**{st.session_state.compare_label_a}** 約 {st.session_state.compare_rate_a_pct:.2f}% / 年\n\n"
            f"B：**{st.session_state.compare_label_b}** 約 {st.session_state.compare_rate_b_pct:.2f}% / 年"
        )

# 起始本金
initial_principal = st.number_input("請輸入起始本金（元）：", min_value=0.0, step=1000.0, format="%.2f")
# 每年投入本金
annual_contribution = st.number_input("請輸入每年投入本金（元）：", min_value=0.0, step=1000.0, format="%.2f")
dual_mode = st.checkbox(
    "雙股對照（使用側欄「抓取兩支」之年化報酬畫兩條線）",
    value=False,
)
rate = st.number_input(
    "請輸入預期年化報酬率（%）：",
    min_value=0.0,
    format="%.2f",
    key="expected_annual_return_pct",
    disabled=dual_mode,
)
if dual_mode:
    st.caption("對照模式下，報酬率以上方側欄兩支股票為準。")
years = st.number_input("請輸入投資年限（年）：", min_value=1, step=1, format="%d")

if st.button("計算"):
    ny = int(years)
    if dual_mode:
        ra = st.session_state.compare_rate_a_pct
        rb = st.session_state.compare_rate_b_pct
        la = st.session_state.compare_label_a
        lb = st.session_state.compare_label_b
        if ra is None or rb is None or la is None or lb is None:
            st.error("請先在側欄按「抓取兩支並設定對照」成功取得 A、B 年化報酬。")
        else:
            _, year_list, amt_a = compound_growth_series(
                initial_principal, annual_contribution, ra, ny
            )
            final_b, _, amt_b = compound_growth_series(
                initial_principal, annual_contribution, rb, ny
            )
            final_a = amt_a[-1]
            gap_end = amt_b[-1] - amt_a[-1]
            gap_10 = None
            if ny >= 10:
                gap_10 = amt_b[10] - amt_a[10]
            label_a = f"{la}（{ra:.2f}%）"
            label_b = f"{lb}（{rb:.2f}%）"
            total_principal = initial_principal + annual_contribution * ny
            profit_a = final_a - total_principal
            profit_b = final_b - total_principal
            st.success(
                f"**{la}**\n\n"
                f"- 結算總金額：**{final_a:,.2f}** 元\n"
                f"- 年化報酬率：**{ra:.2f}%**\n"
                f"- 總投入本金：**{total_principal:,.2f}** 元\n"
                f"- 總報酬：**{profit_a:,.2f}** 元"
            )
            st.success(
                f"**{lb}**\n\n"
                f"- 結算總金額：**{final_b:,.2f}** 元\n"
                f"- 年化報酬率：**{rb:.2f}%**\n"
                f"- 總投入本金：**{total_principal:,.2f}** 元\n"
                f"- 總報酬：**{profit_b:,.2f}** 元"
            )
            if gap_10 is not None:
                st.info(
                    f"滿 10 年時資產差距（B − A）：**{gap_10:,.2f}** 元；"
                    f"第 {ny} 年終差距：**{gap_end:,.2f}** 元。"
                )
            else:
                st.info(
                    f"第 {ny} 年終資產差距（B − A）：**{gap_end:,.2f}** 元。"
                    f"（投資年限少於 10 年，故未顯示「滿 10 年」差距；可將年限調為至少 10 年。）"
                )
            df_dual = pd.DataFrame(
                {"年份": year_list, "金額A": amt_a, "金額B": amt_b}
            )
            fig = make_dual_compound_chart(
                df_dual,
                label_a,
                label_b,
                gap_at_10=gap_10,
                horizon_years=ny,
                gap_at_horizon=gap_end,
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        final_amount, year_list, amount_list = compound_growth_series(
            initial_principal,
            annual_contribution,
            rate,
            ny,
        )

        total_principal = initial_principal + annual_contribution * ny
        profit = final_amount - total_principal
        st.success(
            f"**結算**\n\n"
            f"- 結算總金額：**{final_amount:,.2f}** 元\n"
            f"- 年化報酬率：**{rate:.2f}%**\n"
            f"- 總投入本金：**{total_principal:,.2f}** 元\n"
            f"- 總報酬：**{profit:,.2f}** 元"
        )

        # 準備 DataFrame 資料
        df = pd.DataFrame({
            '年份': year_list,
            '總金額': amount_list
        })

        fig = make_compound_growth_chart(df)
        st.plotly_chart(fig, use_container_width=True)

st.markdown("""
---
#### 如何啟動此 Streamlit 應用程式：
1. 確認已安裝 Streamlit：  
   `pip install streamlit`
2. 在終端機執行以下命令啟動本應用程式：  
   `streamlit run finance.py`
""")