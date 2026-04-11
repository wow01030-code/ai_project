"""以 yfinance 取得股價並計算年化報酬（CAGR）。"""

from __future__ import annotations

from typing import Optional, Tuple

import pandas as pd
import yfinance as yf


def _candidate_symbols(symbol: str) -> list[str]:
    """
    回傳依序嘗試的 Yahoo Finance 代號。
    純四位數字視為台股常見格式，依序嘗試 .TW（上市）、.TWO（上櫃）。
    """
    s = str(symbol).strip().upper()
    if not s:
        return []
    if "." in s:
        return [s]
    if s.isdigit() and len(s) == 4:
        return [f"{s}.TW", f"{s}.TWO"]
    return [s]


def _fetch_history(sym: str) -> Optional[pd.DataFrame]:
    try:
        ticker = yf.Ticker(sym)
        df = ticker.history(period="10y", auto_adjust=False, interval="1d")
    except Exception:
        return None
    return df if isinstance(df, pd.DataFrame) else None


def _price_series_for_cagr(df: Optional[pd.DataFrame]) -> Optional[pd.Series]:
    """優先 Adj Close（含息還原）；若缺值過多則用 Close，僅影響序列長度與穩定性。"""
    if df is None or df.empty:
        return None
    for col in ("Adj Close", "Close"):
        if col not in df.columns:
            continue
        s = df[col].dropna()
        if len(s) >= 2:
            return s
    return None


def _compute_cagr_from_price_series(adj: pd.Series) -> Optional[float]:
    start_px = float(adj.iloc[0])
    end_px = float(adj.iloc[-1])
    if start_px <= 0 or end_px <= 0:
        return None
    start_t, end_t = adj.index[0], adj.index[-1]
    span_years = (end_t - start_t).days / 365.25
    if span_years <= 0:
        return None
    return (end_px / start_px) ** (1 / span_years) - 1


def get_stock_annual_return_info(
    symbol: str,
) -> Tuple[Optional[float], Optional[str]]:
    """
    與 get_stock_annual_return 相同邏輯，另回傳實際解析到的 Yahoo 代號（供圖例顯示）。
    回傳 (年化報酬小數，如 0.08，或 None；解析代號或 None)。
    """
    candidates = _candidate_symbols(symbol)
    if not candidates:
        return None, None

    for sym in candidates:
        df = _fetch_history(sym)
        adj = _price_series_for_cagr(df)
        if adj is None:
            continue
        cagr = _compute_cagr_from_price_series(adj)
        if cagr is not None:
            return cagr, sym
    return None, None


def cagr_decimal_to_percent(cagr_decimal: float, ndigits: int = 2) -> float:
    """將 CAGR 小數轉成介面用的百分比數值（例如 0.08 → 8.0）。"""
    return round(float(cagr_decimal) * 100, ndigits)


def get_stock_annual_return(symbol: str) -> Optional[float]:
    """
    抓取過去約 10 年歷史資料，以還原後收盤（或收盤）計算至最新交易日的 CAGR。

    台股在 Yahoo 上為 TWD 計價；起訖同一幣別時，CAGR 為幾何報酬率（百分比），
    與本機輸入之本金幣別無關。若代號無效、無資料或無法計算，回傳 None。
    """
    cagr, _ = get_stock_annual_return_info(symbol)
    return cagr
