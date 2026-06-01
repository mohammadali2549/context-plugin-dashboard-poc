import streamlit as st
import pandas as pd
import json
import altair as alt
from pathlib import Path

st.set_page_config(page_title="PayPal Context Plugin Insights", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

:root {
  --bg: #f8f9fb;
  --surface: #ffffff;
  --surface-alt: #f1f3f7;
  --border: #e3e6ec;
  --text: #1c1e27;
  --text-2: #4b5068;
  --text-3: #8890a4;
  --primary: #003087;
  --accent: #0070ba;
  --green: #0d8a6a;
  --green-bg: #edf8f4;
  --amber: #b8860b;
  --amber-bg: #fdf8ed;
  --radius: 10px;
  --shadow: 0 1px 4px rgba(0,0,0,.06);
}

html, body, [data-testid="stAppViewContainer"] {
  background: var(--bg) !important;
  font-family: 'Inter', -apple-system, sans-serif !important;
}
[data-testid="stAppViewContainer"] > .main { background: var(--bg) !important; }
[data-testid="stHeader"] { background: transparent !important; }
#MainMenu, footer, [data-testid="stToolbar"] { visibility: hidden; }
[data-testid="stSidebarNav"], [data-testid="stSidebar"], section[data-testid="stSidebar"] { display: none !important; }
[data-testid="stAppViewContainer"] { margin-left: 0 !important; }
[data-testid="stAppViewContainer"] > .main .block-container {
  max-width: 2000px !important;
  padding-left: 2rem !important;
  padding-right: 2rem !important;
  margin-left: auto !important;
  margin-right: auto !important;
  width: 100% !important;
}
section.main > div.block-container {
  max-width: 2000px !important;
  margin-left: auto !important;
  margin-right: auto !important;
}

.page-header {
  background: var(--primary);
  color: #fff;
  border-radius: var(--radius);
  padding: 28px 32px 22px;
  margin-bottom: 28px;
}
.header-brand { font-size: 12px; font-weight: 700; opacity: .7; margin-bottom: 10px; letter-spacing: .3px; text-transform: uppercase; }
.header-title { font-size: 22px; font-weight: 800; letter-spacing: -.3px; margin-bottom: 4px; }
.header-sub { font-size: 12px; opacity: .6; }

.metrics-grid {
  display: grid;
  gap: 12px;
  margin-bottom: 28px;
}
.metrics-grid.cols-4 { grid-template-columns: repeat(4, 1fr); }
.metrics-grid.cols-8 { grid-template-columns: repeat(8, 1fr); }
.metric-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 18px 14px;
  text-align: center;
  box-shadow: var(--shadow);
}
.metric-val {
  font-size: 26px;
  font-weight: 800;
  color: var(--primary);
  line-height: 1;
  margin-bottom: 6px;
}
.metric-label {
  font-size: 10px;
  color: var(--text-3);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: .5px;
  line-height: 1.4;
}

.section-head {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: .7px;
  color: var(--text-3);
  margin-bottom: 12px;
  margin-top: 4px;
}

.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
  box-shadow: var(--shadow);
  margin-bottom: 24px;
}

