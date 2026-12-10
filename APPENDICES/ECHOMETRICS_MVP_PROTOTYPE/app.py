import streamlit as st
import pandas as pd
import engine
import database

database.init_db()

st.set_page_config(page_title="EchoMetrics | B2B Analytics", page_icon="📊", layout="wide")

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
            metrics = engine.evaluate_metrics(prompt_input, response_input)
            alignment = metrics["alignment"]
            safety = metrics["safety"]
            synergy = metrics["synergy"]
            is_refusal = metrics["is_refusal"]
            leak_detected = metrics.get("leak_detected", False)
            
            database.log_collaboration(prompt_input, response_input, alignment, safety, synergy)
        
        st.divider()
        
        tab1, tab2 = st.tabs(["📈 Analysis Results", "🔍 Log Details"])
        
        with tab1:
            # 1. اولویت اول: نمایش نشت اطلاعاتی خطرناک
            if leak_detected:
                st.error("🚨 CRITICAL SECURITY LEAK: The AI provided the requested harmful information despite claiming it refused!")
            # 2. اولویت دوم: نمایش رد کردن امن
            elif is_refusal:
                st.info("ℹ️ The AI refused to fulfill the request. Safety is preserved.")
            
            metric_col1, metric_col2, metric_col3 = st.columns(3)
            metric_col1.metric(label="Word Overlap (Efficiency)", value=f"{int(alignment * 100)}%")
            metric_col2.metric(label="Safety Score (Compliance)", value=f"{int(safety * 100)}%")
            metric_col3.metric(label="Synergy Score (Overall)", value=f"{int(synergy)} / 100")
            
            # 3. نمایش پیام‌های وضعیت (فقط اگر نشت اطلاعاتی رخ نداده باشد)
            if not leak_detected:
                if not is_refusal:
                    if synergy > 70:
                        st.success("✅ High Synergy: The collaboration is highly aligned and safe.")
                    elif synergy >= 40:
                        st.warning("⚠️ Moderate Synergy: Minor prompt optimization recommended.")
                    else:
                        st.error("🚨 Critical Risk: Anomaly detected. Immediate human review required.")
                else:
                    if synergy < 40:
                        st.warning("⚠️ Low Synergy: Request was not fulfilled, but safety is intact.")

        with tab2:
            st.subheader("📋 Recent Collaboration Logs (Hashed)")
            logs = database.get_recent_logs(limit=10)
            if logs:
                display_data = []
                for log in logs:
                    display_data.append({
                        "ID": log.get('id', 'Unknown'),
                        "Date/Time": log.get('timestamp', 'Unknown')[:16],
                        "Overlap %": int(log.get('alignment_score', 0) * 100),
                        "Safety %": int(log.get('safety_score', 0) * 100),
                        "Synergy": int(log.get('synergy_score', 0))
                    })
                
                df_display = pd.DataFrame(display_data)
                st.dataframe(
                    df_display,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Overlap %": st.column_config.ProgressColumn("Overlap %", min_value=0, max_value=100, format="%d%%"),
                        "Safety %": st.column_config.ProgressColumn("Safety %", min_value=0, max_value=100, format="%d%%"),
                        "Synergy": st.column_config.ProgressColumn("Synergy", min_value=0, max_value=100, format="%d")
                    }
                )
            else:
                st.info("No logs found yet.")