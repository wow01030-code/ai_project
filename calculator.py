"""複利與相關財務計算（純函式，不依賴 Streamlit）。"""


def compound_interest_schedule(
    initial_principal: float,
    annual_contribution: float,
    annual_rate_percent: float,
    years: int,
) -> tuple[float, list[int], list[float]]:
    """
    每年底複利一次，並在每年底加上固定投入。

    回傳 (最終金額, 年份列表, 各年對應總金額列表)。
    年份 0 對應起始本金。
    """
    final_amount = float(initial_principal)
    year_list: list[int] = [0]
    amount_list: list[float] = [final_amount]

    for i in range(1, int(years) + 1):
        final_amount = final_amount * (1 + annual_rate_percent / 100) + annual_contribution
        year_list.append(i)
        amount_list.append(final_amount)

    return final_amount, year_list, amount_list
