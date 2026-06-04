import yfinance as yf
import pandas as pd


def get_stock_history(ticker: str, start: str, end: str) -> pd.DataFrame:
    """
    下載個股歷史 K 線資料。
    台股代號加 .TW（上市）或 .TWO（上櫃）
    例: '2330.TW' = 台積電, '0050.TW' = 元大台灣50
    """
    raw = yf.download(ticker, start=start, end=end, progress=False, auto_adjust=True)

    if raw.empty:
        raise ValueError(f"無法取得 {ticker} 的資料，請確認代號是否正確")

    # 壓平多層欄位
    raw.columns = [col[0].lower() if isinstance(col, tuple) else col.lower() for col in raw.columns]
    df = raw[["open", "high", "low", "close", "volume"]].copy()
    df.index = pd.to_datetime(df.index)
    df["ticker"] = ticker
    return df


if __name__ == "__main__":
    # 測試下載台積電資料
    df = get_stock_history("2330.TW", "2023-01-01", "2024-12-31")
    print(f"下載完成：{len(df)} 筆交易日")
    print(df.tail())
    df.to_csv("2330_history.csv")
    print("已儲存至 2330_history.csv")
