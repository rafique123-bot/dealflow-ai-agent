import streamlit as st
from agent.loop import run_agent

st.set_page_config(
    page_title="DealFlow AI",
    page_icon="🚀",
    layout="wide"
)

st.markdown("""
    <style>
        .main-title { font-size: 2.8rem; font-weight: 700; color: #1A56DB; margin-bottom: 0; }
        .sub-title { font-size: 1.1rem; color: #6B7280; margin-bottom: 2rem; }
        .section-label { font-size: 0.85rem; font-weight: 600; color: #6B7280; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.5rem; }
        .email-box { background: #F9FAFB; border: 1px solid #E5E7EB; border-radius: 10px; padding: 1.5rem; font-family: monospace; font-size: 0.9rem; line-height: 1.7; white-space: pre-wrap; }
        .research-box { background: #EFF6FF; border: 1px solid #BFDBFE; border-radius: 10px; padding: 1.5rem; font-size: 0.9rem; line-height: 1.7; }
        .stat-box { background: #F0FDF4; border: 1px solid #BBF7D0; border-radius: 10px; padding: 1rem; text-align: center; }
        .stat-num { font-size: 1.8rem; font-weight: 700; color: #16A34A; }
        .stat-label { font-size: 0.8rem; color: #6B7280; }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">🚀 DealFlow AI</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Autonomous B2B Lead Research & Outreach Agent</div>', unsafe_allow_html=True)

with st.form("lead_form"):
    col1, col2 = st.columns(2)
    with col1:
        company = st.text_input(
            "Target Company",
            placeholder="e.g. Notion, Stripe, Figma",
            help="The company you want to research and reach out to"
        )
    with col2:
        product = st.text_input(
            "Your Product / Service",
            placeholder="e.g. AI-powered sales analytics platform",
            help="What you're selling — used to tailor the outreach angle"
        )
    submitted = st.form_submit_button("🔍 Research & Draft Email", use_container_width=True, type="primary")

if submitted:
    if not company or not product:
        st.warning("Please fill in both fields.")
    else:
        with st.spinner(f"Agent is researching {company}... this takes ~20–30 seconds"):
            result = run_agent(company, product)

        if "error" in result:
            st.error(f"Something went wrong: {result['error']}")
        else:
            st.success(f"✅ Research complete for **{company}**")

            col_left, col_right = st.columns([1, 1])

            with col_left:
                st.markdown('<div class="section-label">📊 Research Summary</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="research-box">{result["research_summary"]}</div>', unsafe_allow_html=True)

            with col_right:
                st.markdown('<div class="section-label">✉️ Generated Email Draft</div>', unsafe_allow_html=True)
                email_text = f"Subject: {result['email_subject']}\n\n{result['email_body']}"
                st.markdown(f'<div class="email-box">{email_text}</div>', unsafe_allow_html=True)
                st.download_button(
                    "📥 Download Email Draft",
                    data=email_text,
                    file_name=f"outreach_{company.lower().replace(' ', '_')}.txt",
                    mime="text/plain",
                    use_container_width=True
                )

            st.divider()
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown('<div class="stat-box"><div class="stat-num">&lt;30s</div><div class="stat-label">Research time</div></div>', unsafe_allow_html=True)
            with c2:
                st.markdown('<div class="stat-box"><div class="stat-num">3–6</div><div class="stat-label">Web searches run</div></div>', unsafe_allow_html=True)
            with c3:
                st.markdown('<div class="stat-box"><div class="stat-num">1</div><div class="stat-label">Email ready to send</div></div>', unsafe_allow_html=True)

st.divider()
st.markdown(
    "<center><small style='color:#9CA3AF'>DealFlow AI · Built with Claude API + Streamlit · "
    "AI Agents Intensive Capstone · Agents for Business Track</small></center>",
    unsafe_allow_html=True
)
