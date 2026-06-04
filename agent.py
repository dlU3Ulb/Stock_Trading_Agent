# agent.py
import json
import os
# 匯入新型 Gemini SDK
from google import genai
from google.genai import types
# 匯入您的量化模組
from strategies_quantitative import run_stock_backtest

# 初始化 Gemini Client（優先讀取系統環境變數中的 GEMINI_API_KEY）
# 如果您想直接寫死 Key，可以改成 client = genai.Client(api_key="您的Key")
api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    # 備用方案：若沒設定環境變換，請在這裡填入您在 Google AI Studio 申請的 Key
    api_key = "YOUR_GEMINI_API_KEY" 

client = genai.Client(api_key=api_key)

# 選擇模型：一般回測推薦使用快又準的 gemini-2.5-flash；若需要極度複雜的推理可換 gemini-2.5-pro
MODEL_ID = "gemini-2.5-flash"

def ask_agent(user_prompt: str):
    # 1. 配置 Gemini 的工具與系統指令
    # 修改 agent.py 內部的 config 設定
    config = types.GenerateContentConfig(
        system_instruction=(
            "你是一位專業的量化投資 AI 助理。你能幫使用者分析需求，調用回測工具，並用專業、易懂的口吻解釋回測報告與投資績效。\n"
            "你目前支援三種策略：\n"
            "1. 'ma_cross' (雙均線策略，參數有 fast, slow)\n"
            "2. 'rsi' (RSI擺盪策略，參數有 period, buy, sell)\n"
            "3. 'bb_breakout' (布林通道突破策略，參數有 period, std)。如果使用者提到布林通道、上下軌、標準差突破，請主動調用 'bb_breakout' 策略。"
        ),
        tools=[run_stock_backtest],
        temperature=0.2
    )
    
    # 2. 建立對話並發送使用者命令
    chat = client.chats.create(model=MODEL_ID, config=config)
    response = chat.send_message(user_prompt)
    
    chart_path = None
    
    # 3. 檢查 Gemini 是否決定呼叫量化工具
    if response.function_calls:
        for call in response.function_calls:
            # 取得 Gemini 自動幫我們解析出來的參數
            args = call.args
            print(f"\n🤖 Gemini Agent 決定呼叫回測模組，自動解析參數為:")
            print(f"   - 標的: {args.get('ticker')}")
            print(f"   - 時間: {args.get('start')} ~ {args.get('end')}")
            print(f"   - 策略: {args.get('strategy_name')}")
            print(f"   - 參數: {args.get('params')}")
            
            # 真正執行您的 Python 回測代碼
            backtest_result = run_stock_backtest(
                ticker=args.get("ticker"),
                start=args.get("start"),
                end=args.get("end"),
                strategy_name=args.get("strategy_name"),
                params=args.get("params")
            )
            
            # 記錄圖表路徑（用於最後回報）
            chart_path = backtest_result.get("chart_path") if isinstance(backtest_result, dict) else None
            
            # 4. 將執行產生的統計數據（勝率、報酬率等）回傳給 Gemini 做最終的解讀
            final_response = chat.send_message(
                types.Part.from_function_response(
                    name=call.name,
                    response={"result": backtest_result}
                )
            )
            return final_response.text, chart_path
            
    return response.text, None

# 測試 Agent
if __name__ == "__main__":
    prompt = "我想看看 台積電 從 2021 到 2025 年底，用 RSI 週期 14，小於 35 買進、大於 65 賣出的表現好不好？"
    print(f"使用者提問: {prompt}")
    
    answer, chart = ask_agent(prompt)
    print("\n=== Gemini Agent 的專業投資分析報告 ===")
    print(answer)
    if chart:
        print(f"\n📈 成果圖表已生成並儲存於: {chart}")