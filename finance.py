import streamlit as st
import pandas as pd
import plotly.express as px

from calculator import compound_interest_schedule

st.title("複利計算機")

# 起始本金
initial_principal = st.number_input("請輸入起始本金（元）：", min_value=0.0, step=1000.0, format="%.2f")
# 每年投入本金
annual_contribution = st.number_input("請輸入每年投入本金（元）：", min_value=0.0, step=1000.0, format="%.2f")
rate = st.number_input("請輸入預期年化報酬率（%）：", min_value=0.0, format="%.2f")
years = st.number_input("請輸入投資年限（年）：", min_value=1, step=1, format="%d")

if st.button("計算"):
    final_amount, year_list, amount_list = compound_interest_schedule(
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

    # 使用 Plotly 畫圖
    fig = px.line(df, x='年份', y='總金額', markers=True, title='每年總金額變化')
    st.plotly_chart(fig, use_container_width=True)

st.markdown("""
---
#### 如何啟動此 Streamlit 應用程式：
1. 確認已安裝 Streamlit：  
   `pip install streamlit`
2. 在終端機執行以下命令啟動本應用程式：  
   `streamlit run finance.py`
""")