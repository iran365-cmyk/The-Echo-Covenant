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