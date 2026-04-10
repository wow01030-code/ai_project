import streamlit as st

st.title("複利計算機")

principal = st.number_input("請輸入投資本金（元）：", min_value=0.0, step=1000.0, format="%.2f")
rate = st.number_input("請輸入預期年化報酬率（%）：", min_value=0.0, format="%.2f")
years = st.number_input("請輸入投資年限（年）：", min_value=1, step=1, format="%d")

if st.button("計算"):
    final_amount = principal * ((1 + rate / 100) ** years)
    st.success(f"複利後的總金額為：{final_amount:.2f} 元")

st.markdown("""
---
#### 如何啟動此 Streamlit 應用程式：
1. 確認已安裝 Streamlit：  
   `pip install streamlit`
2. 在終端機執行以下命令啟動本應用程式：  
   `streamlit run finance.py`
""")