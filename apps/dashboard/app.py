import requests
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd

API_BASE = "http://localhost:8000"

st.set_page_config(
    page_title="AI Platform Dashboard",
    layout="wide",
)

st.title("Multi-Agent AI Platform Dashboard")

# Sidebar controls
st.sidebar.header("Controls")
question = st.sidebar.text_input(
    "Ask a question",
    "Who is Nayeemuddin?",
)

if st.sidebar.button("Run Workflow"):
    try:
        # Ask endpoint
        response = requests.post(
            f"{API_BASE}/ask",
            json={"question": question},
            timeout=300,
        )

        if response.status_code != 200:
            st.error(
                f"API Error {response.status_code}"
            )

            try:
                st.json(response.json())
            except Exception:
                st.text(response.text)

            st.stop()

        st.session_state["ask_response"] = (
            response.json()
        )

        # Trace endpoint
        trace_response = requests.get(
            f"{API_BASE}/trace",
            timeout=30,
        )

        if trace_response.status_code == 200:
            st.session_state["trace"] = (
                trace_response.json()
            )

        # Mermaid endpoint
        mermaid_response = requests.get(
            f"{API_BASE}/trace/mermaid",
            timeout=30,
        )

        if mermaid_response.status_code == 200:
            st.session_state["mermaid"] = (
                mermaid_response.json().get(
                    "mermaid",
                    ""
                )
            )

    except Exception as e:
        st.error(f"Dashboard Error: {e}")
        st.stop()

# Answer section
if "ask_response" in st.session_state:
    result = st.session_state["ask_response"]

    st.header("Answer")
    st.write(result["answer"])

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Recommended Action",
        result.get("recommended_action"),
    )

    col2.metric(
        "Confidence",
        f"{result.get('confidence', 0):.2f}",
    )

    col3.metric(
        "Risk Level",
        result.get("risk_level"),
    )

    st.subheader("Citations")
    citations = result.get("citations", [])

    if citations:
        for citation in citations:
            st.write(f"- {citation}")
    else:
        st.write("No citations available.")

# Trace and Latency Chart
if "trace" in st.session_state:
    trace = st.session_state["trace"]

    st.header("Workflow Trace")
    st.json(trace)

    if "agents" in trace and trace["agents"]:
        st.subheader("Agent Latency (ms)")

        df = pd.DataFrame(
            [
                {
                    "Agent": agent["agent"],
                    "Duration (ms)": agent["duration_ms"],
                }
                for agent in trace["agents"]
            ]
        )

        st.bar_chart(
            df.set_index("Agent")
        )

        st.subheader("Agent Execution Table")
        st.dataframe(df)

# Mermaid Diagram
if "mermaid" in st.session_state:
    st.header("Workflow Diagram")

    mermaid_code = st.session_state["mermaid"]

    components.html(
        f"""
        <script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
        <script>
            mermaid.initialize({{ startOnLoad: true }});
        </script>
        <div class="mermaid">
        {mermaid_code}
        </div>
        """,
        height=600,
        scrolling=True,
    )

    with st.expander("View Mermaid Source"):
        st.code(
            mermaid_code,
            language="mermaid",
        )

# Metrics
st.header("Prometheus Metrics")

try:
    metrics = requests.get(
        f"{API_BASE}/metrics",
        timeout=30,
    )
    metrics.raise_for_status()
    st.text(metrics.text[:5000])
except Exception as e:
    st.error(f"Unable to fetch metrics: {e}")
