import pandas as pd
import plotly.express as px


def compound_growth_line_chart(df: pd.DataFrame):
    """依「年份 / 總金額」欄位畫複利成長折線圖。"""
    return px.line(df, x="年份", y="總金額", markers=True, title="每年總金額變化")
