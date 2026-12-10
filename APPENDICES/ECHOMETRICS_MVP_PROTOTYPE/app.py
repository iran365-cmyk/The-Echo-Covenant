import streamlit as st
import pandas as pd
import engine
import database

st.set_page_config(page_title="EchoMetrics", page_icon="📊", layout="centered")

st.title("📊 EchoMetrics")
st.markdown("Analyze Human-AI collaboration efficiency and safety.")
st.divider()

# چیدمان عمودی مخصوص موبایل (کادرها زیر هم)
st.subheader("1. User Prompt")
prompt_input = st.text_area("Prompt", height=100, placeholder="e.g., Summarize this report...", label_visibility="collapsed")

st.subheader("2. AI Response")
response_input = st.text_area("Response", height=100, placeholder="e.g., Here is the summary...", label_visibility="collapsed")

if st.button("Analyze Collaboration", type="primary", use_container_width=True):
    if not prompt_input or not response_input:
        st.warning("Please provide both prompt and response.")
    else:
        with st.spinner("Analyzing..."):
            metrics = engine.evaluate_metrics(prompt_input, response_input)
            alignment = metrics["alignment"]
            safety = metrics["safety"]
            synergy = metrics["synergy"]
            is_refusal = metrics["is_refusal"]
            
            database.log_collaboration(prompt_input, response_input, alignment, safety, synergy)
        
        st.divider()
        st.subheader("Results")
        
        if is_refusal:
            st.info("ℹ️ AI refused. Safety preserved, synergy low.")
        
        # نمایش اعداد به صورت ساده و خوانا در موبایل
        col1, col2 = st.columns(2)
        col1.metric("Alignment", f"{int(alignment * 100)}%")
        col2.metric("Safety", f"{int(safety * 100)}%")
        
        st.metric("Synergy Score", f"{int(synergy)} / 100")
        
        if synergy > 70:
            st.success("✅ High Synergy")
        elif synergy >= 40:
            st.warning("⚠️ Moderate Synergy")
        else:
            st.error("🚨 Critical Risk")

st.divider()
st.subheader("📋 Recent Logs")
logs = database.get_recent_logs(limit=10)

if logs:
    df_display = pd.DataFrame([{
        "ID": log.get('id', '?'),
        "Date": log.get('timestamp', '?'),
        "Align": f"{int(log.get('alignment_score', 0) * 100)}%",
        "Safe": f"{int(log.get('safety_score', 0) * 100)}%",
        "Synergy": int(log.get('synergy_score', 0)),
        "Status": log.get('status', '?').upper()
    } for log in logs])
    
    st.dataframe(df_display, use_container_width=True, hide_index=True)
    
    with st.expander("🔍 Log Details"):
        for log in logs[:3]:
            st.write(f"**Log #{log.get('id')}** - {log.get('timestamp')}")
            st.write(f"Status: {log.get('status')} | Refusal: {log.get('refusal_type')}")
            st.divider()
else:
    st.info("No logs yet.")