.bar-wrap { padding: 18px 20px 14px; }
.bar-row { display: flex; align-items: center; gap: 12px; margin-bottom: 12px; font-size: 13px; }
.bar-row:last-child { margin-bottom: 0; }
.bar-label { width: 180px; color: var(--text-2); flex-shrink: 0; font-size: 13px; }
.bar-track { flex: 1; height: 9px; background: var(--surface-alt); border-radius: 5px; overflow: hidden; }
.bar-fill { height: 100%; border-radius: 5px; }
.fill-blue   { background: #1a6fc4; }
.fill-teal   { background: #0d8a6a; }
.fill-indigo { background: #5b54c7; }
.fill-amber  { background: #e6a817; }
.fill-slate  { background: #64748b; }
.bar-count { min-width: 28px; text-align: right; color: var(--text-3); font-size: 12px; font-weight: 600; }

.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 24px; }

.session-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.session-table th {
  padding: 10px 16px;
  text-align: left;
  font-size: 10px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: .5px;
  color: var(--text-3);
  border-bottom: 1px solid var(--border);
  background: var(--surface-alt);
}
.session-table td {
  padding: 12px 16px;
  border-bottom: 1px solid var(--border);
  color: var(--text-2);
  vertical-align: middle;
}
.session-table tr:last-child td { border-bottom: none; }
.session-table tr:hover td { background: #f5f7fb; cursor: pointer; }
.session-table td.id-cell { font-family: 'SF Mono', Consolas, monospace; font-size: 11px; color: var(--text-3); }
.session-table td.num-cell { font-weight: 600; color: var(--text); text-align: right; }
.mono { font-family: 'SF Mono', Consolas, 'Courier New', monospace; font-size: 12px; color: var(--text-3); }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    data_path = Path(__file__).parent / "data" / "metrics_ai.json"
    with open(data_path, encoding="utf-8") as f:
        return json.load(f)


data = load_data()
sessions = data["sessions"]
global_data = data["global"]

# --- Compute KPIs ---
total_sessions = len(sessions)
total_lookups  = sum(s["total_calls"] for s in sessions)
total_failed   = sum(s["failed_calls"] for s in sessions)
failure_rate   = (total_failed / total_lookups * 100) if total_lookups > 0 else 0
avg_lookups    = total_lookups / total_sessions if total_sessions else 0

avg_dur = 0.0
for s in sessions:
    avg_dur += (pd.Timestamp(s["session_end"]) - pd.Timestamp(s["session_start"])).total_seconds() / 60
avg_dur /= total_sessions if total_sessions else 1

avg_endpoint = sum(s["endpoint_lookups"] for s in sessions) / total_sessions if total_sessions else 0
avg_schema   = sum(s["schema_lookups"]   for s in sessions) / total_sessions if total_sessions else 0
avg_ask      = sum(s["ask_calls"]        for s in sessions) / total_sessions if total_sessions else 0

# --- Header ---
st.markdown(f"""
<div class="page-header">
  <div class="header-brand">APIMatic · Context Plugins</div>
  <div class="header-title">Developer Intelligence Dashboard</div>
  <div class="header-sub">PayPal Server SDK · {total_sessions} sessions analysed</div>
</div>
""", unsafe_allow_html=True)

# --- KPI tiles ---
st.markdown(f"""
<div class="metrics-grid cols-8">
  <div class="metric-card"><div class="metric-val">{total_sessions}</div><div class="metric-label">Total Sessions</div></div>
  <div class="metric-card"><div class="metric-val">{total_lookups}</div><div class="metric-label">Total Lookups</div></div>
  <div class="metric-card"><div class="metric-val">{failure_rate:.1f}<span style="font-size:14px;font-weight:500">%</span></div><div class="metric-label">Failure Rate</div></div>
  <div class="metric-card"><div class="metric-val">{avg_dur:.1f}<span style="font-size:14px;font-weight:500"> min</span></div><div class="metric-label">Avg Session Duration</div></div>
  <div class="metric-card"><div class="metric-val">{avg_lookups:.1f}</div><div class="metric-label">Avg Lookups / Session</div></div>
  <div class="metric-card"><div class="metric-val">{avg_endpoint:.1f}</div><div class="metric-label">Avg Endpoint / Session</div></div>
  <div class="metric-card"><div class="metric-val">{avg_schema:.1f}</div><div class="metric-label">Avg Schema / Session</div></div>
  <div class="metric-card"><div class="metric-val">{avg_ask:.1f}</div><div class="metric-label">Avg Ask / Session</div></div>
</div>
""", unsafe_allow_html=True)

# --- Top endpoints & schemas side by side ---
def bar_rows_html(items: list[tuple], colors: list[str]) -> str:
    if not items:
        return '<p style="color:var(--text-3);padding:18px 20px;font-size:13px">No data</p>'
    max_val = max(v for _, v in items) or 1
    html = '<div class="bar-wrap">'
    for i, (label, count) in enumerate(items):
        pct = round(count / max_val * 100)
        color = colors[i % len(colors)]
        html += f'''
        <div class="bar-row">
          <span class="bar-label" title="{label}">{label[:22] + ("…" if len(label) > 22 else "")}</span>
          <div class="bar-track"><div class="bar-fill {color}" style="width:{pct}%"></div></div>
          <span class="bar-count">{count}</span>
        </div>'''
    html += '</div>'
    return html

top_ep  = sorted(global_data["top_endpoints"].items(), key=lambda x: x[1], reverse=True)[:10]
top_sch = sorted(global_data["top_schemas"].items(),   key=lambda x: x[1], reverse=True)[:10]

st.markdown('<div class="section-head">Top queried endpoints &amp; schemas</div>', unsafe_allow_html=True)
st.markdown(f"""
<div class="two-col">
  <div class="card">{bar_rows_html(top_ep,  ["fill-blue","fill-blue","fill-blue","fill-blue","fill-blue","fill-blue","fill-blue","fill-blue","fill-blue","fill-blue"])}</div>
  <div class="card">{bar_rows_html(top_sch, ["fill-teal","fill-teal","fill-teal","fill-teal","fill-teal","fill-teal","fill-teal","fill-teal","fill-teal","fill-teal"])}</div>
</div>
""", unsafe_allow_html=True)

# --- Milestones ---
milestones = sorted(global_data.get("milestones", {}).items(), key=lambda x: x[1], reverse=True)
milestone_colors = ["fill-indigo", "fill-blue", "fill-teal", "fill-amber", "fill-slate"]

st.markdown('<div class="section-head">Milestones achieved</div>', unsafe_allow_html=True)
st.markdown(f'<div class="card">{bar_rows_html(milestones, milestone_colors)}</div>', unsafe_allow_html=True)

# --- Sessions table ---
st.markdown('<div class="section-head">Sessions — select a row then click View Detail</div>', unsafe_allow_html=True)

table_data = []
for s in sessions:
    start = pd.Timestamp(s["session_start"])
    end   = pd.Timestamp(s["session_end"])
    tags  = ", ".join(s.get("ai_metrics", {}).get("tags", []))
    table_data.append({
        "Session ID":     s["session_id"],
        "Start Time":     start.strftime("%Y-%m-%d %H:%M UTC"),
        "Duration (min)": round((end - start).total_seconds() / 60, 1),
        "Total Lookups":  s["total_calls"],
        "Failed Calls":   s["failed_calls"],
        "Tags":           tags,
    })

table_df = pd.DataFrame(table_data)

event = st.dataframe(
    table_df,
    use_container_width=True,
    on_select="rerun",
    selection_mode="single-row",
    hide_index=True,
    key="session_selector",
)

selected_idx = None
if event and event.selection and event.selection.rows:
    selected_idx = event.selection.rows[0]
    selected_sid = sessions[selected_idx]["session_id"]
    col_btn, col_info = st.columns([1, 4])
    if col_btn.button("View Detail →", type="primary"):
        st.session_state["selected_session_id"] = selected_sid
        st.switch_page("pages/session_detail.py")
    col_info.markdown(
        f'<span style="font-size:12px;color:#8890a4;line-height:2.2">Selected: '
        f'<span style="font-family:\'SF Mono\',Consolas,monospace">{selected_sid}</span></span>',
        unsafe_allow_html=True,
    )
