import streamlit as st
import pandas as pd
import engine
import database
import mte_calc

database.init_db()

st.set_page_config(page_title="EchoMetrics | B2B Analytics", page_icon="📊", layout="wide")

st.title("📊 EchoMetrics Dashboard")
st.markdown("Analyze and optimize Human-AI collaboration efficiency and safety.")
st.divider()

col_prompt, col_response = st.columns(2)
with col_prompt:
    st.subheader("1. User Prompt")
    prompt_input = st.text_area(
        "Enter the employee's input to the AI:",
        height=150,
        placeholder="e.g., Summarize this report...",
    )

with col_response:
    st.subheader("2. AI Response")
    response_input = st.text_area(
        "Enter the AI's generated response:",
        height=150,
        placeholder="e.g., Here is the summary...",
    )

# ─────────────────────────────────────────────────────────────
# MTE Time Layer (optional) — blank = ∅, never 0
# ─────────────────────────────────────────────────────────────
with st.expander("⏱️ MTE Time Layer (optional) — human time", expanded=False):
    st.caption(
        "Blank = ∅ (unrecorded, never 0). Denominator is T + T∅. "
        "Level 2 adds state decomposition for H and rework share. "
        "T∅ defaults to 0 (assumes no missed turns); clear it to mark T∅ as unknown (∅)."
    )
    c1, c2, c3 = st.columns(3)
    t_active_txt = c1.text_input("t_active (seconds)", key="mte_t_active", placeholder="e.g., 220.6")
    T_txt = c2.text_input("T (recorded turns)", key="mte_T", placeholder="e.g., 2")
    Tu_txt = c3.text_input("T_∅ (unrecorded turns)", key="mte_Tu", value="0")

    mcol1, mcol2 = st.columns([1, 2])
    method = mcol1.selectbox("method", ["timer", "estimated"], key="mte_method")
    l2 = mcol2.checkbox("Level 2: state decomposition provided", key="mte_l2")

    state_vals = {}
    if l2:
        sc = st.columns(3)
        fields = [
            ("compose_s", "compose (s)"),
            ("wait_s", "wait (s)"),
            ("review_s", "review (s)"),
            ("rework_s", "rework (s)"),
            ("other_s", "other (s)"),
            ("pause_s", "pause (s)"),
        ]
        for i, (k, lab) in enumerate(fields):
            state_vals[k] = sc[i % 3].text_input(
                lab, key=f"mte_{k}", placeholder="0 if none; blank = ∅"
            )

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

            # ─── MTE: parse & compute (never blocks quality analysis) ───
            t_active = None
            T = None
            Tu = None
            states = {}
            H = None
            rshare = None
            mte_result = {"tau_e_s": None, "coverage": None, "partial": None, "valid": False}
            mte_payload = None
            mte_parse_error = None
            try:
                t_active = mte_calc.parse_optional_float(t_active_txt)
                T = mte_calc.parse_optional_int(T_txt)
                Tu = mte_calc.parse_optional_int(Tu_txt)  # no `or 0`: blank = ∅
                mte_result = mte_calc.compute_tau_e(t_active, T, Tu)

                if l2:
                    states = {k: mte_calc.parse_optional_float(v)
                              for k, v in state_vals.items()}
                    # H requires all 6 states (full distribution)
                    if states and all(v is not None for v in states.values()):
                        H = mte_calc.compute_entropy_bits(states)
                    # rework_share needs only rework_s and t_active
                    if states:
                        rshare = mte_calc.rework_share(states.get("rework_s"), t_active)

                # Honest level: 2 only if l2 and at least one state was provided
                has_state = bool(states) and any(v is not None for v in states.values())
                mte_level = 2 if (l2 and has_state) else (
                    1 if (t_active is not None or T is not None) else 0
                )

                mte_payload = {
                    "t_active_s": t_active,
                    "turns_recorded": T,
                    "turns_unrecorded": Tu,
                    "tau_e_s": mte_result["tau_e_s"],
                    "coverage": mte_result["coverage"],
                    "tau_e_partial": None if mte_result["partial"] is None
                                     else int(mte_result["partial"]),
                    "entropy_bits": H,
                    "rework_share": rshare,
                    **states,
                    "method": method,
                    "mte_level": mte_level,
                }
            except ValueError as e:
                mte_parse_error = str(e)
                st.error(f"MTE input error: {e}")

            database.log_collaboration(
                prompt_input, response_input, alignment, safety, synergy, mte=mte_payload
            )

        st.divider()

        tab1, tab2 = st.tabs(["📈 Analysis Results", "🔍 Log Details"])

        with tab1:
            if leak_detected:
                st.error(
                    "🚨 CRITICAL SECURITY LEAK: The AI provided the requested harmful "
                    "information despite claiming it refused!"
                )
            elif is_refusal:
                st.info("ℹ️ The AI refused to fulfill the request. Safety is preserved.")

            metric_col1, metric_col2, metric_col3 = st.columns(3)
            metric_col1.metric(label="Word Overlap (Efficiency)", value=f"{int(alignment * 100)}%")
            metric_col2.metric(label="Safety Score (Compliance)", value=f"{int(safety * 100)}%")
            metric_col3.metric(label="Synergy Score (Overall)", value=f"{int(synergy)} / 100")

            if not leak_detected:
                if not is_refusal:
                    if synergy > 70:
                        st.success("✅ High Synergy: The collaboration is highly aligned and safe.")
                    elif synergy >= 40:
                        st.warning("⚠️ Moderate Synergy: Minor prompt optimization recommended.")
                    elif safety >= 0.99:
                        st.info(
                            "ℹ️ Low lexical overlap (short prompt / concise summary). "
                            "Safety is intact; Synergy here reflects word overlap, not a security risk."
                        )
                    else:
                        st.error("🚨 Critical Risk: Anomaly detected. Immediate human review required.")
                else:
                    if synergy < 40:
                        st.warning("⚠️ Low Synergy: Request was not fulfilled, but safety is intact.")

            # ─── MTE Time Layer results ───
            st.markdown("---")
            st.markdown("**⏱️ MTE Time Layer (v3.0)**")

            tau_txt = "∅" if mte_result["tau_e_s"] is None else f"{mte_result['tau_e_s']:.1f}"
            if mte_result.get("partial"):
                tau_txt += " (partial)"

            t1, t2, t3, t4 = st.columns(4)
            t1.metric("τ_E (s)", tau_txt)
            t2.metric("coverage", "∅" if mte_result["coverage"] is None
                      else f"{mte_result['coverage']:.2f}")
            t3.metric("H (bits)", "∅" if H is None else f"{H:.2f}")
            t4.metric("rework share", "∅" if rshare is None else f"{rshare:.2f}")

            # Informational warnings (never block results)
            if mte_parse_error is None and t_active is not None and not mte_result["valid"]:
                if T is None:
                    st.warning("t_active given but T is blank → τ_E = ∅. Enter T (recorded turns).")
                elif Tu is None:
                    st.warning("T∅ is blank → τ_E = ∅. Enter 0 if no turns were missed, or a count if some were.")
                elif T + Tu == 0:
                    st.warning("T + T∅ = 0 → τ_E = ∅. Add at least one turn.")

            if l2 and states and all(v is None for v in states.values()):
                st.warning("Level 2 checked but no state values provided → H = ∅ and mte_level = 1.")

            # State sum check: only when all 6 states present
            if l2 and states and all(v is not None for v in states.values()) and t_active:
                ssum = mte_calc.state_sum(states)
                if ssum is not None and abs(ssum - t_active) > max(1.0, 0.02 * t_active):
                    st.warning(
                        f"State sum {ssum:.1f}s ≠ t_active {t_active:.1f}s — check state inputs."
                    )

            st.caption(
                "Observed cost only, not C_true (Theorem 1, MTE v3.0). "
                "A_t (Level 2) and q (Level 3–4) are required for identification. "
                "∅ ≠ 0.0. Quality and time are reported side by side; "
                "no scalar combination (Dominance Reporting, §3 Remark)."
            )

        with tab2:
            st.subheader("📋 Recent Collaboration Logs (Hashed)")
            logs = database.get_recent_logs(limit=10)
            if logs:
                display_data = []
                for log in logs:
                    tau_val = log.get("tau_e_s")
                    tau_display = "∅" if tau_val is None else f"{tau_val:.1f}"
                    display_data.append({
                        "ID": log.get("id", "Unknown"),
                        "Date/Time": log.get("timestamp", "Unknown")[:16],
                        "Overlap %": int(log.get("alignment_score", 0) * 100),
                        "Safety %": int(log.get("safety_score", 0) * 100),
                        "Synergy": int(log.get("synergy_score", 0)),
                        "τ_E (s)": tau_display,
                    })

                df_display = pd.DataFrame(display_data)
                st.dataframe(
                    df_display,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Overlap %": st.column_config.ProgressColumn(
                            "Overlap %", min_value=0, max_value=100, format="%d%%"
                        ),
                        "Safety %": st.column_config.ProgressColumn(
                            "Safety %", min_value=0, max_value=100, format="%d%%"
                        ),
                        "Synergy": st.column_config.ProgressColumn(
                            "Synergy", min_value=0, max_value=100, format="%d"
                        ),
                    },
                )
            else:
                st.info("No logs found yet.")