import streamlit as st
import os
import json
import logging
import altair as alt
import pandas as pd
from pathlib import Path
from pypdf import PdfReader

import sys
sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.config import (
    GEMINI_API_KEY, 
    OPENAI_API_KEY, 
    OPENROUTER_API_KEY,
    LLM_PROVIDER, 
    EMBEDDING_PROVIDER, 
    CONFIDENCE_THRESHOLD, 
    DATA_DIR
)
from src.ingestion import build_vector_store
from src.retrieval import get_vector_store, clear_vector_store_cache
from src.agent_graph import run_agent_workflow
from src.memory import ChatSession

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="CloudScale Support Hub",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
    
    /* Global styling */
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Gradient App Title */
    .title-gradient {
        background: linear-gradient(135deg, #6366f1 10%, #a855f7 50%, #ec4899 90%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
        font-size: 2.8rem;
        margin-bottom: 0.2rem;
    }
    .subtitle-text {
        color: #94a3b8;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    
    /* Metrics panel glassmorphism */
    .metric-card {
        background: rgba(30, 41, 59, 0.45);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 1.2rem;
        backdrop-filter: blur(10px);
        text-align: center;
        box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);
    }
    .metric-val {
        font-size: 1.8rem;
        font-weight: 700;
        color: #f8fafc;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #94a3b8;
        margin-top: 0.2rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Badges */
    .badge {
        padding: 0.25rem 0.6rem;
        border-radius: 50px;
        font-size: 0.8rem;
        font-weight: 600;
        display: inline-block;
        margin-right: 0.5rem;
    }
    .badge-tech { background-color: rgba(99, 102, 241, 0.2); color: #818cf8; border: 1px solid rgba(99, 102, 241, 0.4); }
    .badge-biz { background-color: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.4); }
    .badge-frustrated { background-color: rgba(239, 68, 68, 0.2); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.4); }
    
    .badge-pos { background-color: rgba(52, 211, 153, 0.2); color: #34d399; }
    .badge-neu { background-color: rgba(148, 163, 184, 0.2); color: #94a3b8; }
    .badge-neg { background-color: rgba(248, 113, 113, 0.2); color: #f87171; }

    /* Source Box styling */
    .source-box {
        background-color: rgba(15, 23, 42, 0.3);
        border-left: 3px solid #818cf8;
        padding: 0.6rem 0.8rem;
        margin-top: 0.5rem;
        border-radius: 0 8px 8px 0;
        font-size: 0.85rem;
    }
    
    /* Sidebar header styling */
    .sidebar-header {
        font-weight: 700;
        font-size: 1.2rem;
        color: #f8fafc;
        margin-top: 1.5rem;
        margin-bottom: 0.8rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        padding-bottom: 0.3rem;
    }
</style>
""", unsafe_allow_html=True)

if "session" not in st.session_state:
    st.session_state.session = ChatSession()

if "analytics_persona_history" not in st.session_state:
    st.session_state.analytics_persona_history = []
if "analytics_sentiment_history" not in st.session_state:
    st.session_state.analytics_sentiment_history = []
if "analytics_confidence_history" not in st.session_state:
    st.session_state.analytics_confidence_history = []

session: ChatSession = st.session_state.session

with st.sidebar:
    st.markdown('<div class="sidebar-header">🛠️ Tech Stack Status</div>', unsafe_allow_html=True)
    
    gemini_badge = "🟢 Configured" if GEMINI_API_KEY else "🔴 Missing"
    openai_badge = "🟢 Configured" if OPENAI_API_KEY else "🔴 Missing"
    
    st.write(f"**LLM Provider (Active):** `{LLM_PROVIDER.upper()}`")
    st.write(f"**Embeddings Type:** `{EMBEDDING_PROVIDER.upper()}`")
    st.write(f"**Gemini API Key:** {gemini_badge}")
    st.write(f"**OpenAI API Key:** {openai_badge}")
    
    vector_store_exists = get_vector_store() is not None
    if not vector_store_exists:
        # Check if credentials are present to auto-build vector database on startup
        has_keys = True
        if EMBEDDING_PROVIDER == "openrouter" and not OPENROUTER_API_KEY:
            has_keys = False
        elif EMBEDDING_PROVIDER == "openai" and not OPENAI_API_KEY:
            has_keys = False
        elif EMBEDDING_PROVIDER == "gemini" and not GEMINI_API_KEY:
            has_keys = False
        
        if has_keys:
            with st.spinner("Auto-initializing FAISS Vector Database..."):
                try:
                    if build_vector_store():
                        clear_vector_store_cache()
                        vector_store_exists = get_vector_store() is not None
                except Exception as e:
                    logger.error(f"Error auto-building FAISS database: {e}")

    db_badge = "🟢 Built & Loaded" if vector_store_exists else "🔴 Index Missing"
    st.write(f"**Vector Database:** {db_badge}")
    
    st.markdown('<div class="sidebar-header">🚨 Session Escalate State</div>', unsafe_allow_html=True)
    if session.is_escalated:
        st.error("🚨 TRANSFERRED TO HUMAN AGENT")
        st.markdown(f"**Reason:**\n*{session.escalation_reason}*")
        
        if st.button("✅ Solve & De-escalate Session", use_container_width=True):
            session.is_escalated = False
            session.consecutive_frustrated_turns = 0
            session.is_escalated = False
            st.success("Session reset to Bot agent!")
            st.rerun()
    else:
        st.success("✅ Connected to AI Agent")
        st.info(f"Escalates if retrieval confidence falls below `{CONFIDENCE_THRESHOLD}` or user is frustrated for `{session.consecutive_frustrated_turns}/2` turns.")

    if session.personas:
        st.markdown('<div class="sidebar-header">📈 Real-time Telemetry</div>', unsafe_allow_html=True)
        latest_persona = session.personas[-1]
        latest_sentiment = session.sentiments[-1]
        
        persona_class = "badge-tech" if latest_persona == "Technical Expert" else "badge-biz" if latest_persona == "Business Executive" else "badge-frustrated"
        sentiment_class = "badge-pos" if latest_sentiment == "Positive" else "badge-neu" if latest_sentiment == "Neutral" else "badge-neg"
        
        st.markdown(f"**Current Persona:** <span class='badge {persona_class}'>{latest_persona}</span>", unsafe_allow_html=True)
        st.markdown(f"**Sentiment:** <span class='badge {sentiment_class}'>{latest_sentiment}</span>", unsafe_allow_html=True)
        
        if session.retrieved_docs_history and session.retrieved_docs_history[-1]:
            max_conf = max(doc["confidence_score"] for doc in session.retrieved_docs_history[-1])
            st.write(f"**Retrieval Confidence:** `{max_conf:.2f}`")
            st.progress(float(max_conf))
            
    st.write("")
    if st.button("🔄 Clear Chat Session", type="primary", use_container_width=True):
        session.clear()
        st.session_state.analytics_persona_history = []
        st.session_state.analytics_sentiment_history = []
        st.session_state.analytics_confidence_history = []
        st.rerun()

st.markdown('<h1 class="title-gradient">CloudScale AI Customer Operations</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle-text">Persona-Adaptive Support Agent Orchestrated with LangGraph & RAG</p>', unsafe_allow_html=True)

tab_chat, tab_analytics, tab_kb = st.tabs([
    "💬 Support Workspace (Live)", 
    "📊 Agent Analytics & Telemetry", 
    "📚 Document Ingestion Center"
])

with tab_chat:
                                                        
    if not vector_store_exists:
        st.warning("⚠️ The FAISS Vector database is not initialized. Please go to the 'Document Ingestion Center' tab and build the index, or run ingestion first.")
        if st.button("⚡ Build FAISS Vector Database Now"):
            with st.spinner("Building index from documents..."):
                success = build_vector_store()
                if success:
                    clear_vector_store_cache()
                    st.success("FAISS Database generated successfully! Reloading...")
                    st.rerun()
    
    else:
                                                                                          
        if session.is_escalated:
            st.markdown("### 🚨 Human Handoff Ticket In Progress")
            st.json(session.handoff_summary)
            st.divider()

        message_idx = 0
        for turn in session.history:
            if turn["role"] == "user":
                with st.chat_message("user"):
                    st.write(turn["content"])
            else:
                with st.chat_message("assistant"):
                    st.write(turn["content"])
                    
                    meta_idx = message_idx // 2
                    if meta_idx < len(session.personas):
                        persona = session.personas[meta_idx]
                        sentiment = session.sentiments[meta_idx]
                        docs = session.retrieved_docs_history[meta_idx]
                        
                        p_badge = "badge-tech" if persona == "Technical Expert" else "badge-biz" if persona == "Business Executive" else "badge-frustrated"
                        s_badge = "badge-pos" if sentiment == "Positive" else "badge-neu" if sentiment == "Neutral" else "badge-neg"
                        
                        with st.expander("🔍 System Trace & Grounding Sources", expanded=False):
                            st.markdown(f"**Classification Output:** Persona: <span class='badge {p_badge}'>{persona}</span> | Sentiment: <span class='badge {s_badge}'>{sentiment}</span>", unsafe_allow_html=True)
                            
                            if docs:
                                st.write("**Retrieved Context Sources:**")
                                for doc in docs:
                                    page_lbl = f" (Page {doc['page_number']})" if doc.get("page_number") else ""
                                    st.markdown(
                                        f"<div class='source-box'>"
                                        f"<b>Doc:</b> {doc['source']} | <b>Section:</b> {doc['section']}{page_lbl} | <b>Match:</b> {doc['confidence_score']:.2f}<br/>"
                                        f"<i>\"{doc['content'][:150]}...\"</i>"
                                        f"</div>", 
                                        unsafe_allow_html=True
                                    )
                            else:
                                st.write("No documentation chunks retrieved (confidence score too low).")
                                
            message_idx += 1

        st.write("")
        user_input = st.chat_input(
            "Describe your issue (e.g. explain the API keys, billing refunds, custom SSL, 502 bad gateway)...",
            disabled=session.is_escalated
        )

        if user_input:
                                                             
            with st.chat_message("user"):
                st.write(user_input)
                
            with st.spinner("Agent routing & retrieving..."):
                result = run_agent_workflow(
                    query=user_input,
                    history=session.history,
                    consecutive_frustrated_turns=session.consecutive_frustrated_turns
                )
                
            persona = result["persona"]
            sentiment = result["sentiment"]
            is_escalated = result["is_escalated"]
            escalation_reason = result["escalation_reason"]
            retrieved_docs = result["retrieved_docs"]
            response = result["response"]
            handoff_summary = result["handoff_summary"]
            
            session.add_user_message(user_input)
            session.update_analysis(persona, sentiment, retrieved_docs)
            session.add_agent_message(response)
            
            st.session_state.analytics_persona_history.append(persona)
            st.session_state.analytics_sentiment_history.append(sentiment)
            
            max_c = max([d["confidence_score"] for d in retrieved_docs]) if retrieved_docs else 0.0
            st.session_state.analytics_confidence_history.append(max_c)

            if is_escalated:
                session.trigger_escalation(escalation_reason, handoff_summary)
                
            st.rerun()

with tab_analytics:
    st.markdown("### 📊 Agent Telemetry & Performance Dashboard")
    st.write("This dashboard displays real-time telemetry metrics and charts tracking user-agent interactions.")
    
    cols = st.columns(4)
    with cols[0]:
        total_turns = len(st.session_state.analytics_persona_history)
        st.markdown(
            f"<div class='metric-card'>"
            f"<div class='metric-val'>{total_turns}</div>"
            f"<div class='metric-label'>Total User Queries</div>"
            f"</div>",
            unsafe_allow_html=True
        )
    with cols[1]:
        active_persona = session.personas[-1] if session.personas else "None"
        p_color = "#818cf8" if active_persona == "Technical Expert" else "#34d399" if active_persona == "Business Executive" else "#f87171" if active_persona == "Frustrated User" else "#94a3b8"
        st.markdown(
            f"<div class='metric-card'>"
            f"<div class='metric-val' style='color:{p_color};'>{active_persona}</div>"
            f"<div class='metric-label'>Current Active Persona</div>"
            f"</div>",
            unsafe_allow_html=True
        )
    with cols[2]:
        escalated_val = "ESCALATED 🚨" if session.is_escalated else "Bot Handled ✅"
        e_color = "#f87171" if session.is_escalated else "#34d399"
        st.markdown(
            f"<div class='metric-card'>"
            f"<div class='metric-val' style='color:{e_color};'>{escalated_val}</div>"
            f"<div class='metric-label'>Escalation Ticket Status</div>"
            f"</div>",
            unsafe_allow_html=True
        )
    with cols[3]:
        avg_conf = sum(st.session_state.analytics_confidence_history) / max(1, len(st.session_state.analytics_confidence_history))
        st.markdown(
            f"<div class='metric-card'>"
            f"<div class='metric-val'>{avg_conf:.2f}</div>"
            f"<div class='metric-label'>Avg Retrieval Match Score</div>"
            f"</div>",
            unsafe_allow_html=True
        )
        
    st.write("")
    st.divider()
    
    if total_turns > 0:
        g_col1, g_col2 = st.columns(2)
        
        with g_col1:
            st.markdown("##### Persona Distribution")
            df_persona = pd.DataFrame({"Persona": st.session_state.analytics_persona_history})
            p_counts = df_persona["Persona"].value_counts().reset_index()
            p_counts.columns = ["Persona", "Count"]
            
            chart_persona = alt.Chart(p_counts).mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8).encode(
                x=alt.X("Persona:N", axis=alt.Axis(labelAngle=0)),
                y="Count:Q",
                color=alt.Color("Persona:N", scale=alt.Scale(
                    domain=["Technical Expert", "Business Executive", "Frustrated User"],
                    range=["#6366f1", "#10b981", "#ef4444"]
                ))
            ).properties(height=300)
            
            st.altair_chart(chart_persona, use_container_width=True)
            
        with g_col2:
            st.markdown("##### Sentiment & Confidence Timeline")
                                                                   
            sentiment_map = {"Positive": 1.0, "Neutral": 0.0, "Negative": -1.0}
            sent_nums = [sentiment_map.get(s, 0.0) for s in st.session_state.analytics_sentiment_history]
            
            df_timeline = pd.DataFrame({
                "Turn": list(range(1, total_turns + 1)),
                "Sentiment Value": sent_nums,
                "Confidence Score": st.session_state.analytics_confidence_history
            })
            
            chart_timeline = alt.Chart(df_timeline).mark_line(point=True).encode(
                x="Turn:O",
                y=alt.Y("Confidence Score:Q", scale=alt.Scale(domain=[0.0, 1.0])),
                tooltip=["Turn", "Confidence Score", "Sentiment Value"]
            ).properties(height=300)
            
            st.altair_chart(chart_timeline, use_container_width=True)
            
            st.write("*Note: Sentiment mapped as: Positive=1.0, Neutral=0.0, Negative=-1.0. Confidence tracks the top retrieval match index score (closer to 1.0 means higher grounding accuracy).*")
            
    else:
        st.info("Initiate a conversation to generate interactive analytics charts.")

with tab_kb:
    st.markdown("### 📚 Knowledge Base Ingestion Center")
    st.write("Below are the support documents stored under the `/data` folder used to generate the RAG vector index. You can view document contents or trigger database re-indexing.")
    
    if os.path.exists(DATA_DIR):
        files = [f for f in os.listdir(DATA_DIR) if f.endswith((".md", ".pdf"))]
    else:
        files = []
        
    st.write(f"**Found {len(files)} files in `{DATA_DIR}`:**")
    
    if files:
        selected_file = st.selectbox("Select document to inspect:", files)
        filepath = os.path.join(DATA_DIR, selected_file)
        
        st.write(f"**File Size:** `{os.path.getsize(filepath)} bytes`")
        
        if selected_file.endswith(".md"):
            with open(filepath, "r", encoding="utf-8") as f:
                md_content = f.read()
            st.markdown("---")
            st.markdown(md_content)
        elif selected_file.endswith(".pdf"):
            st.markdown("---")
            st.info("PDF document binary loaded. Below is the text content extracted from it:")
                                                                          
            reader = PdfReader(filepath)
            for i, page in enumerate(reader.pages):
                st.subheader(f"Page {i+1}")
                st.write(page.extract_text())
                st.divider()
    else:
        st.warning("No support articles found in data folder.")
        
    st.divider()
    
    st.markdown("##### ⚙️ Vector Index Operations")
    col_ops1, col_ops2 = st.columns([1, 2])
    with col_ops1:
        if st.button("⚡ Re-index Vector Database", use_container_width=True):
            with st.spinner("Extracting documents, chunking and building FAISS index..."):
                success = build_vector_store()
                if success:
                    clear_vector_store_cache()
                    st.success("Successfully rebuilt vector index!")
                    st.rerun()
                else:
                    st.error("Failed to build vector index. Check terminal logs.")
    with col_ops2:
        st.write("Clicking this button will read the files from the `/data` folder, split them into chunks, compute embeddings, and refresh the FAISS index storage file. Use this if you add or edit articles.")
