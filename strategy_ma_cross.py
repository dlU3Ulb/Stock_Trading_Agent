"""
雙均線黃金交叉策略
MA20 上穿 MA60 => 買進
MA20 下穿 MA60 => 賣出
"""
import pandas as pd
from stock_price import get_stock_history
from indicators import add_ma
from backtest import Backtest

TICKER = "2330.TW"
START  = "2020-01-01"
END    = "2024-12-31"
FAST   = 20
SLOW   = 60

print(f"下載 {TICKER} 資料 ({START} ~ {END}) ...")
df = get_stock_history(TICKER, START, END)

df = add_ma(df, [FAST, SLOW])
df["signal"] = (df[f"MA{FAST}"] > df[f"MA{SLOW}"]).astype(int)
df = df.dropna()

bt = Backtest(df, signal_col="signal", initial_capital=1_000_000)
bt.run()

print(f"\n=== 雙均線策略 (MA{FAST}/MA{SLOW}) — {TICKER} ===")
for k, v in bt.stats().items():
    print(f"  {k}: {v}")

bt.plot(
    title=f"雙均線策略 MA{FAST}/MA{SLOW} — {TICKER}",
    save_path="result_ma_cross.png"
)
