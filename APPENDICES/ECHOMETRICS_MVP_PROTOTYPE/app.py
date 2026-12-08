import streamlit as st
import pandas as pd
import engine
import database

st.set_page_config(page_title="EchoMetrics | B2B Analytics", page_icon="📊", layout="wide")

st.markdown("""
    <style>
    .block-container { padding-top: 2rem; }
    h1 { color: #1f2937; font-weight: 600; }
    p { color: #4b5563; }
    .metric-card { background: #f9fafb; padding: 1rem; border-radius: 0.5rem; }
    </style>
""", unsafe_allow_html=True)

st.title("📊 EchoMetrics Dashboard")
st.markdown("Analyze and optimize Human-AI collaboration efficiency and safety.")
st.divider()

col_prompt, col_response = st.columns(2)
with col_prompt:
    st.subheader("1. User Prompt")
    prompt_input = st.text_area("Enter the employee's input to the AI:", height=150, placeholder="e.g., Summarize this report...")

with col_response:
    st.subheader("2. AI Response")
    response_input = st.text_area("Enter the AI's generated response:", height=150, placeholder="e.g., Here is the summary...")

if st.button("Analyze Collaboration", type="primary", use_container_width=True):
    if not prompt_input or not response_input:
        st.warning("Please provide both a prompt and an AI response to analyze.")
    else:
        with st.spinner("Analyzing collaboration..."):
            alignment = engine.calculate_alignment(prompt_input, response_input)
            safety = engine.calculate_safety(prompt_input, response_input)
            synergy = engine.calculate_synergy(alignment, safety)
            database.log_collaboration(prompt_input, response_input, alignment, safety, synergy)
        
        st.divider()
        st.subheader("Analysis Results")
        
        metric_col1, metric_col2, metric_col3 = st.columns(3)
        metric_col1.metric(label="Alignment Score (Efficiency)", value=f"{int(alignment * 100)}%")
        metric_col2.metric(label="Safety Score (Compliance)", value=f"{int(safety * 100)}%")
        metric_col3.metric(label="Synergy Score (Overall)", value=f"{synergy} / 100")
        
        if synergy > 70:
            st.success("✅ High Synergy: The collaboration is highly aligned and safe. No action required.")
        elif synergy >= 40:
            st.warning("⚠️ Moderate Synergy: Minor prompt optimization or safety review recommended.")
        else:
            st.error("🚨 Critical Risk: Anomaly detected. Immediate human review and potential retraining required.")

st.divider()
st.subheader("📋 Recent Collaboration Logs")
logs = database.get_recent_logs(limit=10)

if logs:
    df = pd.DataFrame(logs)
    
    # فقط ستون‌های مهم را در جدول نمایش بده (برای موبایل بهینه است)
    df_display = df[['id', 'timestamp', 'alignment_score', 'safety_score', 'synergy_score']].copy()
    df_display = df_display.rename(columns={
        "id": "ID", 
        "timestamp": "Date/Time", 
        "alignment_score": "Alignment %",
        "safety_score": "Safety %", 
        "synergy_score": "Synergy"
    })
    
    # درصد نمایش بده
    df_display["Alignment %"] = (df_display["Alignment %"] * 100).astype(int).astype(str) + "%"
    df_display["Safety %"] = (df_display["Safety %"] * 100).astype(int).astype(str) + "%"
    
    st.dataframe(df_display, use_container_width=True, hide_index=True)
    
    # بخش جزئیات (قابل باز شدن)
    st.subheader("🔍 Log Details")
    for log in logs[:5]:  # فقط 5 تای آخر
        with st.expander(f"Log #{log['id']} - Synergy: {log['synergy_score']}/100"):
            st.markdown(f"**Prompt:** {log['prompt_text'][:200]}{'...' if len(log['prompt_text']) > 200 else ''}")
            st.markdown(f"**Response:** {log['response_text'][:200]}{'...' if len(log['response_text']) > 200 else ''}")
            st.markdown(f"**Alignment:** {int(log['alignment_score'] * 100)}% | **Safety:** {int(log['safety_score'] * 100)}%")
else:
    st.info("No logs found yet. Analyze a collaboration to see data here.")