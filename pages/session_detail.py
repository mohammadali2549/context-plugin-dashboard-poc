import streamlit as st
import pandas as pd
import json
from pathlib import Path

st.set_page_config(page_title="Session Detail", layout="centered")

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
  --green-border: rgba(13,138,106,.2);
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

/* hide default streamlit chrome */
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
.header-sub { font-size: 12px; opacity: .6; font-family: 'SF Mono', Consolas, monospace; }

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 12px;
  margin-bottom: 28px;
}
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
.metric-val.green { color: var(--green); }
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
.bar-label { width: 140px; color: var(--text-2); flex-shrink: 0; font-size: 13px; }
.bar-track { flex: 1; height: 9px; background: var(--surface-alt); border-radius: 5px; overflow: hidden; }
.bar-fill { height: 100%; border-radius: 5px; }
.fill-blue   { background: #1a6fc4; }
.fill-teal   { background: #0d8a6a; }
.fill-indigo { background: #5b54c7; }
.bar-count { width: 24px; text-align: right; color: var(--text-3); font-size: 12px; font-weight: 600; }
.bar-divider { border: none; border-top: 1px solid var(--border); margin: 0; }

.detail-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.detail-table td { padding: 12px 18px; border-bottom: 1px solid var(--border); color: var(--text-2); vertical-align: top; }
.detail-table tr:last-child td { border-bottom: none; }
.detail-table td:first-child { font-weight: 600; color: var(--text); width: 200px; white-space: nowrap; }
.mono { font-family: 'SF Mono', Consolas, 'Courier New', monospace; font-size: 12px; color: var(--text-3); }

/* ── Timeline table ── */
.tl-table { width: 100%; border-collapse: collapse; font-size: 12.5px; table-layout: fixed; }
.tl-table col.c-time { width: 90px; }
.tl-table col.c-tool { width: 150px; }
.tl-table col.c-text { width: calc((100% - 240px) / 2); }
.tl-table th {
  padding: 9px 14px;
  text-align: left;
  font-size: 10px; font-weight: 700; text-transform: uppercase;
  letter-spacing: .5px; color: var(--text-3);
  background: var(--surface-alt);
  border-bottom: 1px solid var(--border);
}
.tl-table td {
  padding: 0;
  border-bottom: 1px solid var(--border);
  vertical-align: top;
}
.tl-table tr:last-child td { border-bottom: none; }
.cell-inner {
  height: 30px; line-height: 30px;
  padding: 0 14px;
  overflow: hidden; white-space: nowrap; text-overflow: ellipsis;
  color: var(--text-2);
}
.tl-table td.c-time .cell-inner { font-family: 'SF Mono', Consolas, monospace; font-size: 11px; color: var(--text-3); }
.tl-table td.c-tool .cell-inner { font-weight: 600; color: var(--text); }
.tl-clickable { cursor: pointer; color: var(--accent); }
.tl-clickable:hover { text-decoration: underline; }

/* modal */
dialog:not([open]) { display: none !important; }
#tl-modal {
  border: none;
  border-radius: var(--radius);
  box-shadow: 0 8px 32px rgba(0,0,0,.2);
  padding: 0;
  max-width: 660px; width: 90vw; max-height: 78vh;
  overflow: hidden;
  display: flex; flex-direction: column;
}
#tl-modal::backdrop { background: rgba(0,0,0,.45); }
.tl-modal-head {
  display: flex; align-items: center; justify-content: space-between;
  padding: 14px 20px;
  border-bottom: 1px solid var(--border);
  background: var(--surface-alt); flex-shrink: 0;
}
.tl-modal-title { font-size: 13px; font-weight: 700; color: var(--text); }
.tl-modal-close {
  background: none; border: none; font-size: 17px;
  cursor: pointer; color: var(--text-3); padding: 0 4px; line-height: 1;
}
.tl-modal-close:hover { color: var(--text); }
.tl-modal-body {
  padding: 20px; overflow-y: auto;
  font-size: 12.5px; line-height: 1.75;
  color: var(--text-2); white-space: pre-wrap; word-break: break-word;
  font-family: 'SF Mono', Consolas, 'Courier New', monospace;
}
.badge-success { display:inline-block; padding:2px 7px; border-radius:20px; font-size:10px; font-weight:600; background:var(--green-bg); color:var(--green); }
.badge-fail    { display:inline-block; padding:2px 7px; border-radius:20px; font-size:10px; font-weight:600; background:var(--amber-bg); color:var(--amber); }

.milestone-pill {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 600;
  background: #e8edf6;
  color: var(--primary);
  margin: 3px 4px 3px 0;
}
.back-btn-wrap { margin-bottom: 20px; }

.goal-card {
  background: var(--green-bg);
  border: 1px solid var(--green-border);
  border-radius: var(--radius);
  padding: 20px 24px;
  margin-bottom: 24px;
  display: flex;
  gap: 16px;
  align-items: flex-start;
}
.goal-icon {
  width: 36px; height: 36px; flex-shrink: 0;
  border-radius: 50%;
  background: var(--green);
  color: #fff;
  display: flex; align-items: center; justify-content: center;
  font-size: 17px;
}
.goal-body {}
.goal-title { font-size: 14px; font-weight: 700; color: #065f46; margin-bottom: 6px; }
.goal-detail { font-size: 12.5px; color: #047857; line-height: 1.65; }
.tag-pill {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 20px;
  font-size: 11px; font-weight: 600;
  background: #d1fae5; color: #065f46;
  margin: 8px 4px 0 0;
}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    data_path = Path(__file__).parent.parent / "data" / "metrics_ai.json"
    with open(data_path, encoding="utf-8") as f:
        return json.load(f)


data = load_data()

session_id = st.session_state.get("selected_session_id") or st.query_params.get("session_id")

if not session_id:
    st.error("No session_id provided. Please select a session from the overview.")
    st.stop()

session = next((s for s in data["sessions"] if s["session_id"] == session_id), None)

if session is None:
    st.error(f"Session '{session_id}' not found.")
    st.stop()

start = pd.Timestamp(session["session_start"])
end   = pd.Timestamp(session["session_end"])
duration_min = (end - start).total_seconds() / 60

# --- Back button ---
st.markdown('<div class="back-btn-wrap">', unsafe_allow_html=True)
if st.button("← Back to Overview"):
    st.switch_page("app.py")
st.markdown('</div>', unsafe_allow_html=True)

# --- Header ---
lang = session.get("language", "")
mcp_client = session.get("mcp_client", "")
sub_parts = [start.strftime("%B %Y"), f"Session ID: {session['session_id'][:8]}…"]
st.markdown(f"""
<div class="page-header">
  <div class="header-brand">APIMatic · Context Plugins</div>
  <div class="header-title">Developer Integration Intelligence</div>
  <div class="header-sub">{" · ".join(sub_parts)}</div>
</div>
""", unsafe_allow_html=True)

# --- Metrics ---
total   = session["total_calls"]
ep      = session["endpoint_lookups"]
schema  = session["schema_lookups"]
ask     = session["ask_calls"]
failed  = session["failed_calls"]

st.markdown(f"""
<div class="metrics-grid">
  <div class="metric-card"><div class="metric-val">{total}</div><div class="metric-label">Context Lookups</div></div>
  <div class="metric-card"><div class="metric-val {'green' if failed == 0 else ''}">{failed}</div><div class="metric-label">Failed Calls</div></div>
  <div class="metric-card"><div class="metric-val">{duration_min:.1f}<span style="font-size:14px;font-weight:500"> min</span></div><div class="metric-label">Duration</div></div>
</div>
""", unsafe_allow_html=True)

# --- How API was accessed ---
max_count = max(ep, schema, ask, 1)
ep_pct     = round(ep     / max_count * 100)
schema_pct = round(schema / max_count * 100)
ask_pct    = round(ask    / max_count * 100)

top_ep  = ", ".join(f'<span class="mono">{e}</span>' for e in session["top_endpoints"]) or "—"
top_sch = ", ".join(f'<span class="mono">{s}</span>' for s in session["top_schemas"])   or "—"

st.markdown('<div class="section-head">How your API was accessed</div>', unsafe_allow_html=True)
st.markdown(f"""
<div class="card">
  <div class="bar-wrap">
    <div class="bar-row">
      <span class="bar-label">Endpoint lookups</span>
      <div class="bar-track"><div class="bar-fill fill-blue" style="width:{ep_pct}%"></div></div>
      <span class="bar-count">{ep}</span>
    </div>
    <div class="bar-row">
      <span class="bar-label">Schema lookups</span>
      <div class="bar-track"><div class="bar-fill fill-teal" style="width:{schema_pct}%"></div></div>
      <span class="bar-count">{schema}</span>
    </div>
    <div class="bar-row">
      <span class="bar-label">Flow guidance</span>
      <div class="bar-track"><div class="bar-fill fill-indigo" style="width:{ask_pct}%"></div></div>
      <span class="bar-count">{ask}</span>
    </div>
  </div>
  <table class="detail-table">
    <tr><td>Most queried endpoints</td><td>{top_ep}</td></tr>
    <tr><td>Most queried schemas</td><td>{top_sch}</td></tr>
  </table>
</div>
""", unsafe_allow_html=True)

# --- Session details ---
st.markdown('<div class="section-head">Session details</div>', unsafe_allow_html=True)
st.markdown(f"""
<div class="card">
  <table class="detail-table">
    <tr><td>Session ID</td><td class="mono">{session['session_id']}</td></tr>
    <tr><td>User ID</td><td class="mono">{session['user_id']}</td></tr>
    <tr><td>Start</td><td>{start.strftime('%Y-%m-%d %H:%M:%S UTC')}</td></tr>
    <tr><td>End</td><td>{end.strftime('%Y-%m-%d %H:%M:%S UTC')}</td></tr>
    <tr><td>Duration</td><td>{duration_min:.1f} min</td></tr>
  </table>
</div>
""", unsafe_allow_html=True)

# --- Milestones ---
milestones = session.get("milestones", [])
if milestones:
    pills = "".join(f'<span class="milestone-pill">{m.replace("_", " ").title()}</span>' for m in milestones)
    st.markdown('<div class="section-head">Milestones achieved</div>', unsafe_allow_html=True)
    st.markdown(f'<div style="margin-bottom:24px">{pills}</div>', unsafe_allow_html=True)

# --- Tool Call Timeline ---
TIMELINE_TOOLS = {"ask", "endpoint_search", "model_search"}

def _parse_argument(raw: str) -> str:
    if not raw:
        return ""
    try:
        obj = json.loads(raw)
        if isinstance(obj, dict):
            return str(obj.get("query", obj.get("prompt", obj.get("milestone", obj.get("name", raw)))))
    except Exception:
        pass
    return raw

def _tool_label(tool: str) -> str:
    return {"endpoint_search": "Endpoint Search", "model_search": "Schema Search", "ask": "Flow Guidance"}.get(tool, tool)

def _esc(text: str) -> str:
    return (text.replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace('"', "&quot;"))


tl_entries = []  # [{title, content}] — referenced by index from JS
rows_html = ""

def _cell(content_html: str) -> str:
    return f"<div class='cell-inner'>{content_html}</div>"

def _clickable(text: str, title: str) -> str:
    if not text:
        return _cell("<span style='color:var(--text-3)'>—</span>")
    idx = len(tl_entries)
    tl_entries.append({"title": title, "content": text})
    preview = _esc(text.replace("\n", " ").replace("\r", ""))
    return _cell(f'<span class="tl-clickable" ondblclick="tlOpen({idx})">{preview}</span>')

for tc in session["tool_calls"]:
    if tc["tool"] not in TIMELINE_TOOLS:
        continue
    ts = tc.get("timestamp")
    try:
        time_str = pd.Timestamp(ts).strftime("%H:%M:%S") if ts else "—"
    except Exception:
        time_str = "—"

    arg      = _parse_argument(tc.get("argument", ""))
    response = tc.get("response") or ""
    tool_lbl = _tool_label(tc["tool"])

    rows_html += (
        f"<tr>"
        f"<td class='c-time'>{_cell(time_str)}</td>"
        f"<td class='c-tool'>{_cell(tool_lbl)}</td>"
        f"<td class='c-text'>{_clickable(arg, f'Argument — {tool_lbl}')}</td>"
        f"<td class='c-text'>{_clickable(response, f'Response — {tool_lbl}')}</td>"
        f"</tr>"
    )

tl_json = json.dumps(tl_entries)
n_rows  = rows_html.count("<tr>")
iframe_height = 42 + n_rows * 31 + 20  # header + rows + padding

import streamlit.components.v1 as components
st.markdown('<div class="section-head">Tool call timeline</div>', unsafe_allow_html=True)
components.html(f"""
<!DOCTYPE html>
<html>
<head>
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font-family: Inter, -apple-system, sans-serif; background: #fff; }}

.tl-table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; table-layout: fixed; border: 1px solid #e3e6ec; border-radius: 10px; overflow: hidden; }}
.tl-table col.c-time {{ width: 90px; }}
.tl-table col.c-tool {{ width: 150px; }}
.tl-table col.c-text {{ width: calc((100% - 240px) / 2); }}
.tl-table th {{
  padding: 9px 14px; text-align: left;
  font-size: 10px; font-weight: 700; text-transform: uppercase;
  letter-spacing: .5px; color: #8890a4;
  background: #f1f3f7; border-bottom: 1px solid #e3e6ec;
}}
.tl-table td {{ padding: 0; border-bottom: 1px solid #e3e6ec; vertical-align: top; }}
.tl-table tr:last-child td {{ border-bottom: none; }}
.cell-inner {{
  height: 30px; line-height: 30px; padding: 0 14px;
  overflow: hidden; white-space: nowrap; text-overflow: ellipsis;
  color: #4b5068;
}}
.tl-table td.c-time .cell-inner {{ font-family: 'SF Mono', Consolas, monospace; font-size: 11px; color: #8890a4; }}
.tl-table td.c-tool .cell-inner {{ font-weight: 600; color: #1c1e27; }}
.tl-clickable {{ cursor: pointer; color: #0070ba; }}
.tl-clickable:hover {{ text-decoration: underline; }}

dialog {{ position: fixed; top: 50%; left: 50%; transform: translate(-50%, -50%); border: none; border-radius: 10px; box-shadow: 0 8px 32px rgba(0,0,0,.25); padding: 0; width: 90vw; max-width: 660px; max-height: 78vh; overflow: hidden; display: flex; flex-direction: column; }}
dialog:not([open]) {{ display: none; }}
dialog::backdrop {{ background: rgba(0,0,0,.45); }}
.modal-head {{ display: flex; align-items: center; justify-content: space-between; padding: 14px 20px; border-bottom: 1px solid #e3e6ec; background: #f1f3f7; flex-shrink: 0; }}
.modal-title {{ font-size: 13px; font-weight: 700; color: #1c1e27; }}
.modal-close {{ background: none; border: none; font-size: 17px; cursor: pointer; color: #8890a4; padding: 0 4px; }}
.modal-close:hover {{ color: #1c1e27; }}
.modal-body {{ padding: 20px; overflow-y: auto; font-size: 12.5px; line-height: 1.75; color: #4b5068; white-space: pre-wrap; word-break: break-word; font-family: 'SF Mono', Consolas, monospace; }}
</style>
</head>
<body>

<dialog id="tl-modal">
  <div class="modal-head">
    <span class="modal-title" id="tl-modal-title"></span>
    <button class="modal-close" onclick="document.getElementById('tl-modal').close()">&#x2715;</button>
  </div>
  <div class="modal-body" id="tl-modal-body"></div>
</dialog>

<table class="tl-table">
  <colgroup>
    <col class="c-time"><col class="c-tool"><col class="c-text"><col class="c-text">
  </colgroup>
  <thead>
    <tr><th>Time (UTC)</th><th>Tool</th><th>Argument</th><th>Response</th></tr>
  </thead>
  <tbody>{rows_html}</tbody>
</table>

<script>
var TL_DATA = {tl_json};
function tlOpen(idx) {{
  var entry = TL_DATA[idx];
  if (!entry) return;
  document.getElementById('tl-modal-title').textContent = entry.title;
  document.getElementById('tl-modal-body').textContent = entry.content;
  document.getElementById('tl-modal').showModal();
}}
</script>
</body>
</html>
""", height=iframe_height, scrolling=False)

# --- Session Goal (AI Metrics) ---
ai = session.get("ai_metrics", {})
goal       = ai.get("session_goal", "")
goal_detail = ai.get("goal_details", "")
tags       = ai.get("tags", [])

if goal or goal_detail:
    tags_html = "".join(f'<span class="tag-pill">{t}</span>' for t in tags)
    st.markdown('<div class="section-head">Session goal</div>', unsafe_allow_html=True)
    st.markdown(f"""
<div class="goal-card">
  <div class="goal-icon">&#x1F3AF;</div>
  <div class="goal-body">
    <div class="goal-title">{_esc(goal)}</div>
    <div class="goal-detail">{_esc(goal_detail)}</div>
    {tags_html}
  </div>
</div>
""", unsafe_allow_html=True)
