import pandas as pd
import plotly.express as px


def make_compound_growth_chart(df: pd.DataFrame):
    """根據複利模擬的 DataFrame（欄位：年份、總金額）產生折線圖。"""
    return px.line(df, x="年份", y="總金額", markers=True, title="每年總金額變化")
