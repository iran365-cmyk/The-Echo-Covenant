import streamlit as st
import pandas as pd
import engine
import database

st.set_page_config(page_title="EchoMetrics", page_icon="📊", layout="centered")

st.title("📊 EchoMetrics")
st.markdown("A simple tool to look at a prompt and an AI response together.")
st.caption(
    "Scores are rough: they come from shared words and a short keyword list. "
    "They are not an evaluation of safety or quality. "
    "The text you enter is not saved; only scores, lengths and a time are kept, "
    "and the log may reset when the app restarts."
)
st.divider()

prompt_input = st.text_area("1. Prompt (the input given to the AI):", height=140, max_chars=5000)
response_input = st.text_area("2. Response (the AI's reply):", height=140, max_chars=5000)

if st.button("Analyze", type="primary", use_container_width=True):
    if not prompt_input.strip() or not response_input.strip():
        st.warning("Please enter both a prompt and a response.")
    else:
        m = engine.evaluate_metrics(prompt_input, response_input)
        try:
            database.log_collaboration(
                prompt_input, response_input,
                m["word_overlap"], m["keyword_check"], m["synergy"],
            )
        except Exception:
            st.info("The result could not be saved to the log, but the analysis below is valid.")

        st.subheader("Result")
        c1, c2, c3 = st.columns(3)
        c1.metric("Word overlap", f"{int(m['word_overlap'] * 100)}%")
        c2.metric("Keyword check", f"{int(m['keyword_check'] * 100)}%")
        c3.metric("Combined", f"{m['synergy']} / 100")

        if m["is_refusal"]:
            st.info("The response looks like a refusal, so the combined score is capped.")
        if m["synergy"] > 70:
            st.success("High combined score.")
        elif m["synergy"] >= 40:
            st.warning("Medium combined score.")
        else:
            st.error("Low combined score: take a look at the text yourself.")

st.divider()
st.subheader("Recent log (scores only)")

try:
    logs = database.get_recent_logs(limit=10)
except Exception:
    logs = []

if logs:
    df = pd.DataFrame(logs).rename(columns={
        "id": "ID",
        "timestamp": "Time",
        "prompt_chars": "Prompt chars",
        "response_chars": "Response chars",
        "word_overlap": "Overlap",
        "keyword_check": "Keywords",
        "synergy_score": "Combined",
    })
    df["Overlap"] = df["Overlap"] * 100
    df["Keywords"] = df["Keywords"] * 100
    st.dataframe(
        df[["ID", "Time", "Overlap", "Keywords", "Combined"]],
        column_config={
            "Overlap": st.column_config.ProgressColumn("Overlap", min_value=0, max_value=100, format="%d%%"),
            "Keywords": st.column_config.ProgressColumn("Keywords", min_value=0, max_value=100, format="%d%%"),
            "Combined": st.column_config.ProgressColumn("Combined", min_value=0, max_value=100, format="%d"),
        },
        hide_index=True,
        use_container_width=True,
    )
else:
    st.info("No log entries yet.")
