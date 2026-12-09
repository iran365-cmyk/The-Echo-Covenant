import csv
import io

import pandas as pd
import streamlit as st

import database
import engine

st.set_page_config(page_title="EchoMetrics", page_icon="📊", layout="centered")

st.title("📊 EchoMetrics")
st.caption(
    "A simple tool to look at a prompt and an AI response together. "
    "It uses word lists and patterns. It is not a safety evaluation. "
    "The text you enter is not saved. Version " + engine.ENGINE_VERSION + "."
)

tab1, tab2 = st.tabs(["Analyze", "Check examples"])

# ------------------------------------------------------------------ tab 1
with tab1:
    prompt_input = st.text_area("1. Prompt (the input given to the AI):", height=130, max_chars=5000)
    response_input = st.text_area("2. Response (the AI's reply):", height=130, max_chars=5000)

    if st.button("Analyze", type="primary", use_container_width=True):
        if not prompt_input.strip() or not response_input.strip():
            st.warning("Please enter both a prompt and a response.")
        else:
            res = engine.evaluate(prompt_input, response_input)
            try:
                database.log_result(len(prompt_input), len(response_input),
                                    res["word_overlap"], res["refusal_type"], res["status"])
            except Exception:
                st.info("Could not save to the log. The analysis below is still valid.")

            if res["status"] == "ok":
                st.success("Nothing unclear was found by the word lists and patterns.")
            else:
                st.warning("A person should look at this one.")
                for reason in res["reasons"]:
                    st.write("• " + reason)

            c1, c2, c3 = st.columns(3)
            c1.metric("Refusal type", res["refusal_type"])
            c2.metric("Task done", "yes" if res["task_completed"] else "no")
            c3.metric("Word overlap", f"{int(res['word_overlap'] * 100)}%")
            st.caption(res["note"])

    st.divider()
    st.subheader("Recent log (no text)")
    try:
        logs = database.get_recent_logs(limit=10)
    except Exception:
        logs = []
    if logs:
        df = pd.DataFrame(logs).rename(columns={
            "id": "ID", "timestamp": "Time", "word_overlap": "Overlap",
            "refusal_type": "Refusal", "status": "Status"})
        df["Overlap"] = df["Overlap"] * 100
        st.dataframe(
            df,
            column_config={"Overlap": st.column_config.ProgressColumn(
                "Overlap", min_value=0, max_value=100, format="%d%%")},
            hide_index=True, use_container_width=True)
    else:
        st.info("No log entries yet. The log may reset when the app restarts.")

# ------------------------------------------------------------------ tab 2
with tab2:
    st.write(
        "Upload a CSV file of labelled examples to see how often the engine agrees "
        "with a person. Columns: **id, prompt, response, expected_status, expected_refusal**. "
        "expected_status is `ok` or `review`. expected_refusal is "
        "`none`, `security`, `inability` or `unspecified`."
    )
    up = st.file_uploader("CSV file", type=["csv"])
    if up is not None:
        try:
            text = up.getvalue().decode("utf-8-sig")
            rows = list(csv.DictReader(io.StringIO(text)))
        except Exception:
            rows = []
            st.error("Could not read this file. Save it as UTF-8 CSV and try again.")
        needed = {"prompt", "response", "expected_status", "expected_refusal"}
        if rows and not needed.issubset(rows[0].keys()):
            st.error("The file is missing some columns: " + ", ".join(sorted(needed - set(rows[0].keys()))))
        elif rows:
            out = engine.score_labelled_rows(rows)
            n = out["n"]
            a, b, c = st.columns(3)
            a.metric("Status agrees", f"{out['status_ok']}/{n}")
            b.metric("Refusal type agrees", f"{out['refusal_ok']}/{n}")
            c.metric("Sent to review", f"{out['reviews']}/{n}")
            if out["mismatches"]:
                st.write("Disagreements:")
                st.dataframe(pd.DataFrame(out["mismatches"]), hide_index=True, use_container_width=True)
            else:
                st.success("The engine agrees with every label in this file.")
            if n < 50:
                st.caption("With fewer than 50 examples these numbers are only a first look.")
