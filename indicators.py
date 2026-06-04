import pandas as pd
import numpy as np


def add_ma(df: pd.DataFrame, windows: list) -> pd.DataFrame:
    for w in windows:
        df[f"MA{w}"] = df["close"].rolling(w).mean()
    return df


def add_rsi(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
    delta = df["close"].diff()
    gain = delta.clip(lower=0).rolling(period).mean()
    loss = (-delta.clip(upper=0)).rolling(period).mean()
    rs = gain / loss.replace(0, np.nan)
    df["RSI"] = 100 - (100 / (1 + rs))
    return df


def add_macd(df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
    ema_fast = df["close"].ewm(span=fast, adjust=False).mean()
    ema_slow = df["close"].ewm(span=slow, adjust=False).mean()
    df["MACD"] = ema_fast - ema_slow
    df["MACD_signal"] = df["MACD"].ewm(span=signal, adjust=False).mean()
    df["MACD_hist"] = df["MACD"] - df["MACD_signal"]
    return df


def add_bollinger(df: pd.DataFrame, period: int = 20, std: float = 2.0) -> pd.DataFrame:
    ma = df["close"].rolling(period).mean()
    sigma = df["close"].rolling(period).std()
    df["BB_upper"] = ma + std * sigma
    df["BB_mid"] = ma
    df["BB_lower"] = ma - std * sigma
    return df


def add_all(df: pd.DataFrame) -> pd.DataFrame:
    df = add_ma(df, [5, 10, 20, 60])
    df = add_rsi(df)
    df = add_macd(df)
    df = add_bollinger(df)
    return df


if __name__ == "__main__":
    from stock_price import get_stock_history
    df = get_stock_history("2330.TW", "2023-01-01", "2024-12-31")
    df = add_all(df)
    print(df[["close", "MA20", "RSI", "MACD", "BB_upper", "BB_lower"]].tail(10))
