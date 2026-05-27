import os
import sys
import tempfile
import time

import streamlit as st

# Ensure imports work from project root
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from context import fresh_context
from orchestrator import run_orchestrator

from agents import (
    hermione_granger,
    levi_ackerman,
    jarvis,
    vinsmoke_sanji,
    sherlock_holmes,
    leonardo_davinci,
    rick_sanchez,
    doraemon,
)

AGENT_MAP = {
    "hermione_granger": hermione_granger.run,
    "levi_ackerman": levi_ackerman.run,
    "jarvis": jarvis.run,
    "vinsmoke_sanji": vinsmoke_sanji.run,
    "sherlock_holmes": sherlock_holmes.run,
    "leonardo_davinci": leonardo_davinci.run,
    "rick_sanchez": rick_sanchez.run,
    "doraemon": doraemon.run,
}

AGENT_DISPLAY = {
    "hermione_granger": ("Hermione Granger", "Problem Analyst"),
    "levi_ackerman": ("Levi Ackerman", "Data Hunter"),
    "jarvis": ("JARVIS", "Data Ingestor"),
    "vinsmoke_sanji": ("Vinsmoke Sanji", "Data Cleaner"),
    "sherlock_holmes": ("Sherlock Holmes", "EDA Agent"),
    "leonardo_davinci": ("Leonardo DaVinci", "Visualization Agent"),
    "rick_sanchez": ("Rick Sanchez", "Insight Agent"),
    "doraemon": ("Doraemon", "Report Agent"),
}

