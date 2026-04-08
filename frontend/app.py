import streamlit as st
import requests
import os
from datetime import datetime

API_URL = os.environ.get("BACKEND_URL", "http://localhost:8000")

# ─── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Chief of Staff",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* Global Reset */
    *, *::before, *::after { box-sizing: border-box; }

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Dark Background */
    .stApp {
        background: linear-gradient(135deg, #0f0f1a 0%, #1a1a2e 50%, #16213e 100%);
        min-height: 100vh;
    }

    /* Main container */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }

    /* ── Hero Header ── */
    .hero-header {
        background: linear-gradient(135deg, rgba(99,102,241,0.15) 0%, rgba(139,92,246,0.15) 100%);
        border: 1px solid rgba(99,102,241,0.3);
        border-radius: 20px;
        padding: 2rem 2.5rem;
        margin-bottom: 2rem;
        backdrop-filter: blur(10px);
        position: relative;
        overflow: hidden;
    }
    .hero-header::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -20%;
        width: 400px;
        height: 400px;
        background: radial-gradient(circle, rgba(139,92,246,0.15) 0%, transparent 70%);
        border-radius: 50%;
    }
    .hero-title {
        font-size: 2.4rem;
        font-weight: 700;
        background: linear-gradient(135deg, #a78bfa, #818cf8, #60a5fa);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 0;
        line-height: 1.2;
    }
    .hero-subtitle {
        color: rgba(255,255,255,0.6);
        font-size: 1.05rem;
        margin-top: 0.5rem;
        font-weight: 400;
    }

    /* ── Status Badges ── */
    .status-row {
        display: flex;
        gap: 0.75rem;
        flex-wrap: wrap;
        margin-top: 1rem;
    }
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.3rem 0.8rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 500;
    }
    .badge-green  { background: rgba(34,197,94,0.15);  color: #4ade80; border: 1px solid rgba(34,197,94,0.3);  }
    .badge-yellow { background: rgba(234,179,8,0.15);  color: #facc15; border: 1px solid rgba(234,179,8,0.3);  }
    .badge-blue   { background: rgba(59,130,246,0.15); color: #60a5fa; border: 1px solid rgba(59,130,246,0.3); }
    .badge-purple { background: rgba(139,92,246,0.15); color: #a78bfa; border: 1px solid rgba(139,92,246,0.3); }
    .badge-red    { background: rgba(239,68,68,0.15);  color: #f87171; border: 1px solid rgba(239,68,68,0.3);  }

    /* ── Query Input Card ── */
    .input-card {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        backdrop-filter: blur(10px);
    }

    /* ── Result Cards ── */
    .result-card {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px;
        padding: 1.25rem;
        margin-bottom: 0.75rem;
        transition: border-color 0.2s;
    }
    .result-card:hover { border-color: rgba(139,92,246,0.4); }
    .result-card h4 { color: #e2e8f0; font-size: 0.97rem; margin: 0 0 0.4rem 0; font-weight: 600; }
    .result-card p  { color: rgba(255,255,255,0.55); font-size: 0.85rem; margin: 0; line-height: 1.5; }

    /* ── Section Headers ── */
    .section-header {
        display: flex;
        align-items: center;
        gap: 0.6rem;
        font-size: 1.05rem;
        font-weight: 600;
        color: #e2e8f0;
        margin-bottom: 1rem;
        padding-bottom: 0.5rem;
        border-bottom: 1px solid rgba(255,255,255,0.08);
    }

    /* ── Source Badge ── */
    .src-live   { background: rgba(34,197,94,0.15); color: #4ade80; padding: 0.15rem 0.5rem; border-radius: 4px; font-size: 0.7rem; font-weight: 600; }
    .src-local  { background: rgba(234,179,8,0.15); color: #facc15; padding: 0.15rem 0.5rem; border-radius: 4px; font-size: 0.7rem; font-weight: 600; }

    /* ── Log Entry ── */
    .log-entry {
        display: flex;
        align-items: flex-start;
        gap: 0.75rem;
        padding: 0.6rem 0;
        border-bottom: 1px solid rgba(255,255,255,0.05);
        font-size: 0.82rem;
    }
    .log-time  { color: rgba(255,255,255,0.35); white-space: nowrap; font-family: monospace; }
    .log-agent { color: #818cf8; font-weight: 600; white-space: nowrap; min-width: 120px; }
    .log-action { color: rgba(255,255,255,0.65); }

    /* ── Streamlit native overrides ── */
    .stTextInput input, .stTextArea textarea {
        background: rgba(255,255,255,0.07) !important;
        border: 1px solid rgba(255,255,255,0.15) !important;
        border-radius: 10px !important;
        color: #e2e8f0 !important;
        font-family: 'Inter', sans-serif !important;
    }
    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: rgba(139,92,246,0.6) !important;
        box-shadow: 0 0 0 2px rgba(139,92,246,0.15) !important;
    }
    .stButton > button {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 0.6rem 1.5rem !important;
        font-weight: 600 !important;
        font-family: 'Inter', sans-serif !important;
        transition: opacity 0.2s, transform 0.1s !important;
        width: 100%;
    }
    .stButton > button:hover { opacity: 0.9 !important; transform: translateY(-1px) !important; }
    .stButton > button:active { transform: translateY(0) !important; }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: rgba(15,15,26,0.9) !important;
        border-right: 1px solid rgba(255,255,255,0.08) !important;
    }
    [data-testid="stSidebar"] .block-container { padding-top: 1.5rem; }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(255,255,255,0.04) !important;
        border-radius: 10px !important;
        padding: 0.3rem !important;
        gap: 0.3rem !important;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px !important;
        color: rgba(255,255,255,0.5) !important;
        font-weight: 500 !important;
        font-family: 'Inter', sans-serif !important;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(139,92,246,0.25) !important;
        color: #a78bfa !important;
    }

    /* Spinner */
    .stSpinner > div { border-top-color: #8b5cf6 !important; }

    /* Expander */
    .streamlit-expanderHeader {
        background: rgba(255,255,255,0.04) !important;
        border-radius: 10px !important;
        color: #e2e8f0 !important;
        font-family: 'Inter', sans-serif !important;
    }

    /* Metrics */
    [data-testid="metric-container"] {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 12px;
        padding: 1rem;
    }
    [data-testid="metric-container"] label { color: rgba(255,255,255,0.5) !important; font-size: 0.8rem !important; }
    [data-testid="metric-container"] [data-testid="stMetricValue"] { color: #a78bfa !important; font-size: 1.8rem !important; font-weight: 700 !important; }

    /* Success/Error boxes */
    .element-container .stAlert { border-radius: 12px !important; }

    /* Divider */
    hr { border-color: rgba(255,255,255,0.08) !important; }

    /* Sidebar section title */
    .sidebar-section {
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: rgba(255,255,255,0.4);
        margin: 1.2rem 0 0.5rem 0;
    }
    .sidebar-item {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 8px;
        padding: 0.5rem 0.75rem;
        margin-bottom: 0.4rem;
        font-size: 0.82rem;
        color: rgba(255,255,255,0.7);
    }
</style>
""", unsafe_allow_html=True)


# ─── Helpers ────────────────────────────────────────────────────────────────
def get_source_badge(source: str) -> str:
    if "live" in source.lower():
        label = source.replace("live_google_", "").replace("_", " ").title()
        return f'<span class="src-live">✓ Live {label}</span>'
    return '<span class="src-local">⚡ Local DB</span>'

def check_health():
    try:
        r = requests.get(f"{API_URL}/health", timeout=3)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None


# ─── Sidebar ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🤖 Chief of Staff")
    st.markdown("---")

    health = check_health()
    if health:
        st.markdown('<p class="sidebar-section">System Status</p>', unsafe_allow_html=True)
        col_a, col_b = st.columns(2)
        with col_a:
            if health.get("gemini_configured"):
                st.markdown('<span class="status-badge badge-green">✓ Gemini</span>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="status-badge badge-yellow">⚡ Mock AI</span>', unsafe_allow_html=True)
        with col_b:
            if health.get("google_oauth_token_exists"):
                st.markdown('<span class="status-badge badge-green">✓ Google</span>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="status-badge badge-yellow">No OAuth</span>', unsafe_allow_html=True)
        
        st.markdown("---")
        if st.button("🗑️ Clear History", use_container_width=True):
            try:
                r = requests.post(f"{API_URL}/clear-history", timeout=5)
                if r.status_code == 200:
                    st.success("History cleared!")
                    st.rerun()
                else:
                    st.error("Failed to clear history")
            except Exception as e:
                st.error(f"Error: {e}")
    else:
        st.error("⚠️ Backend offline")

    st.markdown("---")

    # Recent data
    st.markdown('<p class="sidebar-section">Recent Tasks</p>', unsafe_allow_html=True)
    try:
        tasks = requests.get(f"{API_URL}/tasks", timeout=3).json()
        if tasks:
            for t in tasks[-5:][::-1]:
                st.markdown(f'<div class="sidebar-item">📋 {t["title"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="sidebar-item" style="color:rgba(255,255,255,0.3)">No tasks yet</div>', unsafe_allow_html=True)
    except Exception:
        st.markdown('<div class="sidebar-item" style="color:rgba(255,255,255,0.3)">—</div>', unsafe_allow_html=True)

    st.markdown('<p class="sidebar-section">Recent Events</p>', unsafe_allow_html=True)
    try:
        events = requests.get(f"{API_URL}/events", timeout=3).json()
        if events:
            for e in events[-5:][::-1]:
                st.markdown(f'<div class="sidebar-item">📅 {e["title"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="sidebar-item" style="color:rgba(255,255,255,0.3)">No events yet</div>', unsafe_allow_html=True)
    except Exception:
        st.markdown('<div class="sidebar-item" style="color:rgba(255,255,255,0.3)">—</div>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("""
    <div style="font-size:0.75rem; color:rgba(255,255,255,0.3); text-align:center; line-height:1.6;">
    Powered by Google Gemini<br>
    FastAPI + Streamlit<br>
    Multi-Agent Architecture
    </div>
    """, unsafe_allow_html=True)


# ─── Hero Header ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-header">
    <h1 class="hero-title">🤖 AI Chief of Staff</h1>
    <p class="hero-subtitle">Your personal AI coordinator — delegate anything. I'll break it down, schedule it, and get it done.</p>
    <div class="status-row">
        <span class="status-badge badge-purple">⚡ Multi-Agent</span>
        <span class="status-badge badge-blue">📅 Calendar Integration</span>
        <span class="status-badge badge-blue">✅ Task Management</span>
        <span class="status-badge badge-blue">📝 Document Generation</span>
    </div>
</div>
""", unsafe_allow_html=True)


# ─── Query Input ─────────────────────────────────────────────────────────────
st.markdown('<div class="input-card">', unsafe_allow_html=True)
st.markdown("**💬 What would you like me to coordinate?**")

example_queries = [
    "Plan my product launch next Friday",
    "Organize a team sprint planning session for next week",
    "Help me prepare for a board presentation on Q3 results",
    "Set up onboarding for a new team member joining Monday",
]

col_input, col_examples = st.columns([3, 1])
with col_input:
    query = st.text_area(
        "Your request",
        value="Plan my product launch next Friday",
        height=90,
        label_visibility="collapsed",
        placeholder="E.g. 'Organize a team sprint planning for next Monday'",
        key="main_query"
    )
with col_examples:
    st.markdown("**Quick examples:**")
    for i, ex in enumerate(example_queries[:3]):
        if st.button(f"💡 {ex[:35]}...", key=f"ex_{i}", use_container_width=True):
            st.session_state.main_query = ex
            st.rerun()

submitted = st.button("🚀 Send to Chief of Staff", use_container_width=False, key="submit_btn")
st.markdown('</div>', unsafe_allow_html=True)


# ─── Process Query ───────────────────────────────────────────────────────────
if submitted and query and query.strip():
    with st.spinner("The Chief of Staff is orchestrating your request... ⚙️"):
        try:
            response = requests.post(
                f"{API_URL}/query",
                json={"query": query},
                timeout=60
            )

            if response.status_code == 200:
                data = response.json()

                tasks  = data.get("tasks",  [])
                events = data.get("events", [])
                notes  = data.get("notes",  [])
                logs   = data.get("execution_log", [])

                # ── Summary Metrics ──────────────────────────────────────────
                st.markdown("### ✅ Plan Executed")

                m1, m2, m3, m4 = st.columns(4)
                with m1: st.metric("Tasks Created", len(tasks),   delta="↑ new", delta_color="normal")
                with m2: st.metric("Events Scheduled", len(events), delta="↑ new", delta_color="normal")
                with m3: st.metric("Docs Generated", len(notes),  delta="↑ new", delta_color="normal")
                with m4: st.metric("Agent Steps", len([l for l in logs if l.get("agent") != "System"]))

                st.markdown("---")

                # ── Tabs ─────────────────────────────────────────────────────
                tab1, tab2, tab3, tab4 = st.tabs(
                    ["📋 Tasks", "📅 Events", "📝 Documents", "🕵️ Agent Trace"]
                )

                # Tab 1: Tasks
                with tab1:
                    st.markdown('<div class="section-header">📋 Tasks Created</div>', unsafe_allow_html=True)
                    if not tasks:
                        st.info("No tasks were created for this request.")
                    else:
                        for t in tasks:
                            src_badge = get_source_badge(t.get("source", "local"))
                            st.markdown(f"""
                            <div class="result-card">
                                <h4>✅ {t.get("title", "Untitled Task")} &nbsp; {src_badge}</h4>
                                <p>{t.get("description", "—")}</p>
                            </div>
                            """, unsafe_allow_html=True)
                            if t.get("google_task_id"):
                                st.caption(f"Google Task ID: `{t['google_task_id']}`")

                # Tab 2: Events
                with tab2:
                    st.markdown('<div class="section-header">📅 Events Scheduled</div>', unsafe_allow_html=True)
                    if not events:
                        st.info("No events were scheduled for this request.")
                    else:
                        for e in events:
                            src_badge = get_source_badge(e.get("source", "local"))
                            start = e.get("start_time", "")
                            end   = e.get("end_time", "")
                            # Format datetime nicely
                            try:
                                start_dt = datetime.fromisoformat(start.replace("Z", "+00:00"))
                                start_fmt = start_dt.strftime("%b %d, %Y · %H:%M")
                            except Exception:
                                start_fmt = start
                            try:
                                end_dt = datetime.fromisoformat(end.replace("Z", "+00:00"))
                                end_fmt = end_dt.strftime("%H:%M")
                            except Exception:
                                end_fmt = end

                            st.markdown(f"""
                            <div class="result-card">
                                <h4>📅 {e.get("title", "Untitled Event")} &nbsp; {src_badge}</h4>
                                <p>🕐 {start_fmt} – {end_fmt}</p>
                                <p style="margin-top:0.4rem">{e.get("description", "")}</p>
                            </div>
                            """, unsafe_allow_html=True)
                            if e.get("google_link"):
                                st.markdown(f"[🔗 Open in Google Calendar]({e['google_link']})")

                # Tab 3: Documents / Notes
                with tab3:
                    st.markdown('<div class="section-header">📝 Documents Generated</div>', unsafe_allow_html=True)
                    if not notes:
                        st.info("No documents were generated for this request.")
                    else:
                        for n in notes:
                            src_badge = get_source_badge(n.get("source", "local"))
                            content   = n.get("content", n.get("description", ""))

                            with st.expander(
                                f"📄 {n.get('title', 'Untitled Document')}",
                                expanded=True
                            ):
                                st.markdown(f"{src_badge}", unsafe_allow_html=True)
                                if content:
                                    st.markdown(content)
                                else:
                                    st.caption("No content available.")
                                if n.get("google_link"):
                                    st.markdown(f"\n[🔗 Open in Google Docs]({n['google_link']})")

                # Tab 4: Agent Trace
                with tab4:
                    st.markdown('<div class="section-header">🕵️ Agent Execution Trace</div>', unsafe_allow_html=True)
                    if not logs:
                        st.info("No logs recorded.")
                    else:
                        # Show most recent 20 logs
                        for log in logs[-20:]:
                            time_str = log.get("timestamp", "")[:19].replace("T", " ")
                            agent    = log.get("agent", "—")
                            action   = log.get("action", "—")
                            st.markdown(f"""
                            <div class="log-entry">
                                <span class="log-time">{time_str}</span>
                                <span class="log-agent">{agent}</span>
                                <span class="log-action">{action}</span>
                            </div>
                            """, unsafe_allow_html=True)

            else:
                st.error(f"⚠️ Backend error ({response.status_code}): {response.text}")

        except requests.exceptions.ConnectionError:
            st.error("""
            **❌ Cannot connect to the backend API.**

            Make sure the FastAPI server is running:
            ```bash
            cd backend
            python -m uvicorn main:app --reload --port 8000
            ```
            """)
        except requests.exceptions.Timeout:
            st.error("⏱️ The request timed out. The AI is taking too long — please try again.")
        except Exception as ex:
            st.error(f"Unexpected error: {str(ex)}")

elif submitted and (not query or not query.strip()):
    st.warning("Please enter a request before submitting.")
