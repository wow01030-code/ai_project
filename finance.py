import streamlit as st
import pandas as pd

from calculator import compound_growth_series
from charts import make_compound_growth_chart
from data_provider import get_stock_annual_return

if "expected_annual_return_pct" not in st.session_state:
    st.session_state.expected_annual_return_pct = 5.0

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

# 起始本金
initial_principal = st.number_input("請輸入起始本金（元）：", min_value=0.0, step=1000.0, format="%.2f")
# 每年投入本金
annual_contribution = st.number_input("請輸入每年投入本金（元）：", min_value=0.0, step=1000.0, format="%.2f")
rate = st.number_input(
    "請輸入預期年化報酬率（%）：",
    min_value=0.0,
    format="%.2f",
    key="expected_annual_return_pct",
)
years = st.number_input("請輸入投資年限（年）：", min_value=1, step=1, format="%d")

if st.button("計算"):
    final_amount, year_list, amount_list = compound_growth_series(
        initial_principal,
        annual_contribution,
        rate,
        int(years),
    )

    st.success(f"複利後的總金額為：{final_amount:.2f} 元")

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