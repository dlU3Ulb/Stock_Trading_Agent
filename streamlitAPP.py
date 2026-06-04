# streamlit app.py
import streamlit as st
from agent import ask_agent
import os

st.set_page_config(page_title="AI 量化回測智慧代理", layout="centered")
st.title("📈 AI 量化交易策略回測 Agent")
st.caption("輸入自然語言，讓 AI 自動為您下載台股數據、計算技術指標並執行策略回測！")

# 初始化聊天紀錄
if "messages" not in st.session_state:
    st.session_state.messages = []

# 顯示過去的對話
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "chart" in message and message["chart"]:
            st.image(message["chart"])

# 接收使用者輸入
if user_input := st.chat_input("例如：幫我用 5日和20日均線回測台積電 2023 全年的績效"):
    # 顯示使用者發言
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)
        
    # 呼叫 Agent 進行思考與回測
    with st.chat_message("assistant"):
        with st.spinner("AI Agent 正在分析策略並執行量化回測中..."):
            ai_response, chart_path = ask_agent(user_input)
            st.markdown(ai_response)
            
            if chart_path and os.path.exists(chart_path):
                st.image(chart_path)
                
        # 紀錄助理的回答與圖表
        st.session_state.messages.append({
            "role": "assistant", 
            "content": ai_response, 
            "chart": chart_path if chart_path else None
        })