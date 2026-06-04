"""
RSI 超賣買進策略
RSI < 30 => 買進
RSI > 70 => 賣出
"""
import pandas as pd
from stock_price import get_stock_history
from indicators import add_rsi
from backtest import Backtest

TICKER     = "0050.TW"
START      = "2018-01-01"
END        = "2024-12-31"
RSI_BUY    = 30   # 超賣門檻
RSI_SELL   = 70   # 超買門檻
RSI_PERIOD = 14

print(f"下載 {TICKER} 資料 ({START} ~ {END}) ...")
df = get_stock_history(TICKER, START, END)
df = add_rsi(df, period=RSI_PERIOD)
df = df.dropna()

# 逐列計算持倉狀態（需要記憶上一狀態）
signal = []
in_position = False
for rsi in df["RSI"]:
    if not in_position and rsi < RSI_BUY:
        in_position = True
    elif in_position and rsi > RSI_SELL:
        in_position = False
    signal.append(1 if in_position else 0)

df["signal"] = signal

bt = Backtest(df, signal_col="signal", initial_capital=1_000_000)
bt.run()

print(f"\n=== RSI 策略 (buy<{RSI_BUY}, sell>{RSI_SELL}) — {TICKER} ===")
for k, v in bt.stats().items():
    print(f"  {k}: {v}")

bt.plot(
    title=f"RSI 策略 (buy<{RSI_BUY} / sell>{RSI_SELL}) — {TICKER}",
    save_path="result_rsi.png"
)
