"""
AI Resume Analyzer Application
==============================
Main entry point for the Streamlit application.
Allows users to upload a PDF resume and a job description to calculate
match scores, perform skill extraction, and get AI-powered recommendations.
"""

import streamlit as st
from utils.pdf_processor import extract_text
from utils.matcher import calculate_scores
from utils.extractor import skill_analysis
from utils.report import generate_report
from ui.styles import apply_custom_styles

# ==========================================
# Application Configuration
# ==========================================
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply global styling
apply_custom_styles()

# ==========================================
# Sidebar Configuration
# ==========================================
with st.sidebar:
    st.markdown("## ⚙️ Settings")
    api_key = st.text_input(
        "OpenAI API Key (Optional)", 
        type="password", 
        help="Enter your OpenAI API key to unlock AI-powered resume rewrites and tailored suggestions."
    )
    if not api_key:
        st.info("💡 Pro Tip: Providing an API key enables the AI suggestion features!")
    else:
        st.success("✅ API Key configured")

# ==========================================
# 1. Header (Title + Subtitle)
# ==========================================
with st.container():
    st.markdown("""
    <div style='text-align: center; padding: 1rem 0 2rem 0;'>
        <h1 style='font-size: 3.5rem; font-weight: 800; margin-bottom: 0.5rem; background: -webkit-linear-gradient(45deg, #4F46E5, #ec4899); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>AI Resume Analyzer</h1>
        <p style='font-size: 1.2rem; color: #64748b; max-width: 600px; margin: 0 auto; line-height: 1.6;'>
            Elevate your career. Align your resume directly with your dream job description using advanced NLP and AI analysis.
        </p>
    </div>
    """, unsafe_allow_html=True)

# ==========================================
# 2. Input Section (Resume + Job Description)
# ==========================================
with st.container():
    st.markdown("### 📥 Input Data")
    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown("##### 1. Upload Resume")
        uploaded_file = st.file_uploader("Choose a PDF file", type="pdf", label_visibility="collapsed")

    with col2:
        st.markdown("##### 2. Job Description")
        job_description = st.text_area(
            "Paste the job description here", 
            height=200, 
            placeholder="E.g., We are looking for a Software Engineer with experience in Python and SQL...", 
            label_visibility="collapsed"
        )

    # Action trigger
    analyze_button = st.button("🚀 Analyze Resume", type="primary", use_container_width=True)

# ==========================================
# 3. Results Section
# ==========================================
if analyze_button:
    # Input validation
    if uploaded_file is None:
        st.warning("Please upload a PDF resume first.")
    elif not job_description.strip():
        st.warning("Please provide a job description for analysis.")
    else:
        with st.spinner("🔍 Extracting text and analyzing match..."):
            try:
                # Core Processing Pipeline
                resume_text = extract_text(uploaded_file)
                
                if resume_text and resume_text.strip():
                    # 1. Extract skills and compute gaps
                    resume_skills, jd_skills, missing_skills = skill_analysis(resume_text, job_description)
                    
                    # 2. Compute ATS scores
                    scores = calculate_scores(resume_text, job_description, resume_skills, jd_skills, missing_skills)
                    overall_score = scores['overall_score']
                    keyword_score = scores['keyword_score']
                    skills_score = scores['skills_score']
                    
                    st.success("✅ Analysis Complete!")
                    
                    # --- Match Score Widget ---
                    with st.container():
                        st.markdown("### 🎯 Match Score")
                        score_html = f"""
                        <div class="score-card" style="margin-bottom: 1rem;">
                            <div class="score-label">Overall Match Percentage</div>
                            <div class="score-value">{overall_score:.1f}%</div>
                        </div>
                        """
                        st.markdown(score_html, unsafe_allow_html=True)
                        st.progress(int(overall_score) / 100.0)
                    
                    st.divider()
                    
                    # --- ATS Breakdown Widget ---
                    with st.container():
                        st.markdown("### 📊 ATS Breakdown")
                        score_col1, score_col2, score_col3 = st.columns(3)
                        with score_col1:
                            target_score = 75
                            delta_val = overall_score - target_score
                            st.metric(label="Overall ATS Score", value=f"{overall_score:.1f}%", delta=f"{delta_val:+.1f}% vs Target ({target_score}%)")
                        with score_col2:
                            st.metric(label="Keyword Match", value=f"{keyword_score:.1f}%")
                        with score_col3:
                            st.metric(label="Skills Match", value=f"{skills_score:.1f}%")
                            
                    st.divider()
                    
                    # --- Skill Analysis Widget ---
                    with st.container():
                        st.markdown("### 🛠️ Skill Gap Analysis")
                        col_skills_1, col_skills_2 = st.columns(2, gap="large")
                        
                        with col_skills_1:
                            st.markdown(f"#### ✅ Matched Skills ({len(resume_skills)})")
                            if resume_skills:
                                badges_html = " ".join([f"<span class='badge badge-green'>{s.title()}</span>" for s in resume_skills])
                                st.markdown(f"<div>{badges_html}</div>", unsafe_allow_html=True)
                            else:
                                st.info("No predefined skills found.")
                                
                        with col_skills_2:
                            st.markdown(f"#### ❌ Missing Skills ({len(missing_skills)})")
                            if missing_skills:
                                badges_html = " ".join([f"<span class='badge badge-red'>{s.title()}</span>" for s in missing_skills])
                                st.markdown(f"<div>{badges_html}</div>", unsafe_allow_html=True)
                            elif not jd_skills:
                                st.info("No predefined skills required by JD.")
                            else:
                                st.success("🎉 None! All JD skills matched.")
                                
                    st.divider()
                    
                    # --- Suggestions Widget ---
                    with st.container():
                        st.markdown("### 💡 Recommendations")
                        
                        # General advice based on score
                        if overall_score < 50:
                            st.warning("**Needs improvement:** Try to align your experience more closely with the job description.")
                        elif overall_score <= 75:
                            st.info("**Good but can improve:** You have a solid foundation, but adding more keywords could boost your chances.")
                        else:
                            st.success("**Strong match:** Your resume aligns very well with the job description!")
                            
                        # Missing skill warning
                        if missing_skills:
                            missing_str = ", ".join([s.title() for s in missing_skills])
                            st.warning(f"**Skill Gap Identified:** You should consider adding: {missing_str}")
                            
                        # AI SUGGESTIONS
                        st.markdown("#### ✨ AI Resume Writer")
                        ai_feedback = None
                        if api_key:
                            with st.spinner("🤖 Generating AI suggestions..."):
                                from utils.ai_assistant import get_ai_suggestions
                                ai_feedback = get_ai_suggestions(resume_text, job_description, api_key)
                                st.markdown(ai_feedback)
                        else:
                            st.info("🔒 Enter your OpenAI API key in the sidebar to unlock AI-powered bullet point rewrites and tailored suggestions.")
                            
                    st.divider()
                    
                    # --- Export section ---
                    with st.container():
                        st.markdown("### 📥 Export Results")
                        
                        # Generate the clean text report
                        report_text = generate_report(scores, resume_skills, missing_skills, ai_feedback)
                            
                        st.download_button(
                            label="Download Full Report (TXT)",
                            data=report_text,
                            file_name="resume_analysis_report.txt",
                            mime="text/plain",
                            use_container_width=True
                        )
                        
                else:
                    st.error("The uploaded file is empty or could not be read. It might be a scanned image.")
                    
            except Exception as e:
                st.error(f"An error occurred while reading the PDF: {e}")
