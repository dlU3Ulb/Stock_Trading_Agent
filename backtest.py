import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib
matplotlib.rcParams["font.family"] = ["Microsoft JhengHei", "sans-serif"]
matplotlib.rcParams["axes.unicode_minus"] = False


class Backtest:
    """
    向量化回測引擎。
    signal: +1 多頭持倉, 0 空倉
    """

    def __init__(self, df: pd.DataFrame, signal_col: str = "signal",
                 initial_capital: float = 1_000_000,
                 commission: float = 0.001425,
                 tax: float = 0.003):
        self.df = df.copy()
        self.signal_col = signal_col
        self.capital = initial_capital
        self.commission = commission  # 券商手續費 0.1425%
        self.tax = tax                # 證交稅 0.3%（賣出時）

    def run(self) -> pd.DataFrame:
        df = self.df
        df["returns"] = df["close"].pct_change()
        df["position"] = df[self.signal_col].shift(1)  # 次日才能成交，避免前視偏差

        df["trade"] = df["position"].diff().abs()
        cost = df["trade"] * (self.commission + self.tax / 2)
        df["strategy_returns"] = df["position"] * df["returns"] - cost

        df["equity"] = (1 + df["strategy_returns"].fillna(0)).cumprod() * self.capital
        df["bh_equity"] = (1 + df["returns"].fillna(0)).cumprod() * self.capital

        self.result = df
        return df

    def stats(self) -> dict:
        df = self.result
        sr = df["strategy_returns"].dropna()
        n_days = len(sr)

        total_return = df["equity"].iloc[-1] / self.capital - 1
        annual_return = (1 + total_return) ** (252 / max(n_days, 1)) - 1
        sharpe = (sr.mean() / sr.std() * np.sqrt(252)) if sr.std() > 0 else 0

        rolling_max = df["equity"].cummax()
        drawdown = (df["equity"] - rolling_max) / rolling_max
        max_dd = drawdown.min()

        # 計算每筆交易（進場到出場）的損益
        pos = df["position"].fillna(0)
        entries = df.index[(pos == 1) & (pos.shift(1, fill_value=0) == 0)]
        exits   = df.index[(pos == 0) & (pos.shift(1, fill_value=0) == 1)]
        # 確保成對
        n_trades = min(len(entries), len(exits))
        win_count = 0
        for i in range(n_trades):
            entry_price = df.loc[entries[i], "close"]
            exit_price  = df.loc[exits[i],  "close"]
            if exit_price > entry_price:
                win_count += 1
        win_rate = win_count / n_trades if n_trades > 0 else 0

        return {
            "總報酬率":   f"{total_return:.2%}",
            "年化報酬率": f"{annual_return:.2%}",
            "夏普比率":   f"{sharpe:.2f}",
            "最大回撤":   f"{max_dd:.2%}",
            "交易次數":   n_trades,
            "勝率":       f"{win_rate:.2%}",
        }

    def plot(self, title: str = "回測結果", save_path: str = None):
        df = self.result
        fig, axes = plt.subplots(3, 1, figsize=(14, 10), sharex=True,
                                 gridspec_kw={"height_ratios": [3, 1, 1]})

        # 上圖：資產曲線
        axes[0].plot(df.index, df["equity"], label="策略", color="steelblue", linewidth=1.5)
        axes[0].plot(df.index, df["bh_equity"], label="買入持有", color="orange", alpha=0.7, linewidth=1.5)
        axes[0].set_title(title, fontsize=14)
        axes[0].legend()
        axes[0].yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x/1e4:.0f}萬"))
        axes[0].grid(alpha=0.3)

        # 中圖：回撤
        rolling_max = df["equity"].cummax()
        drawdown = (df["equity"] - rolling_max) / rolling_max
        axes[1].fill_between(df.index, drawdown * 100, 0, color="crimson", alpha=0.5)
        axes[1].set_ylabel("回撤 (%)")
        axes[1].grid(alpha=0.3)

        # 下圖：持倉狀態
        axes[2].fill_between(df.index, df["position"].fillna(0), 0,
                              color="steelblue", alpha=0.5, step="post")
        axes[2].set_ylabel("持倉")
        axes[2].set_yticks([0, 1])
        axes[2].set_yticklabels(["空倉", "持倉"])
        axes[2].grid(alpha=0.3)

        plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches="tight")
            print(f"圖表已儲存至 {save_path}")
        plt.show()
