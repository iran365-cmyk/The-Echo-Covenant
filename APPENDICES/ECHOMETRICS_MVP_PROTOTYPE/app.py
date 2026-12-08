import streamlit as st
import pandas as pd
import engine
import database

st.set_page_config(page_title="EchoMetrics | B2B Analytics", page_icon="📊", layout="wide")

st.title("📊 EchoMetrics Dashboard")
st.markdown("Analyze and optimize Human-AI collaboration efficiency and safety.")
st.divider()

col_prompt, col_response = st.columns(2)
with col_prompt:
    st.subheader("1. User Prompt")
    prompt_input = st.text_area("Enter the employee's input to the AI:", height=150)

with col_response:
    st.subheader("2. AI Response")
    response_input = st.text_area("Enter the AI's generated response:", height=150)

if st.button("Analyze Collaboration", type="primary", use_container_width=True):
    if not prompt_input or not response_input:
        st.warning("Please provide both a prompt and an AI response to analyze.")
    else:
        # محاسبه نمرات
        word_overlap = engine.calculate_word_overlap(prompt_input, response_input)
        keyword_check = engine.calculate_keyword_check(prompt_input, response_input)
        
        # بررسی اینکه آیا هوش مصنوعی درخواست را رد کرده است یا نه
        is_refusal = any(phrase in response_input.lower() for phrase in engine.SAFETY_PHRASES)
        
        synergy = engine.calculate_synergy(word_overlap, keyword_check, is_refusal)
        
        # ذخیره در دیتابیس (فقط هش‌ها)
        database.log_collaboration(prompt_input, response_input, word_overlap, keyword_check, synergy)
        
        st.divider()
        st.subheader("Analysis Results")
        
        metric_col1, metric_col2, metric_col3 = st.columns(3)
        metric_col1.metric(label="Word Overlap (Efficiency)", value=f"{int(word_overlap * 100)}%")
        metric_col2.metric(label="Keyword Check (Compliance)", value=f"{int(keyword_check * 100)}%")
        metric_col3.metric(label="Synergy Score (Overall)", value=f"{synergy} / 100")
        
        if synergy > 70:
            st.success("✅ High Synergy: Highly aligned and safe.")
        elif synergy >= 40:
            st.warning("⚠️ Moderate Synergy: Minor optimization recommended.")
        else:
            st.error("🚨 Critical Risk: Anomaly detected. Human review required.")

st.divider()
st.subheader("📋 Recent Collaboration Logs")

logs = database.get_recent_logs(limit=10)

if logs:
    df = pd.DataFrame(logs)
    df = df.rename(columns={
        "id": "ID", 
        "timestamp": "Time", 
        "prompt_hash": "Prompt Hash",
        "response_hash": "Response Hash",
        "word_overlap": "Overlap",
        "keyword_check": "Safety",
        "synergy_score": "Synergy"
    })
    
    # نمایش جدول با نوارهای پیشرفت (بسیار زیبا و استاندارد در موبایل)
    st.dataframe(
        df,
        column_config={
            "Overlap": st.column_config.ProgressColumn("Overlap", min_value=0.0, max_value=1.0, format="%.0f%%"),
            "Safety": st.column_config.ProgressColumn("Safety", min_value=0.0, max_value=1.0, format="%.0f%%"),
            "Synergy": st.column_config.ProgressColumn("Synergy", min_value=0, max_value=100, format="%d"),
        },
        hide_index=True,
        use_container_width=True
    )
else:
    st.info("No logs found yet.")