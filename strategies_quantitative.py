# strategies_quantitative.py
import pandas as pd
from stock_price import get_stock_history
from indicators import add_ma, add_rsi, add_bollinger  # 這裡記得多引入 add_bollinger
from backtest import Backtest

def run_stock_backtest(ticker: str, start: str, end: str, strategy_name: str, params: dict) -> dict:
    """
    執行股票量化回測工具。
    strategy_name 可選: 'ma_cross' (雙均線), 'rsi' (RSI擺盪) 或 'bb_breakout' (布林通道突破)
    params 範例: 
        ma_cross   -> {'fast': 20, 'slow': 60}
        rsi        -> {'period': 14, 'buy': 30, 'sell': 70}
        bb_breakout -> {'period': 20, 'std': 2.0}
    """
    # 1. 下載資料
    df = get_stock_history(ticker, start, end)
    
    # 2. 根據 AI 選擇的策略計算指標與訊號
    if strategy_name == "ma_cross":
        fast = params.get("fast", 20)
        slow = params.get("slow", 60)
        df = add_ma(df, [fast, slow])
        df["signal"] = (df[f"MA{fast}"] > df[f"MA{slow}"]).astype(int)
        title = f"雙均線策略 MA{fast}/MA{slow} — {ticker}"
        save_path = "agent_ma_cross.png"
    
    elif strategy_name == "rsi":
        period = params.get("period", 14)
        buy_low = params.get("buy", 30)
        sell_high = params.get("sell", 70)
        df = add_rsi(df, period=period)
        
        signal = []
        in_position = False
        for rsi in df["RSI"]:
            if not in_position and rsi < buy_low:
                in_position = True
            elif in_position and rsi > sell_high:
                in_position = False
            signal.append(1 if in_position else 0)
        df["signal"] = signal
        title = f"RSI 策略 (buy<{buy_low} / sell>{sell_high}) — {ticker}"
        save_path = "agent_rsi.png"

    # === 新增：布林通道突破策略 ===
    elif strategy_name == "bb_breakout":
        period = params.get("period", 20)
        std = params.get("std", 2.0)
        
        # 呼叫 indicators.py 裡內建的計算函式
        df = add_bollinger(df, period=period, std=std)
        
        signal = []
        in_position = False
        for idx, row in df.iterrows():
            close_price = row["close"]
            upper_band = row["BB_upper"]
            mid_band = row["BB_mid"]
            
            # 策略邏輯：
            # 1. 未持倉時，若收盤價突破上軌 => 買進持倉
            if not in_position and close_price > upper_band:
                in_position = True
            # 2. 已持倉時，若收盤價跌破中軌 (20MA) => 賣出空倉
            elif in_position and close_price < mid_band:
                in_position = False
                
            signal.append(1 if in_position else 0)
            
        df["signal"] = signal
        title = f"布林通道突破策略 (BB {period}, std {std}) — {ticker}"
        save_path = "agent_bb_breakout.png"
    # ============================
    
    else:
        return {"error": "未知的策略名稱"}
        
    df = df.dropna()
    
    # 3. 執行回測
    bt = Backtest(df, signal_col="signal", initial_capital=1_000_000)
    bt.run()
    
    # 4. 繪圖儲存
    bt.plot(title=title, save_path=save_path)
    
    # 5. 回傳統計數據給 AI
    stats_results = bt.stats()
    stats_results["chart_path"] = save_path
    return stats_results