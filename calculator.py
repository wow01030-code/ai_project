"""複利與相關財務計算（純邏輯，不依賴 Streamlit）。"""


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
