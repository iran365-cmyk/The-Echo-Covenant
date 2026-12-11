import streamlit as st

st.set_page_config(page_title="MTE Standard | EchoMetrics", page_icon="🌍", layout="centered")

# هدر اصلی (Hero Section)
st.title("🌍 Machine-Time Equivalent (MTE)")
st.markdown("### *Measuring the Human Cost of Artificial Intelligence*")
st.divider()

# مشکل (The Problem)
st.header("🚨 The Measurement Gap")
st.write("""
Modern AI systems are evaluated on machine speed (tokens per second, latency). 
But they ignore the **human cognitive and temporal cost**. 
A model that generates text in 2 seconds might require 20 minutes of human review.
""")

# راه‌حل (The Solution)
st.header("💡 The Solution")
st.write("""
The **MTE Framework** quantifies the continuous human time (\(t_{span}\)) required to collaborate with AI. 
Our reference implementation, **EchoMetrics**, provides enterprise-grade analysis for:
- **Security & Leaks:** Detecting when an AI provides harmful information despite claiming to refuse.
- **Cognitive Load:** Measuring the friction and alignment between human intent and AI output.
- **Privacy-First:** All logs are hashed. No raw data is ever stored.
""")

st.divider()

# دکمه‌های دعوت به اقدام (Call to Action)
st.markdown("### Ready to test your AI's synergy?")
col1, col2 = st.columns(2)

with col1:
    if st.button("🚀 Launch EchoMetrics Dashboard", use_container_width=True, type="primary"):
        st.switch_page("pages/1_Dashboard.py") # این خط به صفحه داشبورد وصل می‌شود

with col2:
    st.link_button("📄 Read the MTE Specification (DOI)", "https://doi.org/10.5281/zenodo.25091078", use_container_width=True)

st.divider()
st.caption("Developed by Mahmoud Reza Abdi. Open Standard under MIT License.")