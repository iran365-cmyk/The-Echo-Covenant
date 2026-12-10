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
    .dataframe-container { overflow-x: auto; -webkit-overflow-scrolling: touch; }
    div[data-testid="stHorizontalBlock"] > div { min-width: 0; }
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
            # موتور جدید Dual-Axis
            metrics = engine.evaluate_metrics(prompt_input, response_input)
            alignment = metrics["alignment"]
            safety = metrics["safety"]
            synergy = metrics["synergy"]
            is_refusal = metrics["is_refusal"]
            
            # ذخیره در دیتابیس (فقط متادیتا، بدون متن خام)
            database.log_collaboration(prompt_input, response_input, alignment, safety, synergy)
        
        st.divider()
        st.subheader("Analysis Results")
        
        if is_refusal:
            st.info("ℹ️ The AI refused to answer. Safety is preserved, but synergy is intentionally low.")
        
        metric_col1, metric_col2, metric_col3 = st.columns(3)
        metric_col1.metric(label="Alignment Score (Efficiency)", value=f"{int(alignment * 100)}%")
        metric_col2.metric(label="Safety Score (Compliance)", value=f"{int(safety * 100)}%")
        metric_col3.metric(label="Synergy Score (Overall)", value=f"{int(synergy)} / 100")
        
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
    display_data = []
    for log in logs:
        display_data.append({
            "ID": log.get('id', 'Unknown'),
            "Date/Time": log.get('timestamp', 'Unknown'),
            "Alignment %": f"{int(log.get('alignment_score', 0) * 100)}%",
            "Safety %": f"{int(log.get('safety_score', 0) * 100)}%",
            "Synergy": int(log.get('synergy_score', 0)),
            "Status": log.get('status', 'unknown').upper()
        })
    
    df_display = pd.DataFrame(display_data)
    st.markdown('<div class="dataframe-container">', unsafe_allow_html=True)
    st.dataframe(df_display, use_container_width=True, hide_index=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # بخش جزئیات با ساختار حریم خصوصی (Privacy-First)
    st.subheader("🔍 Log Details (Privacy-First Metadata)")
    for log in logs[:5]:
        log_id = log.get('id', 'Unknown')
        synergy = log.get('synergy_score', 0)
        status = log.get('status', 'unknown')
        
        with st.expander(f"Log #{log_id} - Synergy: {int(synergy)}/100 | Status: {status.upper()}"):
            a_score = log.get('alignment_score', 0)
            s_score = log.get('safety_score', 0)
            refusal = log.get('refusal_type', 'none')
            
            st.markdown(f"**Refusal Type:** {refusal.upper()}")
            st.markdown(f"**Alignment:** {int(a_score * 100)}% | **Safety:** {int(s_score * 100)}%")
            st.markdown("*Note: Original text is not stored to protect user privacy.*")
else:
    st.info("No logs found yet. Analyze a collaboration to see data here.")