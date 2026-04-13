import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import time
from resume_analyzer import ResumeAnalyzer
from model_trainer import ModelTrainer
from text_extractor import TextExtractor
from ats_scorer import ATSScorer
import json

from user_auth import UserAuth, check_authentication, login_page, logout_user, init_session_state
from session_manager import session_manager, secure_session_manager
from admin_panel import AdminPanel, render_user_profile_management

# Add this import at the top with other imports
from startup_check import ensure_system_ready

from jd_processor import JDProcessor

# Configure Streamlit page with neon theme
st.set_page_config(
    page_title="🚀 AI Resume Screening System",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for neon theme with fixed fonts
def load_custom_css():
    st.markdown("""
    <style>
    /* Import Google Fonts with fallbacks */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');
    
    /* Main theme colors */
    :root {
        --neon-cyan: #00ffff;
        --neon-pink: #ff00ff;
        --neon-green: #00ff00;
        --neon-purple: #8a2be2;
        --neon-orange: #ff4500;
        --dark-bg: #0a0a0a;
        --darker-bg: #050505;
        --card-bg: #1a1a1a;
        --text-primary: #ffffff;
        --text-secondary: #cccccc;
    }
    
    /* Main background */
    .stApp {
        background: linear-gradient(135deg, #0a0a0a 0%, #1a0a1a 50%, #0a1a1a 100%);
        color: var(--text-primary);
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
        font-size: 14px;
        line-height: 1.6;
    }
    
    /* Fix font overflow issues */
    * {
        box-sizing: border-box;
        word-wrap: break-word;
        overflow-wrap: break-word;
    }
    
    /* Sidebar styling with proper font sizing */
    .css-1d391kg {
        background: linear-gradient(180deg, #1a1a1a 0%, #2a1a2a 100%);
        border-right: 2px solid var(--neon-cyan);
        box-shadow: 0 0 20px rgba(0, 255, 255, 0.3);
        padding: 1rem;
    }
    
    .css-1d391kg .stSelectbox label {
        font-size: 14px !important;
        font-weight: 500;
        color: var(--neon-cyan);
        margin-bottom: 0.5rem;
    }
    
    /* Headers with proper sizing and neon glow */
    h1 {
        font-family: 'Inter', sans-serif;
        font-size: clamp(1.8rem, 4vw, 2.5rem) !important;
        font-weight: 700;
        text-shadow: 0 0 10px var(--neon-cyan), 0 0 20px var(--neon-cyan);
        animation: pulse-glow 2s ease-in-out infinite alternate;
        margin-bottom: 1rem;
        text-align: center;
    }
    
    h2 {
        font-family: 'Inter', sans-serif;
        font-size: clamp(1.4rem, 3vw, 1.8rem) !important;
        font-weight: 600;
        color: var(--neon-cyan);
        margin-bottom: 0.8rem;
    }
    
    h3 {
        font-family: 'Inter', sans-serif;
        font-size: clamp(1.2rem, 2.5vw, 1.4rem) !important;
        font-weight: 600;
        color: var(--neon-pink);
        margin-bottom: 0.6rem;
    }
    
    h4 {
        font-family: 'Inter', sans-serif;
        font-size: clamp(1rem, 2vw, 1.2rem) !important;
        font-weight: 500;
        color: var(--neon-green);
        margin-bottom: 0.5rem;
    }
    
    @keyframes pulse-glow {
        from { text-shadow: 0 0 10px var(--neon-cyan), 0 0 20px var(--neon-cyan); }
        to { text-shadow: 0 0 20px var(--neon-cyan), 0 0 30px var(--neon-cyan); }
    }
    
    /* Metric cards with proper text sizing - NO TRUNCATION */
    [data-testid="metric-container"] {
        background: linear-gradient(135deg, rgba(26, 26, 26, 0.9) 0%, rgba(42, 26, 42, 0.9) 100%);
        border: 2px solid var(--neon-pink);
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 0 20px rgba(255, 0, 255, 0.3);
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
        min-height: 140px;
        overflow: visible !important;
    }
    
    [data-testid="metric-container"]:hover {
        transform: translateY(-3px);
        box-shadow: 0 5px 30px rgba(255, 0, 255, 0.5);
    }
    
    [data-testid="metric-container"] [data-testid="metric-label"] {
        font-size: 0.9rem !important;
        font-weight: 500;
        color: var(--text-secondary);
        margin-bottom: 0.5rem;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: unset !important;
        line-height: 1.3;
    }
    
    [data-testid="metric-container"] [data-testid="metric-value"] {
        font-size: 1.8rem !important;
        font-weight: 700;
        color: var(--text-primary);
        font-family: 'JetBrains Mono', monospace;
        line-height: 1.2;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: unset !important;
    }
    
    /* Custom card styling with proper text sizing - NO TRUNCATION */
    .neon-card {
        background: linear-gradient(135deg, rgba(26, 26, 26, 0.9) 0%, rgba(42, 26, 42, 0.9) 100%);
        border: 2px solid var(--neon-cyan);
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 0 25px rgba(0, 255, 255, 0.3);
        backdrop-filter: blur(15px);
        transition: all 0.3s ease;
        word-wrap: break-word;
        overflow-wrap: break-word;
        overflow: visible !important;
    }
    
    .neon-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 35px rgba(0, 255, 255, 0.4);
        border-color: var(--neon-pink);
    }
    
    .neon-card h3, .neon-card h4 {
        margin-top: 0;
        margin-bottom: 1rem;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: unset !important;
    }
    
    .neon-card p, .neon-card div {
        font-size: 0.9rem;
        line-height: 1.6;
        color: var(--text-secondary);
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: unset !important;
    }
    
    /* Buttons with proper sizing */
    .stButton > button {
        background: linear-gradient(45deg, var(--neon-cyan), var(--neon-pink));
        color: #000000;
        border: none;
        border-radius: 25px;
        padding: 0.75rem 1.5rem;
        font-family: 'Inter', sans-serif;
        font-weight: 600;
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        box-shadow: 0 0 20px rgba(0, 255, 255, 0.5);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
        min-height: 44px;
        white-space: nowrap;
    }
    
    .stButton > button:hover {
        transform: scale(1.05);
        box-shadow: 0 0 30px rgba(0, 255, 255, 0.8);
    }
    
    /* Progress bars with proper sizing */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, var(--neon-green), var(--neon-cyan));
        box-shadow: 0 0 10px rgba(0, 255, 255, 0.5);
        border-radius: 10px;
        height: 8px;
    }
    
    /* File uploader with proper text sizing */
    .stFileUploader > div {
        background: rgba(26, 26, 26, 0.8);
        border: 2px dashed var(--neon-green);
        border-radius: 15px;
        padding: 2rem;
        text-align: center;
        transition: all 0.3s ease;
    }
    
    .stFileUploader > div:hover {
        border-color: var(--neon-cyan);
        box-shadow: 0 0 20px rgba(0, 255, 255, 0.3);
    }
    
    .stFileUploader label {
        font-size: 1rem !important;
        font-weight: 500;
        color: var(--neon-green);
    }
    
    /* Tabs with proper sizing */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(26, 26, 26, 0.8);
        border-radius: 15px;
        padding: 0.5rem;
        border: 1px solid var(--neon-purple);
        gap: 0.5rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        color: var(--neon-cyan);
        border-radius: 10px;
        font-family: 'Inter', sans-serif;
        font-weight: 500;
        font-size: 0.9rem;
        padding: 0.75rem 1rem;
        transition: all 0.3s ease;
        white-space: nowrap;
        min-width: 120px;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(45deg, var(--neon-cyan), var(--neon-pink));
        color: #000000;
        box-shadow: 0 0 15px rgba(0, 255, 255, 0.5);
        font-weight: 600;
    }
    
    /* Success/Error messages */
    .stSuccess {
        background: rgba(0, 255, 0, 0.1);
        border: 1px solid var(--neon-green);
        border-radius: 10px;
        box-shadow: 0 0 15px rgba(0, 255, 0, 0.3);
        padding: 1rem;
        font-size: 0.9rem;
    }
    
    .stError {
        background: rgba(255, 0, 0, 0.1);
        border: 1px solid #ff0000;
        border-radius: 10px;
        box-shadow: 0 0 15px rgba(255, 0, 0, 0.3);
        padding: 1rem;
        font-size: 0.9rem;
    }
    
    /* Selectbox with proper sizing */
    .stSelectbox > div > div {
        background: rgba(26, 26, 26, 0.8);
        border: 2px solid var(--neon-purple);
        border-radius: 10px;
        color: var(--text-primary);
        font-size: 0.9rem;
        min-height: 44px;
    }
    
    .stSelectbox label {
        font-size: 0.9rem !important;
        font-weight: 500;
        color: var(--neon-purple);
        margin-bottom: 0.5rem;
    }
    
    /* Text area with proper sizing */
    .stTextArea > div > div > textarea {
        background: rgba(26, 26, 26, 0.8);
        border: 2px solid var(--neon-cyan);
        border-radius: 10px;
        color: var(--text-primary);
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.85rem;
        line-height: 1.5;
        padding: 1rem;
    }
    
    .stTextArea label {
        font-size: 0.9rem !important;
        font-weight: 500;
        color: var(--neon-cyan);
        margin-bottom: 0.5rem;
    }
    
    /* Dataframe with proper sizing */
    .stDataFrame {
        background: rgba(26, 26, 26, 0.8);
        border-radius: 15px;
        border: 1px solid var(--neon-cyan);
        box-shadow: 0 0 20px rgba(0, 255, 255, 0.2);
        font-size: 0.85rem;
    }
    
    .stDataFrame table {
        font-size: 0.85rem !important;
    }
    
    /* Expander with proper sizing */
    .streamlit-expanderHeader {
        background: rgba(26, 26, 26, 0.8);
        border: 1px solid var(--neon-pink);
        border-radius: 10px;
        color: var(--neon-cyan);
        font-family: 'Inter', sans-serif;
        font-size: 0.9rem;
        font-weight: 500;
        padding: 0.75rem 1rem;
    }
    
    /* Responsive design for mobile */
    @media (max-width: 768px) {
        .stApp {
            font-size: 12px;
        }
        
        h1 {
            font-size: 1.5rem !important;
        }
        
        h2 {
            font-size: 1.3rem !important;
        }
        
        h3 {
            font-size: 1.1rem !important;
        }
        
        .neon-card {
            padding: 1rem;
            margin: 0.5rem 0;
        }
        
        .stButton > button {
            padding: 0.6rem 1rem;
            font-size: 0.8rem;
        }
        
        [data-testid="metric-container"] {
            padding: 1rem;
            min-height: 120px;
        }
        
        [data-testid="metric-container"] [data-testid="metric-value"] {
            font-size: 1.5rem !important;
        }
    }
    
    /* Scrollbar styling */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: var(--darker-bg);
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(45deg, var(--neon-cyan), var(--neon-pink));
        border-radius: 4px;
        box-shadow: 0 0 10px rgba(0, 255, 255, 0.5);
    }
    
    ::-webkit-scrollbar-thumb:hover {
        box-shadow: 0 0 15px rgba(0, 255, 255, 0.8);
    }
    
    /* Loading spinner */
    .stSpinner > div {
        border-top-color: var(--neon-cyan) !important;
        animation: spin 1s linear infinite, glow 2s ease-in-out infinite alternate;
    }
    
    @keyframes glow {
        from { box-shadow: 0 0 5px var(--neon-cyan); }
        to { box-shadow: 0 0 20px var(--neon-cyan), 0 0 30px var(--neon-cyan); }
    }
    """, unsafe_allow_html=True)

# Initialize components with caching
@st.cache_resource
def load_components():
    return ResumeAnalyzer(), ModelTrainer(), TextExtractor(), ATSScorer()

def load_trained_model_artifacts(trainer: ModelTrainer):
    model, vectorizer = trainer.load_model()
    meta_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "training_metadata.json")
    meta = None
    if os.path.exists(meta_path):
        try:
            with open(meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
        except Exception:
            meta = None
    return model, vectorizer, meta

def predict_with_best_model(text: str, model, vectorizer):
    if model is None or vectorizer is None or not text:
        return None
    try:
        cleaned = text.lower()
        X = vectorizer.transform([cleaned])
        pred_label = model.predict(X)[0]
        if hasattr(model, "predict_proba"):
            probs = model.predict_proba(X)[0]
            classes = model.classes_
        else:
            classes = model.classes_
            probs = [1.0 if c == pred_label else 0.0 for c in classes]
        prob_dict = {cls: float(p) for cls, p in zip(classes, probs)}
        s = sum(prob_dict.values())
        if s > 0:
            prob_dict = {k: v / s for k, v in prob_dict.items()}
        return {"predicted_field": pred_label, "probabilities": prob_dict}
    except Exception:
        return None

def create_animated_header():
    st.markdown("""
    <div style="text-align:center; padding:2rem 0; margin-bottom:2rem;">
        <h1>🚀 AI RESUME SCREENING SYSTEM 🎯</h1>
        <p style="font-size:1.1rem; color:#00ffff; font-weight:500; margin:0;">⚡ POWERED BY ADVANCED MACHINE LEARNING ⚡</p>
    </div>
    """, unsafe_allow_html=True)

def create_neon_metric_card(title, value, delta=None, color="cyan"):
    colors = {"cyan":"#00ffff","pink":"#ff00ff","green":"#00ff00","orange":"#ff4500"}
    delta_html = ""
    if delta:
        delta_color = "#00ff00" if delta > 0 else "#ff0000"
        delta_html = f'<div style="color:{delta_color}; font-size:.8rem; margin-top:.5rem;">{"+" if delta>0 else ""}{delta}</div>'
    st.markdown(f"""
    <div class="neon-card" style="border-color:{colors[color]}; text-align:center; min-height:140px; display:flex; flex-direction:column; justify-content:center;">
        <h4 style="color:{colors[color]}; margin-bottom:.8rem; font-size:.9rem; line-height:1.3;">{title}</h4>
        <div style="font-size:1.8rem; font-weight:700; color:#fff; font-family:'JetBrains Mono',monospace; line-height:1.2; margin-bottom:.5rem;">{value}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)

def create_progress_bar_neon(value, label="Progress"):
    st.markdown(f"""
    <div style="margin:1.0rem 0;">
        <div style="display:flex; justify-content:space-between; margin-bottom:.35rem;">
            <span style="color:#00ffff; font-size:.8rem; font-weight:500;">{label}</span>
            <span style="color:#ffffff; font-weight:600; font-size:.8rem;">{value}%</span>
        </div>
        <div style="background:rgba(26,26,26,0.8); border-radius:10px; height:10px; border:1px solid #00ffff; overflow:hidden;">
            <div style="background:linear-gradient(90deg,#00ff00,#00ffff,#ff00ff); height:100%; width:{value}%; border-radius:10px; box-shadow:0 0 12px rgba(0,255,255,0.6);"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

def main():
    load_custom_css()
    
    init_session_state()
    
    if not check_authentication():
        login_page()
        return
    
    create_authenticated_header()
    
    st.markdown("---")
    if not ensure_system_ready():
        st.error("❌ System initialization failed. Please restart the application.")
        return
    analyzer, trainer, extractor, scorer = load_components()
    trained_model, trained_vectorizer, training_meta = load_trained_model_artifacts(trainer)
    st.session_state["trained_model"] = trained_model
    st.session_state["trained_vectorizer"] = trained_vectorizer
    st.session_state["training_meta"] = training_meta

    with st.sidebar:
        user_data = st.session_state.user_data
        st.markdown(f"""
        <div class="neon-card" style="border-color:#ff00ff; padding:1rem; margin-bottom:1rem;">
            <h4 style="color:#ff00ff; text-align:center; font-size:1rem; margin-bottom:.5rem;">👤 USER INFO</h4>
            <div style="font-size:.75rem; line-height:1.4; text-align:center;">
                <div><strong>Username:</strong> {user_data['username']}</div>
                <div><strong>Email:</strong> {user_data['email']}</div>
                <div><strong>Role:</strong> {user_data.get('role', 'user').title()}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("🚪 LOGOUT", type="secondary"):
            logout_user()
        
        st.markdown("---")
        
        model_status = "FOUND" if trained_model else "MISSING"
        best_model_name = training_meta.get("best_model") if training_meta else "N/A"
        best_acc = training_meta.get("best_accuracy") if training_meta else None
        st.markdown(f"""
        <div class="neon-card" style="border-color:#00ffff; padding:1rem; margin-top:.5rem;">
            <h4 style="color:#00ffff; text-align:center; font-size:1rem; margin-bottom:.5rem;">🧠 MODEL INFO</h4>
            <div style="font-size:.75rem; line-height:1.4;">
                <div><strong>Status:</strong> {"🟢" if trained_model else "🔴"} {model_status}</div>
                <div><strong>Best Model:</strong> {best_model_name}</div>
                <div><strong>Accuracy:</strong> {f"{best_acc:.4f}" if isinstance(best_acc,(int,float)) else "N/A"}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("""
        <div style="text-align:center; padding:1rem 0;">
            <h3 style="color:#00ffff; font-size:1.1rem; margin:0;">🎛️ CONTROL PANEL</h3>
        </div>
        """, unsafe_allow_html=True)
        
        base_pages = ["🔍 Resume Analysis", "📋 Job Description Analysis", "📊 Dataset Management", "📈 Analytics Dashboard", "⚙️ System Status"]
        
        # Add admin page for admin users
        if user_data.get('role') == 'admin':
            base_pages.append("🛡️ Admin Panel")
        
        # Add profile page for all users
        base_pages.append("👤 User Profile")
        
        if "page" in st.session_state and st.session_state.page in base_pages:
            default_index = base_pages.index(st.session_state.page)
        else:
            default_index = 0
        
        page = st.selectbox(
            "🚀 Navigate to:",
            base_pages,
            index=default_index,
            key="page_selector"
        )
        
        st.session_state.page = page

        st.markdown("---")
        st.markdown("""
        <div class="neon-card" style="border-color:#ff0000; padding:1rem;">
            <h4 style="color:#ff0000; text-align:center; font-size:1rem; margin-bottom:.8rem;">⚡ SYSTEM STATUS</h4>
            <div style="text-align:center; font-size:.75rem; line-height:1.6;">
                <div style="color:#00ff00;">🟢 AI Models: ACTIVE</div>
                <div style="color:#00ff00;">🟢 Database: CONNECTED</div>
                <div style="color:#00ff00;">🟢 Analysis: READY</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    if page == "🔍 Resume Analysis":
        resume_analysis_page(analyzer, extractor, scorer)
    elif page == "📋 Job Description Analysis":
        job_description_analysis_page(extractor)
    elif page == "📊 Dataset Management":
        dataset_management_page()
    elif page == "📈 Analytics Dashboard":
        analytics_dashboard_page()
    elif page == "⚙️ System Status":
        system_status_page()
    elif page == "🛡️ Admin Panel":
        admin_panel = AdminPanel()
        if admin_panel.is_admin(user_data):
            admin_panel.render_admin_dashboard()
        else:
            st.error("❌ Access denied. Admin privileges required.")
    elif page == "👤 User Profile":
        render_user_profile_management()

def create_authenticated_header():
    user_data = st.session_state.user_data
    st.markdown(f"""
    <div style="text-align:center; padding:2rem 0; margin-bottom:2rem;">
        <h1>🚀 AI RESUME SCREENING SYSTEM 🎯</h1>
        <p style="font-size:1.1rem; color:#00ffff; font-weight:500; margin:0;">⚡ POWERED BY ADVANCED MACHINE LEARNING ⚡</p>
        <p style="font-size:0.9rem; color:#ff00ff; font-weight:400; margin-top:0.5rem;">Welcome back, {user_data['username']}! 👋</p>
    </div>
    """, unsafe_allow_html=True)

def resume_analysis_page(analyzer, extractor, scorer):
    st.markdown("""
    <div style="text-align:center; margin-bottom:2rem;">
        <h2 style="color:#00ffff; font-size:1.7rem; margin-bottom:.5rem;">🔍 RESUME ANALYSIS CENTER</h2>
        <p style="color:#ffffff; font-size:.95rem; margin:0;">Upload your resume and get instant AI-powered insights</p>
    </div>
    """, unsafe_allow_html=True)

    user_id = st.session_state.user_data['id']
    auth = UserAuth()
    
    user_scorer = ATSScorer(user_id=user_id)
    
    # Load user's active resume from database and session
    user_resume = auth.get_user_active_resume(user_id)
    
    # Check session storage for resume data
    session_resume_text = session_manager.get_user_session_data(user_id, 'extracted_resume_text')
    session_filename = session_manager.get_user_session_data(user_id, 'resume_filename')
    
    # Initialize session state based on database data or session storage
    if user_resume and not session_resume_text:
        session_manager.set_user_session_data(user_id, 'extracted_resume_text', user_resume['resume_text'])
        session_manager.set_user_session_data(user_id, 'resume_filename', user_resume['filename'])
        session_manager.set_user_session_data(user_id, 'uploaded_resume_file', "loaded_from_db")
    elif session_resume_text:
        # Resume data exists in session
        pass

    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.markdown("### 📤 UPLOAD RESUME")
        
        current_filename = session_manager.get_user_session_data(user_id, 'resume_filename')
        if user_resume or current_filename:
            filename = user_resume['filename'] if user_resume else current_filename
            st.success(f"✅ Resume loaded: {filename}")
            if st.button("🗑️ Clear Resume", type="secondary"):
                auth.clear_user_resume(user_id)
                session_manager.clear_user_session_data(user_id, 'uploaded_resume_file')
                session_manager.clear_user_session_data(user_id, 'extracted_resume_text')
                session_manager.clear_user_session_data(user_id, 'resume_filename')
                st.rerun()
        
        uploaded_file = st.file_uploader("Choose your resume file", type=['pdf', 'docx', 'txt'])
        
        if uploaded_file is not None:
            session_manager.set_user_session_data(user_id, 'uploaded_resume_file', uploaded_file)
            session_manager.set_user_session_data(user_id, 'resume_filename', uploaded_file.name)
            # Clear previous extracted text when new file is uploaded
            session_manager.clear_user_session_data(user_id, 'extracted_resume_text')
        
        target_field = st.selectbox("🎯 Target Job Field", ["Software Engineering", "Data Analyst", "Consultant"])
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.markdown("### 🎯 ANALYSIS TARGETS")
        field_info = {
            "Software Engineering": {"icon":"💻","skills":["Python","JavaScript","React","AWS","Docker"],"color":"#00ffff"},
            "Data Analyst": {"icon":"📊","skills":["SQL","Python","Tableau","Statistics","Excel"],"color":"#ff00ff"},
            "Consultant": {"icon":"🎯","skills":["Strategy","Analysis","Communication","Leadership"],"color":"#00ff00"}
        }
        info = field_info[target_field]
        skills_text = ', '.join(info['skills'])
        st.markdown(f"""
        <div style="text-align:center; color:{info['color']};">
            <div style="font-size:2.3rem; margin-bottom:.4rem;">{info['icon']}</div>
            <h4 style="font-size:1.05rem; margin-bottom:.4rem;">{target_field}</h4>
            <p style="font-size:.75rem; color:#cccccc; margin:0;">Key Skills: {skills_text}</p>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # Handle resume text extraction and storage
    current_uploaded_file = session_manager.get_user_session_data(user_id, 'uploaded_resume_file')
    current_resume_text = session_manager.get_user_session_data(user_id, 'extracted_resume_text')
    
    if current_uploaded_file is not None:
        # Extract text if not already done or if new file uploaded
        if (current_resume_text is None or 
            (uploaded_file is not None and current_uploaded_file != "loaded_from_db")):
            
            with st.spinner("🔄 Extracting text from resume..."):
                time.sleep(1)
                resume_text = extractor.extract_text(current_uploaded_file)
                session_manager.set_user_session_data(user_id, 'extracted_resume_text', resume_text)
                
                if resume_text and current_uploaded_file != "loaded_from_db":
                    current_filename = session_manager.get_user_session_data(user_id, 'resume_filename')
                    auth.save_user_resume(user_id, current_filename, resume_text)
        else:
            resume_text = current_resume_text
            
        if resume_text:
            st.success("✅ Text extraction completed!")
            with st.expander("📝 View Extracted Text", expanded=False):
                display_text = resume_text[:3000] + "..." if len(resume_text) > 3000 else resume_text
                st.text_area("Resume Content", display_text, height=200, disabled=True)

            if st.button("🚀 ANALYZE RESUME", type="primary"):
                progress_bar = st.progress(0)
                status_text = st.empty()
                steps = [
                    ("🔍 Analyzing text structure...", 20),
                    ("🎯 Calculating ATS score...", 40),
                    ("🤖 Running AI field detection...", 60),
                    ("📊 Generating insights...", 80),
                    ("✨ Finalizing results...", 100)
                ]
                for step_text, prog in steps:
                    status_text.text(step_text)
                    progress_bar.progress(prog)
                    time.sleep(0.4)
                status_text.empty()
                progress_bar.empty()

                # Model prediction integration
                trained_model = st.session_state.get("trained_model")
                trained_vectorizer = st.session_state.get("trained_vectorizer")
                training_meta = st.session_state.get("training_meta")

                model_prediction = predict_with_best_model(resume_text, trained_model, trained_vectorizer)
                if model_prediction:
                    field_recommendations = model_prediction["probabilities"]
                    predicted_field = model_prediction["predicted_field"]
                else:
                    field_recommendations = analyzer.get_field_recommendations(resume_text)
                    predicted_field = max(field_recommendations, key=field_recommendations.get)

                ats_score = user_scorer.calculate_ats_score(resume_text, target_field, user_id)
                analysis_results = analyzer.analyze_resume(resume_text, target_field)

                resume_id = user_resume['id'] if user_resume else None
                auth.save_user_analysis(user_id, resume_id, target_field, ats_score, analysis_results)

                user_stats = user_scorer.get_user_analysis_stats(user_id)

                st.markdown("## 🎉 ANALYSIS RESULTS")
                m1, m2, m3, m4 = st.columns(4)
                with m1:
                    delta = None
                    if user_stats and user_stats.get('avg_ats_score'):
                        delta = round(ats_score - user_stats['avg_ats_score'], 1)
                    create_neon_metric_card("ATS Score", f"{ats_score}%", delta=delta, color="cyan")
                with m2:
                    create_neon_metric_card("Best Match", predicted_field, color="pink")
                with m3:
                    match_percentage = analysis_results.get('match_percentage', 0)
                    create_neon_metric_card("Field Match", f"{match_percentage:.0f}%", color="green")
                with m4:
                    word_count = len(resume_text.split())
                    create_neon_metric_card("Word Count", f"{word_count}", color="orange")

                if user_stats:
                    st.markdown('<div class="neon-card" style="border-color:#8a2be2;">', unsafe_allow_html=True)
                    st.markdown("#### 📊 YOUR PERFORMANCE INSIGHTS")
                    col_s1, col_s2, col_s3, col_s4 = st.columns(4)
                    with col_s1:
                        st.metric("Total Analyses", user_stats.get('total_analyses', 0))
                    with col_s2:
                        st.metric("Personal Best", f"{user_stats.get('max_ats_score', 0):.0f}%")
                    with col_s3:
                        trend = user_stats.get('recent_trend', 'unknown')
                        trend_emoji = {"improving": "📈", "declining": "📉", "stable": "➡️"}.get(trend, "❓")
                        st.metric("Trend", f"{trend_emoji} {trend.title()}")
                    with col_s4:
                        fav_field = user_stats.get('most_common_field', 'N/A')
                        st.metric("Favorite Field", fav_field)
                    st.markdown('</div>', unsafe_allow_html=True)

                st.markdown("### 📋 DETAILED ANALYSIS")
                tab1, tab2, tab3, tab4 = st.tabs(["🎯 Requirements", "🏆 Field Scores", "💡 Suggestions", "📈 Skills Gap"])

                with tab1:
                    c_a, c_b = st.columns(2)
                    with c_a:
                        st.markdown('<div class="neon-card" style="border-color:#00ff00;">', unsafe_allow_html=True)
                        st.markdown("#### ✅ REQUIREMENTS MET")
                        req_met = analysis_results.get('requirements_met', [])[:15]
                        for r in req_met: st.markdown(f"🟢 **{r}**")
                        more = len(analysis_results.get('requirements_met', [])) - len(req_met)
                        if more > 0: st.markdown(f"*...and {more} more*")
                        st.markdown('</div>', unsafe_allow_html=True)
                    with c_b:
                        st.markdown('<div class="neon-card" style="border-color:#ff0000;">', unsafe_allow_html=True)
                        st.markdown("#### ❌ MISSING REQUIREMENTS")
                        req_miss = analysis_results.get('requirements_missing', [])[:15]
                        for r in req_miss: st.markdown(f"🔴 **{r}**")
                        more2 = len(analysis_results.get('requirements_missing', [])) - len(req_miss)
                        if more2 > 0: st.markdown(f"*...and {more2} more*")
                        st.markdown('</div>', unsafe_allow_html=True)

                with tab2:
                    st.markdown('<div class="neon-card">', unsafe_allow_html=True)
                    st.markdown("#### 🏆 FIELD COMPATIBILITY SCORES")
                    for field, confidence in sorted(field_recommendations.items(), key=lambda x: x[1], reverse=True):
                        create_progress_bar_neon(int(confidence * 100), field)
                    if model_prediction and training_meta:
                        st.markdown(f"*Model: {training_meta.get('best_model')} (accuracy {training_meta.get('best_accuracy'):.4f})*")
                    else:
                        st.markdown("*Heuristic recommendations (no trained model loaded)*")
                    st.markdown('</div>', unsafe_allow_html=True)

                with tab3:
                    st.markdown('<div class="neon-card">', unsafe_allow_html=True)
                    st.markdown("#### 💡 IMPROVEMENT SUGGESTIONS")
                    suggestions = analysis_results.get('suggestions', [])[:10]
                    for i, sgt in enumerate(suggestions, 1):
                        txt = sgt[:500] + "..." if len(sgt) > 500 else sgt
                        st.markdown(f"""
                        <div style="background:rgba(0,255,255,0.1); border-left:4px solid #00ffff; padding:1rem; margin:.6rem 0; border-radius:5px;">
                            <strong style="color:#00ffff; font-size:.8rem;">Suggestion {i}:</strong><br>
                            <span style="font-size:.75rem; line-height:1.5;">{txt}</span>
                        </div>
                        """, unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)

                with tab4:
                    st.markdown('<div class="neon-card">', unsafe_allow_html=True)
                    st.markdown("#### 📈 SKILLS GAP ANALYSIS")
                    skills_data = analysis_results.get('skills_analysis', {})
                    if skills_data:
                        top_skills = dict(list(skills_data.items())[:20])
                        skills_df = pd.DataFrame(list(top_skills.items()), columns=['Skill', 'Score'])
                        skills_df['Score'] = skills_df['Score'] * 100
                        fig = px.bar(skills_df, x='Skill', y='Score', title="Skills Proficiency Analysis (Top 20)",
                                     color='Score', color_continuous_scale=['#ff0000', '#ffff00', '#00ff00'])
                        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                                          font_color='white', title_font_color='#00ffff', font_size=10, height=400)
                        fig.update_xaxes(tickangle=45)
                        st.plotly_chart(fig, use_container_width=True)
                    st.markdown('</div>', unsafe_allow_html=True)

                analysis_results_data = {
                    'ats_score': ats_score,
                    'predicted_field': predicted_field,
                    'field_recommendations': field_recommendations,
                    'analysis_results': analysis_results,
                    'target_field': target_field,
                    'user_stats': user_stats,
                    'timestamp': datetime.now().isoformat()
                }
                session_manager.set_user_session_data(user_id, 'last_analysis_results', analysis_results_data)

def analytics_dashboard_page():
    st.markdown("""
    <div style="text-align:center; margin-bottom:2rem;">
        <h2 style="color:#ff4500; font-size:1.7rem; margin-bottom:.5rem;">📈 ANALYTICS DASHBOARD</h2>
        <p style="color:#ffffff; font-size:.95rem; margin:0;">Monitor your personal performance and usage analytics</p>
    </div>
    """, unsafe_allow_html=True)
    
    user_id = st.session_state.user_data['id']
    auth = UserAuth()
    
    session_info = session_manager.get_session_info(user_id)
    
    # Get user's analysis history
    user_history = auth.get_user_analysis_history(user_id)
    
    # Display session info
    st.markdown('<div class="neon-card">', unsafe_allow_html=True)
    st.markdown("#### 🔒 SESSION INFORMATION")
    col_s1, col_s2, col_s3 = st.columns(3)
    with col_s1:
        st.metric("Session Keys", session_info.get('active_keys', 0))
    with col_s2:
        st.metric("Session Size", f"{session_info.get('size', 0)} bytes")
    with col_s3:
        if st.button("🧹 Clear Session Data"):
            session_manager.clear_user_session_data(user_id)
            st.success("Session data cleared!")
            st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
    
    if user_history:
        # Convert to DataFrame for analysis
        df = pd.DataFrame(user_history)
        df['created_at'] = pd.to_datetime(df['created_at'])
        df['date'] = df['created_at'].dt.date
        
        left, right = st.columns(2)
        with left:
            st.markdown('<div class="neon-card">', unsafe_allow_html=True)
            st.markdown("#### 📊 Your ATS Score Distribution")
            fig1 = px.scatter(df, x='ats_score', y=[1]*len(df), 
                             title="Your ATS Score Points",
                             color='ats_score',
                             color_continuous_scale=['#ff0000', '#ffff00', '#00ff00'],
                             size=[20]*len(df),
                             hover_data={'ats_score': True, 'target_field': True, 'created_at': True})
            fig1.update_layout(
                plot_bgcolor='rgba(0,0,0,0)', 
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='white', 
                title_font_color='#00ffff', 
                height=350,
                yaxis=dict(showticklabels=False, title="", range=[0.5, 1.5]),
                xaxis=dict(title="ATS Score", range=[0, 100])
            )
            fig1.update_traces(marker=dict(line=dict(width=2, color='white')))
            st.plotly_chart(fig1, use_container_width=True)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Average Score", f"{df['ats_score'].mean():.1f}")
            with col2:
                st.metric("Highest Score", f"{df['ats_score'].max():.1f}")
            with col3:
                st.metric("Latest Score", f"{df['ats_score'].iloc[-1]:.1f}")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with right:
            st.markdown('<div class="neon-card">', unsafe_allow_html=True)
            st.markdown("#### 🎯 Your Field Analysis Trends")
            field_counts = df['target_field'].value_counts()
            fig2 = px.pie(values=field_counts.values, names=field_counts.index, title="Your Analysis by Field",
                          color_discrete_sequence=['#00ffff','#ff00ff','#00ff00'])
            fig2.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                               font_color='white', title_font_color='#ff00ff', height=350)
            st.plotly_chart(fig2, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("📊 No analysis history found. Upload and analyze a resume to see your personal analytics!")

def system_status_page():
    trained_model = st.session_state.get("trained_model")
    trained_vectorizer = st.session_state.get("trained_vectorizer")
    training_meta = st.session_state.get("training_meta")
    
    st.markdown("""
    <div style="text-align:center; margin-bottom:2rem;">
        <h2 style="color:#ff4500; font-size:1.7rem; margin-bottom:.5rem;">⚙️ SYSTEM STATUS</h2>
        <p style="color:#ffffff; font-size:.95rem; margin:0;">Real-time system health and component status monitoring</p>
    </div>
    """, unsafe_allow_html=True)
    
    
    # System Health Overview
    st.markdown('<div class="neon-card">', unsafe_allow_html=True)
    st.markdown("#### 🔍 SYSTEM HEALTH OVERVIEW")
    
    # Check system components
    import os
    from pathlib import Path
    
    # Component status checks
    components_status = {
        "AI Models": {"status": "ACTIVE" if trained_model else "MISSING", "color": "🟢" if trained_model else "🔴"},
        "Database": {"status": "CONNECTED", "color": "🟢"},  # Assuming DB is connected if app is running
        "Data Directory": {"status": "FOUND" if os.path.exists('data') else "MISSING", "color": "🟢" if os.path.exists('data') else "🔴"},
        "Models Directory": {"status": "FOUND" if os.path.exists('models') else "MISSING", "color": "🟢" if os.path.exists('models') else "🔴"},
        "Session Manager": {"status": "ACTIVE", "color": "🟢"},
        "Text Extractor": {"status": "ACTIVE", "color": "🟢"},
        "Analysis Engine": {"status": "READY", "color": "🟢"}
    }
    
    # Display component status in grid
    col1, col2, col3, col4 = st.columns(4)
    
    components_list = list(components_status.items())
    for i, (component, info) in enumerate(components_list):
        col = [col1, col2, col3, col4][i % 4]
        with col:
            st.markdown(f"""
            <div class="neon-card" style="border-color:{'#00ff00' if info['color'] == '🟢' else '#ff0000'}; text-align:center; min-height:100px; display:flex; flex-direction:column; justify-content:center;">
                <div style="font-size:1.2rem; margin-bottom:0.5rem;">{info['color']}</div>
                <h5 style="color:{'#00ff00' if info['color'] == '🟢' else '#ff0000'}; margin-bottom:0.3rem; font-size:0.8rem;">{component}</h5>
                <div style="font-size:0.7rem; color:#fff; font-weight:600;">{info['status']}</div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Model Information
    if trained_model and training_meta:
        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.markdown("#### 🧠 AI MODEL DETAILS")
        
        col_m1, col_m2, col_m3 = st.columns(3)
        
        with col_m1:
            st.markdown("**Model Information:**")
            st.write(f"Best Model: {training_meta.get('best_model', 'N/A')}")
            st.write(f"Accuracy: {training_meta.get('best_accuracy', 0):.4f}")
            st.write(f"Training Date: {training_meta.get('training_date', 'N/A')}")
        
        with col_m2:
            st.markdown("**Performance Metrics:**")
            st.write(f"Precision: {training_meta.get('precision', 'N/A')}")
            st.write(f"Recall: {training_meta.get('recall', 'N/A')}")
            st.write(f"F1 Score: {training_meta.get('f1_score', 'N/A')}")
        
        with col_m3:
            st.markdown("**Model Status:**")
            model_size = "N/A"
            try:
                if os.path.exists('models/field_classifier.pkl'):
                    model_size = f"{os.path.getsize('models/field_classifier.pkl') // 1024} KB"
            except:
                pass
            st.write(f"Model Size: {model_size}")
            st.write(f"Status: {'✅ Loaded' if trained_model else '❌ Not Loaded'}")
            st.write(f"Ready for Analysis: {'Yes' if trained_model else 'No'}")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # System Resources and Statistics
    st.markdown('<div class="neon-card">', unsafe_allow_html=True)
    st.markdown("#### 📊 SYSTEM STATISTICS")
    
    col_s1, col_s2 = st.columns(2)
    
    with col_s1:
        st.markdown("**File System Status:**")
        
        # Check important files
        important_files = [
            'data/users.db',
            'models/field_classifier.pkl',
            'models/vectorizer.pkl',
            'data/comprehensive_training_dataset.csv'
        ]
        
        for file_path in important_files:
            exists = os.path.exists(file_path)
            size = ""
            if exists:
                try:
                    size = f" ({os.path.getsize(file_path) // 1024} KB)"
                except:
                    size = ""
            
            st.write(f"{'✅' if exists else '❌'} {os.path.basename(file_path)}{size}")
    
    with col_s2:
        st.markdown("**Session Information:**")
        user_id = st.session_state.user_data['id']
        session_info = session_manager.get_session_info(user_id)
        
        st.write(f"Your Active Sessions: {session_info.get('active_keys', 0)}")
        st.write(f"Session Data Size: {session_info.get('size', 0)} bytes")
        
        # Total system sessions
        try:
            total_sessions = len([f for f in os.listdir('data/sessions') if f.endswith('.json')])
            st.write(f"Total System Sessions: {total_sessions}")
        except:
            st.write("Total System Sessions: N/A")
        
        st.write(f"Current User: {st.session_state.user_data.get('username', 'N/A')}")
        st.write(f"User Role: {st.session_state.user_data.get('role', 'user').title()}")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # System Actions
    st.markdown('<div class="neon-card">', unsafe_allow_html=True)
    st.markdown("#### 🔧 SYSTEM ACTIONS")
    
    col_a1, col_a2, col_a3 = st.columns(3)
    
    with col_a1:
        st.markdown("**Session Management:**")
        if st.button("🧹 Cleanup Expired Sessions"):
            cleaned_count = session_manager.cleanup_expired_sessions()
            st.success(f"Cleaned up {cleaned_count} expired session entries")
        
        if st.button("🔄 Refresh Status"):
            st.rerun()
    
    with col_a2:
        st.markdown("**System Health:**")
        if st.button("🔍 Run System Check"):
            st.info("System check completed - all components verified above")
        
        if st.button("📊 View System Metrics"):
            st.info("System metrics displayed in the statistics section above")
    
    with col_a3:
        st.markdown("**Quick Actions:**")
        if st.button("📈 Go to Analytics"):
            st.session_state.page = "📈 Analytics Dashboard"
            st.rerun()
        
        if st.button("🛡️ Admin Panel") and st.session_state.user_data.get('role') == 'admin':
            st.session_state.page = "🛡️ Admin Panel"
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # System Uptime and Performance
    st.markdown('<div class="neon-card">', unsafe_allow_html=True)
    st.markdown("#### ⏱️ SYSTEM PERFORMANCE")
    
    col_p1, col_p2, col_p3, col_p4 = st.columns(4)
    
    with col_p1:
        st.markdown(f"""
        <div style="text-align:center;">
            <h4 style="color:#00ffff; margin-bottom:0.5rem;">System Status</h4>
            <div style="font-size:1.2rem; color:#00ff00;">🟢 ONLINE</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col_p2:
        st.markdown(f"""
        <div style="text-align:center;">
            <h4 style="color:#00ffff; margin-bottom:0.5rem;">Response Time</h4>
            <div style="font-size:1.2rem; color:#00ff00;">< 1s</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col_p3:
        st.markdown(f"""
        <div style="text-align:center;">
            <h4 style="color:#00ffff; margin-bottom:0.5rem;">Analysis Ready</h4>
            <div style="font-size:1.2rem; color:#00ff00;">{'✅ YES' if trained_model else '❌ NO'}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col_p4:
        st.markdown(f"""
        <div style="text-align:center;">
            <h4 style="color:#00ffff; margin-bottom:0.5rem;">Data Integrity</h4>
            <div style="font-size:1.2rem; color:#00ff00;">🟢 GOOD</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

def dataset_management_page():
    st.markdown("""
    <div style="text-align:center; margin-bottom:2rem;">
        <h2 style="color:#ff4500; font-size:1.7rem; margin-bottom:.5rem;">📊 DATASET MANAGEMENT</h2>
        <p style="color:#ffffff; font-size:.95rem; margin:0;">Manage your dataset for training AI models</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Load training dataset information
    try:
        from dataset_loader import load_dataset
        df = load_dataset()
        
        if df is not None and len(df) > 0:
            st.markdown('<div class="neon-card">', unsafe_allow_html=True)
            st.markdown("#### 🤖 TRAINING DATASET OVERVIEW")
            
            # Dataset statistics
            total_samples = len(df)
            field_counts = df['job_field'].value_counts()
            avg_score = df['ats_score'].mean()
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                create_neon_metric_card("Total Samples", f"{total_samples:,}", color="cyan")
            with col2:
                create_neon_metric_card("Job Fields", len(field_counts), color="pink")
            with col3:
                create_neon_metric_card("Avg ATS Score", f"{avg_score:.1f}%", color="green")
            with col4:
                total_words = df['resume_text'].str.split().str.len().sum()
                create_neon_metric_card("Total Words", f"{total_words:,}", color="orange")
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Field distribution
            st.markdown('<div class="neon-card">', unsafe_allow_html=True)
            st.markdown("#### 📈 FIELD DISTRIBUTION")
            
            col_chart1, col_chart2 = st.columns(2)
            
            with col_chart1:
                st.markdown("**Samples per Job Field:**")
                field_data = pd.DataFrame({
                    'Job Field': field_counts.index,
                    'Count': field_counts.values
                })
                st.bar_chart(field_data.set_index('Job Field'))
            
            with col_chart2:
                st.markdown("**Experience Level Distribution:**")
                if 'experience_level' in df.columns:
                    exp_counts = df['experience_level'].value_counts()
                    exp_data = pd.DataFrame({
                        'Experience Level': exp_counts.index,
                        'Count': exp_counts.values
                    })
                    st.bar_chart(exp_data.set_index('Experience Level'))
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Sample data preview
            st.markdown('<div class="neon-card">', unsafe_allow_html=True)
            st.markdown("#### 📄 SAMPLE RESUME ENTRIES")
            
            # Filter options
            col_filter1, col_filter2 = st.columns(2)
            with col_filter1:
                selected_field = st.selectbox("Filter by Job Field:", 
                                            ['All'] + list(df['job_field'].unique()))
            with col_filter2:
                if 'experience_level' in df.columns:
                    selected_exp = st.selectbox("Filter by Experience:", 
                                              ['All'] + list(df['experience_level'].unique()))
                else:
                    selected_exp = 'All'
            
            # Apply filters
            filtered_df = df.copy()
            if selected_field != 'All':
                filtered_df = filtered_df[filtered_df['job_field'] == selected_field]
            if selected_exp != 'All' and 'experience_level' in df.columns:
                filtered_df = filtered_df[filtered_df['experience_level'] == selected_exp]
            
            st.write(f"**Showing {len(filtered_df)} samples** (filtered from {total_samples} total)")
            
            # Display sample entries
            num_samples = st.slider("Number of samples to display:", 1, min(20, len(filtered_df)), 5)
            sample_df = filtered_df.head(num_samples)
            
            for idx, row in sample_df.iterrows():
                with st.expander(f"📄 {row['job_field']} - ID: {row.get('id', idx)}", expanded=False):
                    col_info1, col_info2 = st.columns(2)
                    with col_info1:
                        st.write(f"**Job Field:** {row['job_field']}")
                        if 'experience_level' in row:
                            st.write(f"**Experience:** {row['experience_level']}")
                    with col_info2:
                        st.write(f"**ATS Score:** {row['ats_score']}%")
                        if 'skills_count' in row:
                            st.write(f"**Skills Count:** {row['skills_count']}")
                    
                    # Show resume text preview
                    resume_text = str(row['resume_text'])
                    preview_text = resume_text[:300] + "..." if len(resume_text) > 300 else resume_text
                    st.text_area("Resume Text Preview:", preview_text, height=120, disabled=True, key=f"preview_{idx}")
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Dataset statistics
            st.markdown('<div class="neon-card">', unsafe_allow_html=True)
            st.markdown("#### 📊 DETAILED STATISTICS")
            
            col_stats1, col_stats2 = st.columns(2)
            
            with col_stats1:
                st.markdown("**ATS Score Statistics:**")
                score_stats = df['ats_score'].describe()
                st.write(f"• Mean: {score_stats['mean']:.1f}%")
                st.write(f"• Median: {score_stats['50%']:.1f}%")
                st.write(f"• Min: {score_stats['min']:.1f}%")
                st.write(f"• Max: {score_stats['max']:.1f}%")
                st.write(f"• Std Dev: {score_stats['std']:.1f}%")
            
            with col_stats2:
                st.markdown("**Text Length Statistics:**")
                df['text_length'] = df['resume_text'].str.len()
                length_stats = df['text_length'].describe()
                st.write(f"• Mean Length: {length_stats['mean']:.0f} chars")
                st.write(f"• Median Length: {length_stats['50%']:.0f} chars")
                st.write(f"• Min Length: {length_stats['min']:.0f} chars")
                st.write(f"• Max Length: {length_stats['max']:.0f} chars")
                
                # Word count statistics
                df['word_count'] = df['resume_text'].str.split().str.len()
                avg_words = df['word_count'].mean()
                st.write(f"• Avg Words: {avg_words:.0f}")
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Download options
            st.markdown('<div class="neon-card" style="border-color:#00ff00;">', unsafe_allow_html=True)
            st.markdown("#### 💾 DOWNLOAD OPTIONS")
            
            col_download1, col_download2, col_download3 = st.columns(3)
            
            with col_download1:
                # Download full dataset
                csv_data = df.to_csv(index=False)
                st.download_button(
                    label="📥 Download Full Dataset",
                    data=csv_data,
                    file_name=f"training_dataset_full_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    help="Download the complete training dataset"
                )
            
            with col_download2:
                # Download filtered data
                if len(filtered_df) < len(df):
                    filtered_csv = filtered_df.to_csv(index=False)
                    filter_name = f"{selected_field}_{selected_exp}".replace(" ", "_").replace("All_", "")
                    st.download_button(
                        label="📥 Download Filtered Data",
                        data=filtered_csv,
                        file_name=f"training_dataset_{filter_name}_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv",
                        help="Download the currently filtered dataset"
                    )
                else:
                    st.button("📥 Download Filtered Data", disabled=True, help="No filters applied")
            
            with col_download3:
                # Download sample data
                sample_csv = sample_df.to_csv(index=False)
                st.download_button(
                    label="📥 Download Sample Data",
                    data=sample_csv,
                    file_name=f"training_dataset_sample_{num_samples}_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    help=f"Download the {num_samples} displayed samples"
                )
            
            st.markdown('</div>', unsafe_allow_html=True)
            
        else:
            st.error("❌ No training dataset found. Please ensure the dataset is properly loaded.")
            
    except Exception as e:
        st.error(f"❌ Error loading dataset: {str(e)}")
        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.markdown("#### 🔧 TROUBLESHOOTING")
        st.markdown("""
        **If you're seeing this error:**
        1. Ensure the dataset files exist in the `data/` directory
        2. Check that `dataset_loader.py` is working correctly
        3. Verify the CSV files are not corrupted
        4. Try restarting the application
        """)
        st.markdown('</div>', unsafe_allow_html=True)

def job_description_analysis_page(extractor):
    st.markdown("""
    <div style="text-align:center; margin-bottom:2rem;">
        <h2 style="color:#ff6b35; font-size:1.7rem; margin-bottom:.5rem;">📋 JOB DESCRIPTION ANALYSIS</h2>
        <p style="color:#ffffff; font-size:.95rem; margin:0;">Upload job descriptions and analyze resume compatibility</p>
    </div>
    """, unsafe_allow_html=True)

    user_id = st.session_state.user_data['id']
    jd_processor = JDProcessor(user_id=user_id)
    
    # Check for existing JD in session
    active_jd = session_manager.get_user_session_data(user_id, 'active_jd')
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.markdown("### 🏢 COMPANY & JOB DETAILS")
        
        company_name = st.text_input("Company Name", placeholder="Enter company name")
        job_title = st.text_input("Job Title", placeholder="Enter job title/position")
        
        st.markdown("### 📤 UPLOAD JOB DESCRIPTION")
        uploaded_jd = st.file_uploader(
            "Choose JD file",
            type=['pdf', 'docx', 'txt'],
            help="Upload job description in PDF, Word, or text format"
        )
        
        if st.button("🔄 PROCESS JOB DESCRIPTION", type="primary"):
            if uploaded_jd and company_name and job_title:
                with st.spinner("Processing job description..."):
                    jd_analysis, message = jd_processor.process_jd_file(uploaded_jd, company_name, job_title)
                    
                    if jd_analysis:
                        st.success(message)
                        active_jd = session_manager.get_user_session_data(user_id, 'active_jd')
                    else:
                        st.error(message)
            else:
                st.error("Please provide company name, job title, and upload a JD file")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        if active_jd:
            st.markdown('<div class="neon-card">', unsafe_allow_html=True)
            st.markdown("### ✅ ACTIVE JOB DESCRIPTION")
            
            st.markdown(f"**Company:** {active_jd['company_name']}")
            st.markdown(f"**Position:** {active_jd['job_title']}")
            st.markdown(f"**Field:** {active_jd['jd_analysis']['job_field']}")
            st.markdown(f"**File:** {active_jd['filename']}")
            
            # Show JD analysis summary
            jd_analysis = active_jd['jd_analysis']
            
            # Skills summary
            total_skills = sum(len(skills) for skills in jd_analysis['required_skills'].values())
            st.markdown(f"**Required Skills:** {total_skills} identified")
            
            # Experience and education
            st.markdown(f"**Experience:** {jd_analysis['experience_requirements']}")
            st.markdown(f"**Education:** {', '.join(jd_analysis['education_requirements'])}")
            
            if st.button("🗑️ Clear JD", type="secondary"):
                session_manager.set_user_session_data(user_id, 'active_jd', None)
                st.rerun()
            
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="neon-card">', unsafe_allow_html=True)
            st.markdown("### 📋 NO ACTIVE JD")
            st.info("Upload and process a job description to begin analysis")
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Resume comparison section
    if active_jd:
        st.markdown("---")
        st.markdown("""
        <div style="text-align:center; margin:2rem 0;">
            <h3 style="color:#00ff00; font-size:1.5rem;">🔍 RESUME vs JD ANALYSIS</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # Check for active resume
        auth = UserAuth()
        user_resume = auth.get_user_active_resume(user_id)
        session_resume_text = session_manager.get_user_session_data(user_id, 'extracted_resume_text')
        
        if user_resume or session_resume_text:
            resume_text = session_resume_text or user_resume['resume_text']
            
            col_analysis1, col_analysis2 = st.columns([1, 1])
            
            with col_analysis1:
                st.markdown('<div class="neon-card">', unsafe_allow_html=True)
                st.markdown("### 📊 COMPATIBILITY ANALYSIS")
                
                if st.button("🚀 ANALYZE COMPATIBILITY", type="primary"):
                    with st.spinner("Analyzing resume against job description..."):
                        comparison_result = jd_processor.compare_resume_with_jd(resume_text, active_jd['jd_analysis'])
                        
                        if comparison_result:
                            # Store results in session
                            session_manager.set_user_session_data(user_id, 'jd_comparison_result', comparison_result)
                            st.success("Analysis complete!")
                
                st.markdown('</div>', unsafe_allow_html=True)
            
            with col_analysis2:
                st.markdown('<div class="neon-card">', unsafe_allow_html=True)
                st.markdown("### 📈 QUICK STATS")
                
                # Show basic resume info
                resume_filename = session_manager.get_user_session_data(user_id, 'resume_filename') or (user_resume['filename'] if user_resume else 'Unknown')
                st.markdown(f"**Resume:** {resume_filename}")
                st.markdown(f"**Word Count:** {len(resume_text.split())}")
                st.markdown(f"**JD Field:** {active_jd['jd_analysis']['job_field']}")
                
                st.markdown('</div>', unsafe_allow_html=True)
            
            # Display analysis results
            comparison_result = session_manager.get_user_session_data(user_id, 'jd_comparison_result')
            if comparison_result:
                display_jd_comparison_results(comparison_result, active_jd['jd_analysis'])
        
        else:
            st.warning("⚠️ No active resume found. Please upload a resume in the Resume Analysis page first.")

def display_jd_comparison_results(comparison_result, jd_analysis):
    """Display comprehensive JD comparison results with visualizations"""
    
    st.markdown("---")
    st.markdown("""
    <div style="text-align:center; margin:2rem 0;">
        <h3 style="color:#ff6b35; font-size:1.5rem;">📊 DETAILED ANALYSIS RESULTS</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Main score display
    col_score1, col_score2, col_score3 = st.columns(3)
    
    with col_score1:
        create_neon_metric_card(
            "Final ATS Score", 
            f"{comparison_result['final_ats_score']:.1f}%", 
            color="cyan"
        )
    
    with col_score2:
        create_neon_metric_card(
            "Base ATS Score", 
            f"{comparison_result['base_ats_score']:.1f}%", 
            color="green"
        )
    
    with col_score3:
        create_neon_metric_card(
            "JD Match Score", 
            f"{comparison_result['jd_specific_score']:.1f}%", 
            color="orange"
        )
    
    # Skills analysis visualization
    st.markdown('<div class="neon-card">', unsafe_allow_html=True)
    st.markdown("### 🎯 SKILLS MATCH ANALYSIS")
    
    jd_match = comparison_result['jd_match_analysis']
    skills_data = []
    
    for category, analysis in jd_match['skills_analysis'].items():
        if analysis['matched'] or analysis['missing']:
            skills_data.append({
                'Category': category.replace('_', ' ').title(),
                'Matched': len(analysis['matched']),
                'Missing': len(analysis['missing']),
                'Match Rate': analysis['match_rate'] * 100
            })
    
    if skills_data:
        df_skills = pd.DataFrame(skills_data)
        
        # Create skills match visualization
        fig_skills = make_subplots(
            rows=1, cols=2,
            subplot_titles=('Skills Match by Category', 'Match Rate Distribution'),
            specs=[[{"type": "bar"}, {"type": "bar"}]]
        )
        
        # Skills match bar chart
        fig_skills.add_trace(
            go.Bar(name='Matched', x=df_skills['Category'], y=df_skills['Matched'], 
                   marker_color='#00ff00', opacity=0.8),
            row=1, col=1
        )
        fig_skills.add_trace(
            go.Bar(name='Missing', x=df_skills['Category'], y=df_skills['Missing'], 
                   marker_color='#ff4444', opacity=0.8),
            row=1, col=1
        )
        
        # Match rate bar chart
        fig_skills.add_trace(
            go.Bar(x=df_skills['Category'], y=df_skills['Match Rate'], 
                   marker_color='#00ffff', opacity=0.8, showlegend=False),
            row=1, col=2
        )
        
        fig_skills.update_layout(
            height=400,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white'),
            title_font=dict(color='#00ffff')
        )
        
        st.plotly_chart(fig_skills, use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Detailed breakdown
    col_breakdown1, col_breakdown2 = st.columns([1, 1])
    
    with col_breakdown1:
        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.markdown("### 📋 SKILLS BREAKDOWN")
        
        for category, analysis in jd_match['skills_analysis'].items():
            if analysis['matched'] or analysis['missing']:
                st.markdown(f"**{category.replace('_', ' ').title()}:**")
                
                if analysis['matched']:
                    st.markdown(f"✅ **Matched ({len(analysis['matched'])}):** {', '.join(analysis['matched'][:5])}")
                
                if analysis['missing']:
                    st.markdown(f"❌ **Missing ({len(analysis['missing'])}):** {', '.join(analysis['missing'][:5])}")
                
                st.markdown(f"📊 **Match Rate:** {analysis['match_rate']*100:.1f}%")
                st.markdown("---")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col_breakdown2:
        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.markdown("### 🎯 RECOMMENDATIONS")
        
        recommendations = comparison_result['recommendations']
        
        for i, rec in enumerate(recommendations[:8]):  # Show top 8 recommendations
            priority_color = {
                'High': '#ff4444',
                'Medium': '#ffaa00',
                'Low': '#00ff00'
            }.get(rec['priority'], '#ffffff')
            
            st.markdown(f"""
            <div style="border-left: 3px solid {priority_color}; padding-left: 10px; margin-bottom: 15px;">
                <strong style="color: {priority_color};">{rec['category']} ({rec['priority']} Priority)</strong><br>
                <span style="color: #ffffff;">{rec['recommendation']}</span><br>
                <small style="color: #aaaaaa;">Impact: {rec['impact']}</small>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Overall compatibility gauge
    st.markdown('<div class="neon-card">', unsafe_allow_html=True)
    st.markdown("### 🎯 OVERALL COMPATIBILITY")
    
    overall_match = jd_match['overall_skill_match_rate'] * 100
    
    # Create gauge chart
    fig_gauge = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = overall_match,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Skills Compatibility %"},
        delta = {'reference': 70},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "#00ffff"},
            'steps': [
                {'range': [0, 50], 'color': "#ff4444"},
                {'range': [50, 75], 'color': "#ffaa00"},
                {'range': [75, 100], 'color': "#00ff00"}
            ],
            'threshold': {
                'line': {'color': "white", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    
    fig_gauge.update_layout(
        height=300,
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    
    st.plotly_chart(fig_gauge, use_container_width=True)
    
    # Compatibility interpretation
    if overall_match >= 75:
        st.success("🎉 Excellent match! This resume aligns very well with the job requirements.")
    elif overall_match >= 50:
        st.warning("⚠️ Good match with room for improvement. Consider addressing the missing skills.")
    else:
        st.error("❌ Significant gaps identified. Major improvements needed to match job requirements.")
    
    st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main()
