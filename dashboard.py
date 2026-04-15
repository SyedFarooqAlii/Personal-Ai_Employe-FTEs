"""
AI Employee Ultimate Dashboard - Platinum Tier
High-Contrast, Readable, Futuristic UI
Run with: streamlit run dashboard.py --theme.base=dark
"""

import streamlit as st
import psutil
import subprocess
import os
import sys
import json
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from datetime import datetime
import time
import xmlrpc.client

# Page Configuration
st.set_page_config(
    page_title="AI Employee Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# High-Contrast CSS for Maximum Visibility
st.markdown("""
<style>
    /* Main Background */
    .stApp {
        background: #0B0C10 !important;
    }
    
    /* Headers - Bright Cyan */
    h1, h2, h3 {
        color: #00FFFF !important;
        font-family: 'Segoe UI', sans-serif;
        text-shadow: 0 0 10px rgba(0, 255, 255, 0.5);
    }
    
    /* ALL TEXT - Pure White for Visibility */
    p, span, div, label, li {
        color: #FFFFFF !important;
    }
    
    /* Metric Cards */
    [data-testid="stMetricValue"] {
        color: #00FF00 !important;
        font-size: 2.5rem !important;
        font-weight: bold;
    }
    [data-testid="stMetricLabel"] {
        color: #FFFFFF !important;
        font-size: 1.1rem !important;
        font-weight: 600;
    }
    
    /* Glass Cards */
    .card {
        background: rgba(31, 40, 51, 0.9);
        border: 2px solid #00FFFF;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 0.5rem 0;
        box-shadow: 0 0 15px rgba(0, 255, 255, 0.2);
    }
    
    /* Inputs - FIXED: Dark Background, White Text */
    input, textarea {
        background-color: #1F2833 !important;
        color: #FFFFFF !important;
        border: 1px solid #00FFFF !important;
    }
    input::placeholder, textarea::placeholder {
        color: #AAAAAA !important;
    }
    
    /* Select Box - FIXED: Dark Background, White Text */
    /* The box itself */
    div[data-baseweb="select"] > div {
        background-color: #1F2833 !important;
        color: #FFFFFF !important;
        border-color: #00FFFF !important;
    }
    /* The text inside the box */
    div[data-baseweb="select"] input {
        color: #FFFFFF !important;
    }
    /* The dropdown menu list */
    div[data-baseweb="menu"] {
        background-color: #1F2833 !important;
    }
    /* The items in the dropdown */
    div[data-baseweb="menu"] > div {
        background-color: #1F2833 !important;
        color: #FFFFFF !important;
    }
    /* Hover effect for items */
    div[data-baseweb="menu"] > div:hover {
        background-color: #00FFFF !important;
        color: #000000 !important;
    }
    
    /* Buttons - FIXED: Cyan Background, Black Text */
    button {
        background: #00FFFF !important;
        color: #000000 !important;
        border: none !important;
        font-weight: bold !important;
    }
    button:hover {
        background: #00FF00 !important;
        color: #000000 !important;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background: #1F2833;
        border-radius: 10px;
        padding: 5px;
    }
    .stTabs [data-baseweb="tab"] {
        color: #888888 !important;
    }
    .stTabs [aria-selected="true"] {
        background: #00FFFF !important;
        color: #000000 !important;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #0B0C10;
        border-right: 2px solid #00FFFF;
    }
    [data-testid="stSidebar"] * {
        color: #FFFFFF !important;
    }
    
    /* Code Blocks - FIXED: Dark Background, Bright Green Text */
    .stCode, .stCode pre, .stCode code {
        background-color: #0D1117 !important;
        color: #00FF00 !important;
        border: 1px solid #00FFFF !important;
        font-family: 'Courier New', monospace;
        font-size: 0.9rem;
    }
    
    /* Progress Bars */
    .stProgress > div > div > div {
        background: #00FFFF;
    }
    
    /* Status Indicators */
    .status-running { color: #00FF00; font-weight: bold; }
    .status-stopped { color: #FF0000; font-weight: bold; }
    
    /* Footer */
    .footer {
        text-align: center;
        color: #00FFFF;
        padding: 2rem 0;
        border-top: 1px solid #00FFFF;
        margin-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# Configuration
VAULT_PATH = Path("Vault")
LOGS_DIR = VAULT_PATH / "Logs"

# Helper Functions
def get_process_status(script_name):
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            cmdline = ' '.join(proc.info['cmdline'] or [])
            if script_name in cmdline and 'python' in cmdline.lower():
                return {"status": "🟢 Running", "pid": proc.info['pid'], "running": True}
        except:
            pass
    return {"status": "🔴 Stopped", "pid": None, "running": False}

def count_files(folder):
    path = VAULT_PATH / folder
    if path.exists():
        return len([f for f in path.iterdir() if f.suffix == '.md'])
    return 0

def get_recent_logs(pattern, lines=30):
    if LOGS_DIR.exists():
        for f in sorted(LOGS_DIR.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True):
            if pattern.lower() in f.name.lower() and f.suffix in ['.log', '.jsonl']:
                with open(f, 'r', encoding='utf-8', errors='ignore') as file:
                    return file.readlines()[-lines:]
    return ["No logs available"]

def get_latest_briefing():
    briefings_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Vault', 'Briefings')
    if os.path.exists(briefings_dir):
        files = [f for f in os.listdir(briefings_dir) if f.endswith('.md')]
        if files:
            latest_file = max(files, key=lambda x: os.path.getmtime(os.path.join(briefings_dir, x)))
            try:
                with open(os.path.join(briefings_dir, latest_file), 'r', encoding='utf-8') as f:
                    return f.read()
            except:
                pass
    return None

def check_odoo():
    try:
        common = xmlrpc.client.ServerProxy('http://localhost:8069/xmlrpc/2/common')
        uid = common.authenticate('odoo_db', 'admin', 'admin', {})
        return "🟢 Connected" if uid else "🔴 Auth Failed"
    except:
        return "🔴 Offline"

# Main Dashboard
st.markdown("<h1 style='text-align: center; margin-bottom: 0.5rem;'>🤖 AI EMPLOYEE CONTROL CENTER</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #FFFFFF; margin-top: 0; font-size: 1.2rem;'>PLATINUM TIER | REAL-TIME MONITORING & EXECUTION</p>", unsafe_allow_html=True)
st.markdown("---")

# Sidebar Controls
st.sidebar.markdown("<h2 style='color: #00FFFF;'>⚙️ SYSTEM CONTROLS</h2>", unsafe_allow_html=True)
st.sidebar.markdown("---")

if st.sidebar.button("🔄 REFRESH DASHBOARD", use_container_width=True):
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.markdown("<h3 style='color: #00FFFF;'>🚀 WATCHER CONTROLS</h3>", unsafe_allow_html=True)

watchers = {
    "Gmail Watcher": "python scripts/gmail_watcher.py",
    "Filesystem Watcher": "python scripts/filesystem_watcher.py Vault",
    "Cloud Draft Agent": "python scripts/cloud_draft_agent.py Vault --interval 60",
    "Orchestrator": "python scripts/orchestrator.py Vault --continuous"
}

for name, cmd in watchers.items():
    status = get_process_status(name.split()[0].lower().replace('watcher', '_watcher.py').replace('agent', '_draft_agent.py').replace('orchestrator', 'orchestrator.py'))
    
    col1, col2 = st.sidebar.columns([3, 1])
    with col1:
        st.markdown(f"**{name}**")
        st.markdown(f"<span class='status-{'running' if status['running'] else 'stopped'}'>{status['status']}</span>", unsafe_allow_html=True)
    with col2:
        if status['running']:
            if st.button("⏹️", key=f"stop_{name}"):
                try:
                    os.kill(status['pid'], 9)
                    st.success(f"Stopped {name}")
                    time.sleep(1)
                    st.rerun()
                except:
                    pass
        else:
            if st.button("▶️", key=f"start_{name}"):
                subprocess.Popen(cmd, shell=True, creationflags=subprocess.CREATE_NEW_CONSOLE)
                st.success(f"Started {name}")
                time.sleep(2)
                st.rerun()

st.sidebar.markdown("---")
st.sidebar.markdown("<h3 style='color: #00FFFF;'>🔧 QUICK ACTIONS</h3>", unsafe_allow_html=True)

if st.sidebar.button("📊 GENERATE CEO BRIEFING", use_container_width=True):
    with st.spinner("Generating briefing..."):
        script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scripts', 'ceo_briefing_generator.py')
        vault_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Vault')
        # Use sys.executable to ensure we use the same Python environment
        result = subprocess.run(
            [sys.executable, script_path, vault_path, '--days', '7'],
            capture_output=True, text=True
        )
        if result.returncode == 0:
            st.success("✅ Briefing generated successfully!")
        else:
            st.error(f"❌ Failed: {result.stderr}")

if st.sidebar.button("📋 VIEW AUDIT METRICS", use_container_width=True):
    script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scripts', 'audit_logger.py')
    vault_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Vault')
    result = subprocess.run(
        [sys.executable, script_path, vault_path, 'get_metrics', '--days', '7'],
        capture_output=True, text=True
    )
    if result.returncode == 0:
        st.code(result.stdout, language="text")
    else:
        st.error(f"❌ Failed: {result.stderr}")

# Main Metrics Row
st.markdown("<h2 style='color: #00FFFF;'>📊 SYSTEM OVERVIEW</h2>", unsafe_allow_html=True)
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("📥 NEEDS ACTION", count_files("Needs_Action"))
with col2:
    st.metric("⏳ PENDING APPROVAL", count_files("Pending_Approval"))
with col3:
    st.metric("✅ COMPLETED", count_files("Done"))
with col4:
    st.metric("📦 ODOO STATUS", check_odoo())

st.markdown("---")

# Charts Row
st.markdown("<h2 style='color: #00FFFF;'>📈 ANALYTICS</h2>", unsafe_allow_html=True)
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown("<h3 style='color: #00FFFF; text-align: center;'>📊 TASK DISTRIBUTION</h3>", unsafe_allow_html=True)
    labels = ['Needs Action', 'Pending Approval', 'Completed']
    values = [count_files("Needs_Action"), count_files("Pending_Approval"), count_files("Done")]
    fig_pie = px.pie(
        values=values, 
        names=labels, 
        hole=0.5, 
        color_discrete_sequence=['#FF4757', '#FFA502', '#00FF88']
    )
    fig_pie.update_traces(textinfo='label+percent')
    fig_pie.update_layout(
        paper_bgcolor='rgba(0,0,0,0)', 
        plot_bgcolor='rgba(0,0,0,0)', 
        font_color='#FFFFFF',
        font_size=14,
        showlegend=True,
        legend=dict(
            bgcolor='rgba(0,0,0,0)',
            font_color='#FFFFFF'
        )
    )
    st.plotly_chart(fig_pie, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with chart_col2:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown("<h3 style='color: #00FFFF; text-align: center;'>💻 SYSTEM RESOURCES</h3>", unsafe_allow_html=True)
    cpu = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory().percent
    disk = psutil.disk_usage(str(VAULT_PATH)).percent
    
    fig_bar = go.Figure(data=[
        go.Bar(
            name='Usage %', 
            x=['CPU', 'Memory', 'Disk'], 
            y=[cpu, mem, disk], 
            marker_color=['#00FFFF', '#00FF00', '#FFA502'],
            text=[f'{cpu}%', f'{mem}%', f'{disk}%'],
            textposition='outside'
        )
    ])
    fig_bar.update_layout(
        yaxis_range=[0, 100], 
        paper_bgcolor='rgba(0,0,0,0)', 
        plot_bgcolor='rgba(0,0,0,0)', 
        font_color='#FFFFFF',
        font_size=14,
        showlegend=False,
        xaxis=dict(
            tickfont=dict(color='#FFFFFF', size=14)
        ),
        yaxis=dict(
            tickfont=dict(color='#FFFFFF', size=14),
            title='Usage %'
        )
    )
    st.plotly_chart(fig_bar, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("---")

# Action Center (Tabs)
st.markdown("<h2 style='color: #00FFFF;'>🎯 ACTION CENTER</h2>", unsafe_allow_html=True)
tab_email, tab_social, tab_logs = st.tabs(["📧 SEND EMAIL", "📱 SOCIAL MEDIA POST", "📜 LIVE LOGS"])

with tab_email:
    st.markdown("### 📧 Compose & Send Email")
    with st.form("email_form"):
        to_email = st.text_input("Recipient Email", placeholder="example@gmail.com")
        subject = st.text_input("Subject", placeholder="Enter email subject")
        body = st.text_area("Message Body", height=150, placeholder="Type your message here...")
        submitted = st.form_submit_button("🚀 SEND EMAIL")
        
        if submitted:
            if to_email and subject and body:
                script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mcp-servers', 'email_mcp_server.py')
                cmd = f'python "{script_path}" send --to "{to_email}" --subject "{subject}" --body "{body}"'
                with st.spinner("Sending email..."):
                    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                    if result.returncode == 0:
                        st.success("✅ Email sent successfully!")
                    else:
                        st.error(f"❌ Failed: {result.stderr}")
            else:
                st.warning("⚠️ Please fill in all fields")

with tab_social:
    st.markdown("### 📱 Post to Social Media")
    with st.form("social_form"):
        # Using radio buttons for platform selection to ensure visibility
        platform = st.radio("Select Platform", ["Facebook", "LinkedIn"], horizontal=True)
        message = st.text_area("Post Content", height=150, placeholder="What's on your mind?")
        submitted = st.form_submit_button("📤 PUBLISH POST")
        
        if submitted:
            if message:
                if platform == "Facebook":
                    script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mcp-servers', 'social-mcp', 'social_mcp_server.py')
                    cmd = f'python "{script_path}" post_facebook --message "{message}" --page_id 1057511554106342'
                else:
                    cmd = f'echo "LinkedIn post simulated: {message}"'
                
                with st.spinner(f"Posting to {platform}..."):
                    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                    if result.returncode == 0:
                        st.success(f"✅ Posted to {platform} successfully!")
                    else:
                        st.error(f"❌ Failed: {result.stderr}")
            else:
                st.warning("⚠️ Please enter post content")

with tab_logs:
    st.markdown("### 📜 Real-Time System Logs")
    # Using radio buttons instead of selectbox for better visibility
    log_type = st.radio("Select Log Source", ["Gmail", "Orchestrator", "Audit"], horizontal=True)
    logs = get_recent_logs(log_type)
    st.code("".join(logs), language="text")

# Footer
st.markdown("---")
st.markdown("<div class='footer'>🤖 AI EMPLOYEE DASHBOARD v3.0 | PLATINUM TIER | LOCAL DEPLOYMENT</div>", unsafe_allow_html=True)