st.set_page_config(
    page_title="Nexus Analytics",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Dark theme + custom styles
st.markdown(
    """
    <style>
    :root {
        --bg: #0d1117;
        --surface: #161b22;
        --border: #30363d;
        --accent: #58a6ff;
        --accent2: #f78166;
        --text: #e6edf3;
        --muted: #8b949e;
    }
    html, body, [data-testid="stAppViewContainer"] {
        background-color: var(--bg);
        color: var(--text);
    }
    [data-testid="stSidebar"] { background-color: var(--surface); }
    h1, h2, h3, h4 { color: var(--accent) !important; }
    .stButton > button {
        background: linear-gradient(135deg, #1f6feb, #388bfd);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 2rem;
        font-weight: 600;
        font-size: 1rem;
        transition: transform 0.1s;
    }
    .stButton > button:hover { transform: scale(1.02); }
    .stTextArea textarea {
        background-color: var(--surface) !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
        border-radius: 8px;
    }
    .agent-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 10px;
        padding: 0.75rem 1.25rem;
        margin: 0.4rem 0;
        display: flex;
        align-items: center;
        gap: 1rem;
    }
    .agent-name { font-weight: 700; color: var(--accent); }
    .agent-role { color: var(--muted); font-size: 0.85rem; }
    .status-waiting { color: var(--muted); }
    .status-working { color: #f0b040; }
    .status-done { color: #3fb950; }
    .status-error { color: var(--accent2); }
    .nexus-header {
        text-align: center;
        padding: 2rem 0 1rem;
    }
    .nexus-title {
        font-size: 2.8rem;
        font-weight: 900;
        background: linear-gradient(90deg, #58a6ff, #bc8cff, #f78166);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    .nexus-subtitle {
        color: var(--muted);
        font-size: 1.1rem;
        margin-top: 0.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Session state init
if "context" not in st.session_state:
    st.session_state.context = None
if "pipeline_done" not in st.session_state:
    st.session_state.pipeline_done = False
if "running" not in st.session_state:
    st.session_state.running = False

# Header
st.markdown(
    """
    <div class="nexus-header">
        <div class="nexus-title">⚡ Nexus Analytics</div>
        <div class="nexus-subtitle">Multi-Agent Data Analysis System</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()

# Input section
col1, col2 = st.columns([3, 1])
with col1:
    question = st.text_area(
        "What do you want to analyze?",
        placeholder="e.g. Thailand GDP trend 2015-2024, or upload a CSV and ask questions about it",
        height=120,
        key="question_input",
    )

with col2:
    uploaded_file = st.file_uploader(
        "Upload data (optional)",
        type=["csv", "xlsx", "xls"],
        key="file_upload",
        help="Upload CSV or Excel — Levi Ackerman will be skipped, JARVIS reads your file directly",
    )

_, btn_col, _ = st.columns([2, 1, 2])
with btn_col:
    assemble_clicked = st.button("⚡ Run Nexus Analytics", use_container_width=True)

st.divider()


def _status_icon(status: str) -> str:
    if status == "waiting":
        return "⏳"
    if "working" in status:
        return "⚙️"
    if "done" in status:
        return "✅"
    if "error" in status:
        return "❌"
    return "•"


def run_pipeline(ctx: dict, pipeline: list, progress_placeholder) -> dict:
    status_states = {name: "waiting" for name in pipeline}

    def render_board():
        cards = ""
        for agent in pipeline:
            name, role = AGENT_DISPLAY.get(agent, (agent, ""))
            st_val = status_states[agent]
            icon = _status_icon(st_val)
            css_cls = f"status-{st_val.split(':')[0]}"
            cards += (
                f'<div class="agent-card">'
                f'<span style="font-size:1.3rem">{icon}</span>'
                f'<div><div class="agent-name">{name}</div>'
                f'<div class="agent-role">{role}</div></div>'
                f'<div style="margin-left:auto" class="{css_cls}">{st_val}</div>'
                f'</div>'
            )
        progress_placeholder.markdown(cards, unsafe_allow_html=True)

    render_board()

    for agent_name in pipeline:
        fn = AGENT_MAP.get(agent_name)
        if fn is None:
            status_states[agent_name] = "skipped"
            render_board()
            continue

        status_states[agent_name] = "working..."
        render_board()

        ctx = fn(ctx)

        # Pull latest status from agent_logs
        agent_logs = [l for l in ctx["agent_logs"] if l.get("agent") == agent_name]
        last_log = agent_logs[-1] if agent_logs else {}
        last_status = last_log.get("status", "done")
        status_states[agent_name] = last_status
        render_board()

    return ctx


# Main logic
if assemble_clicked and question.strip():
    st.session_state.pipeline_done = False
    st.session_state.running = True

    ctx = fresh_context()
    ctx["user_question"] = question.strip()

    # Handle file upload
    if uploaded_file is not None:
        suffix = "." + uploaded_file.name.split(".")[-1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded_file.getbuffer())
            ctx["uploaded_file_path"] = tmp.name
        ctx["has_uploaded_data"] = True

    # Run orchestrator
    with st.spinner("Bruce Wayne is planning the mission..."):
        ctx = run_orchestrator(ctx)

    pipeline = ctx["analysis_plan"].get("pipeline", [])

    st.markdown("### Nexus Analytics is running...")
    progress_placeholder = st.empty()

    ctx = run_pipeline(ctx, pipeline, progress_placeholder)

    st.session_state.context = ctx
    st.session_state.pipeline_done = True
    st.session_state.running = False
    st.rerun()

elif assemble_clicked and not question.strip():
    st.warning("Please enter a question before assembling the Council.")

# Results
if st.session_state.pipeline_done and st.session_state.context is not None:
    ctx = st.session_state.context
    st.divider()
    st.markdown("### Results")

    tab_charts, tab_insights, tab_report, tab_data, tab_logs = st.tabs(
        ["📊 Charts", "💡 Insights", "📄 Full Report", "🗃️ Data", "🔍 Agent Logs"]
    )

    with tab_charts:
        charts = ctx.get("charts", [])
        if charts:
            for i, fig in enumerate(charts):
                st.plotly_chart(fig, use_container_width=True, key=f"chart_{i}")
        else:
            st.info("No charts were generated.")

    with tab_insights:
        insights = ctx.get("insights", "")
        if insights:
            st.markdown(insights)
        else:
            st.info("No insights generated.")

    with tab_report:
        report = ctx.get("report_markdown", "")
        if report:
            st.markdown(report)
        else:
            st.info("No report generated.")

    with tab_data:
        clean_df = ctx.get("clean_dataframe")
        raw_df = ctx.get("raw_dataframe")
        if clean_df is not None and not clean_df.empty:
            st.markdown("**Clean DataFrame**")
            st.dataframe(clean_df, use_container_width=True)
        elif raw_df is not None:
            st.markdown("**Raw DataFrame** (cleaning may have failed)")
            st.dataframe(raw_df, use_container_width=True)
        else:
            st.info("No data loaded.")

    with tab_logs:
        logs = ctx.get("agent_logs", [])
        if logs:
            for entry in logs:
                agent = entry.get("agent", "unknown")
                status = entry.get("status", "")
                if status:
                    icon = _status_icon(status)
                    st.markdown(f"`{agent}` — {icon} {status}")
        else:
            st.info("No logs.")

    # PDF download
    pdf_path = ctx.get("pdf_path")
    if pdf_path and os.path.exists(pdf_path):
        with open(pdf_path, "rb") as f:
            pdf_bytes = f.read()
        st.divider()
        raw_question = ctx.get("user_question", "report")
        safe_name = "".join(c if c.isalnum() or c in " _-" else "" for c in raw_question).strip()
        safe_name = safe_name[:60].strip().replace(" ", "_") or "report"
        pdf_filename = f"{safe_name}.pdf"
        st.download_button(
            label="📥 Download Full Report (PDF)",
            data=pdf_bytes,
            file_name=pdf_filename,
            mime="application/pdf",
            use_container_width=False,
        )
