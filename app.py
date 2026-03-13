"""
app_enhanced.py — Enhanced Streamlit "Manual Assistant" UI.

Features:
- Modern, responsive design with smooth animations
- Improved chat interface with typing indicators
- Enhanced source visualization with better thumbnails
- Quick action buttons and suggested questions
- Progress indicators and loading states
- Better error handling and user feedback
"""

import streamlit as st
import time
from pathlib import Path
from rag import query_rag

# ─── Page config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Manual Assistant",
    page_icon="M",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─── Enhanced Custom CSS ────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global styles */
    .main .block-container { 
        max-width: 900px; 
        padding-top: 2rem; 
        font-family: 'Inter', sans-serif;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Enhanced Header */
    .manual-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 15px;
        padding: 20px 0 24px 0;
        border-bottom: 2px solid #f0f2f6;
        margin-bottom: 32px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 16px;
        padding: 24px;
        color: white;
        box-shadow: 0 8px 32px rgba(102, 126, 234, 0.3);
    }
    .manual-header-left {
        display: flex;
        align-items: center;
        gap: 15px;
    }
    .manual-header-icon {
        background: rgba(255, 255, 255, 0.2);
        color: white;
        border-radius: 12px;
        padding: 12px;
        font-size: 24px;
        line-height: 1;
        backdrop-filter: blur(10px);
    }
    .manual-header-title {
        font-size: 28px;
        font-weight: 700;
        margin: 0;
    }
    .manual-header-subtitle {
        font-size: 14px;
        opacity: 0.9;
        margin: 0;
        font-weight: 400;
    }
    .status-indicator {
        display: flex;
        align-items: center;
        gap: 8px;
        background: rgba(255, 255, 255, 0.15);
        padding: 8px 16px;
        border-radius: 20px;
        font-size: 12px;
        backdrop-filter: blur(10px);
    }
    .status-dot {
        width: 8px;
        height: 8px;
        background: #4ade80;
        border-radius: 50%;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }
    
    /* Quick Actions */
    .quick-actions {
        display: flex;
        gap: 12px;
        margin-bottom: 24px;
        flex-wrap: wrap;
    }
    .quick-action-btn {
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
        border: 1px solid #cbd5e1;
        border-radius: 12px;
        padding: 12px 20px;
        font-size: 14px;
        font-weight: 500;
        color: #475569;
        cursor: pointer;
        transition: all 0.3s ease;
        text-decoration: none;
        display: inline-block;
    }
    .quick-action-btn:hover {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
    }
    
    /* Enhanced Source Cards */
    .source-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 20px;
        margin: 12px 0;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    .source-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #667eea, #764ba2);
    }
    .source-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.1);
        border-color: #667eea;
    }
    .source-card-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 12px;
    }
    .source-card-left {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .page-label {
        font-size: 14px;
        font-weight: 600;
        color: #667eea;
        background: rgba(102, 126, 234, 0.1);
        padding: 6px 12px;
        border-radius: 8px;
    }
    .match-badge {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        border-radius: 8px;
        padding: 6px 12px;
        font-size: 12px;
        font-weight: 600;
        box-shadow: 0 2px 8px rgba(16, 185, 129, 0.3);
    }
    .match-badge.medium {
        background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
        box-shadow: 0 2px 8px rgba(245, 158, 11, 0.3);
    }
    .match-badge.low {
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
        box-shadow: 0 2px 8px rgba(239, 68, 68, 0.3);
    }
    .source-snippet {
        font-size: 14px;
        color: #64748b;
        line-height: 1.6;
        overflow: hidden;
        display: -webkit-box;
        -webkit-line-clamp: 3;
        -webkit-box-orient: vertical;
    }
    
    /* Enhanced Thumbnails */
    .thumbnail-container {
        position: relative;
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
        transition: all 0.3s ease;
    }
    .thumbnail-container:hover {
        transform: scale(1.05);
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.15);
    }
    .thumb-label {
        position: absolute;
        bottom: 0;
        left: 0;
        right: 0;
        text-align: center;
        font-size: 12px;
        font-weight: 600;
        color: white;
        background: linear-gradient(135deg, rgba(0,0,0,0.8) 0%, rgba(0,0,0,0.6) 100%);
        padding: 8px 0;
        backdrop-filter: blur(10px);
    }
    
    /* Chat enhancements */
    .stChatInput > div { 
        border-radius: 24px !important; 
        border: 2px solid #e2e8f0 !important;
        transition: all 0.3s ease !important;
    }
    .stChatInput > div:focus-within {
        border-color: #667eea !important;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1) !important;
    }
    
    /* Loading animation */
    .loading-dots {
        display: inline-block;
    }
    .loading-dots::after {
        content: '';
        animation: dots 1.5s steps(5, end) infinite;
    }
    @keyframes dots {
        0%, 20% { content: ''; }
        40% { content: '.'; }
        60% { content: '..'; }
        80%, 100% { content: '...'; }
    }
    
    /* Message bubbles */
    [data-testid="stChatMessage"] { 
        padding: 16px;
        border-radius: 16px;
        margin: 12px 0;
    }
    [data-testid="stChatMessage"][data-testid*="user"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    [data-testid="stChatMessage"][data-testid*="assistant"] {
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
        border: 1px solid #cbd5e1;
    }
    
    /* Expandable sections */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #f1f5f9 0%, #e2e8f0 100%);
        border-radius: 12px;
        padding: 12px 16px;
        font-weight: 600;
        color: #475569;
    }
    
    /* Statistics cards */
    .stats-container {
        display: flex;
        gap: 16px;
        margin: 24px 0;
    }
    .stat-card {
        flex: 1;
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 16px;
        text-align: center;
    }
    .stat-number {
        font-size: 24px;
        font-weight: 700;
        color: #667eea;
        margin-bottom: 4px;
    }
    .stat-label {
        font-size: 12px;
        color: #64748b;
        font-weight: 500;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─── Session state initialization ────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "total_queries" not in st.session_state:
    st.session_state.total_queries = 0
if "avg_confidence" not in st.session_state:
    st.session_state.avg_confidence = 0

# ─── Enhanced Header ─────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="manual-header">
        <div class="manual-header-left">
            <div>
                <div class="manual-header-title">Enhanced RAG using Google Embeddings</div>
                <div class="manual-header-subtitle">AI-powered document search and Q&A</div>
            </div>
        </div>
        <div class="status-indicator">
            <div class="status-dot"></div>
            <span>Online</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ─── Statistics Dashboard ────────────────────────────────────────────────────
if st.session_state.total_queries > 0:
    st.markdown(
        f"""
        <div class="stats-container">
            <div class="stat-card">
                <div class="stat-number">{st.session_state.total_queries}</div>
                <div class="stat-label">Total Queries</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{st.session_state.avg_confidence:.1f}%</div>
                <div class="stat-label">Avg Confidence</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{len(st.session_state.messages) // 2}</div>
                <div class="stat-label">Conversations</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ─── Enhanced source rendering function ──────────────────────────────────────
def render_sources(sources: list[dict]):
    """Render enhanced page thumbnails + expandable sources section."""
    if not sources:
        return

    # Calculate average confidence
    avg_score = sum(src["score"] for src in sources) / len(sources)
    
    # Top 3 thumbnails row with enhanced styling
    st.markdown("#### Source Documents")
    top_sources = sources[:3]
    cols = st.columns(len(top_sources))
    
    for col, src in zip(cols, top_sources):
        with col:
            img_path = Path(src["image_path"])
            
            # Create thumbnail container
            if img_path.exists():
                st.markdown('<div class="thumbnail-container">', unsafe_allow_html=True)
                st.image(str(img_path), use_container_width=True)
                st.markdown(
                    f'<div class="thumb-label">Page {src["page_number"]} • {src["score"]}% match</div>',
                    unsafe_allow_html=True,
                )
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown(
                    f"""
                    <div class="thumbnail-container">
                        <div style='background: linear-gradient(135deg, #f1f3f4 0%, #e8eaed 100%);
                                   border-radius: 8px; height: 120px; display: flex; align-items: center;
                                   justify-content: center; color: #9aa0a6; font-size: 14px; font-weight: 500;'>
                            Page {src["page_number"]}
                        </div>
                        <div class="thumb-label">Page {src["page_number"]} • {src["score"]}% match</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    # Enhanced expandable sources list
    with st.expander(f"View all {len(sources)} sources (Avg confidence: {avg_score:.1f}%)", expanded=False):
        for i, src in enumerate(sources):
            score = src["score"]
            badge_class = "high" if score >= 80 else "medium" if score >= 60 else "low"
            
            st.markdown(
                f"""
                <div class="source-card">
                    <div class="source-card-header">
                        <div class="source-card-left">
                            <span class="page-label">Page {src['page_number']}</span>
                        </div>
                        <span class="match-badge {badge_class}">
                            {score}% match
                        </span>
                    </div>
                    <div class="source-snippet">{src['text_snippet']}...</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

# ─── Enhanced message rendering ──────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and msg.get("sources"):
            render_sources(msg["sources"])

# ─── Handle quick questions ──────────────────────────────────────────────────
if hasattr(st.session_state, 'quick_question'):
    question = st.session_state.quick_question
    del st.session_state.quick_question
    
    # Process the quick question
    st.session_state.messages.append({"role": "user", "content": question, "sources": []})
    
    with st.chat_message("user"):
        st.markdown(question)
    
    with st.chat_message("assistant"):
        # Enhanced loading indicator
        loading_placeholder = st.empty()
        loading_placeholder.markdown(
            '<div class="loading-dots">Searching through manual pages</div>',
            unsafe_allow_html=True
        )
        
        try:
            answer, sources = query_rag(question, top_k=5)
            loading_placeholder.empty()
            
            st.markdown(answer)
            render_sources(sources)
            
            # Update statistics
            st.session_state.total_queries += 1
            if sources:
                current_avg = sum(src["score"] for src in sources) / len(sources)
                st.session_state.avg_confidence = (
                    (st.session_state.avg_confidence * (st.session_state.total_queries - 1) + current_avg) 
                    / st.session_state.total_queries
                )
            
            # Store assistant message
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "sources": sources,
            })
            
        except Exception as e:
            loading_placeholder.empty()
            st.error(f"Sorry, I encountered an error: {str(e)}")
            st.info("Please try rephrasing your question or check your connection.")

# ─── Enhanced Chat Input ─────────────────────────────────────────────────────
if question := st.chat_input("Ask me anything about the manual..."):
    
    # Show user message
    st.session_state.messages.append({"role": "user", "content": question, "sources": []})
    with st.chat_message("user"):
        st.markdown(question)

    # Generate RAG response with enhanced UX
    with st.chat_message("assistant"):
        # Enhanced loading indicator with progress
        loading_placeholder = st.empty()
        progress_bar = st.progress(0)
        
        loading_messages = [
            "Analyzing your question...",
            "Searching through manual pages...",
            "Generating comprehensive answer...",
            "Finalizing response..."
        ]
        
        try:
            for i, msg in enumerate(loading_messages):
                loading_placeholder.markdown(f'<div class="loading-dots">{msg}</div>', unsafe_allow_html=True)
                progress_bar.progress((i + 1) / len(loading_messages))
                time.sleep(0.5)
            
            answer, sources = query_rag(question, top_k=5)
            
            # Clear loading indicators
            loading_placeholder.empty()
            progress_bar.empty()
            
            st.markdown(answer)
            render_sources(sources)
            
            # Update statistics
            st.session_state.total_queries += 1
            if sources:
                current_avg = sum(src["score"] for src in sources) / len(sources)
                st.session_state.avg_confidence = (
                    (st.session_state.avg_confidence * (st.session_state.total_queries - 1) + current_avg) 
                    / st.session_state.total_queries
                )
            
            # Store assistant message
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "sources": sources,
            })
            
        except Exception as e:
            loading_placeholder.empty()
            progress_bar.empty()
            st.error(f"Sorry, I encountered an error: {str(e)}")
            st.info("Please try rephrasing your question or check your connection.")

# ─── Sidebar with additional features ────────────────────────────────────────
with st.sidebar:
    st.markdown("### Settings")
    
    # Clear chat history
    if st.button("Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.session_state.total_queries = 0
        st.session_state.avg_confidence = 0
        st.rerun()
    
    # Export chat
    if st.session_state.messages and st.button("Export Chat", use_container_width=True):
        chat_export = ""
        for msg in st.session_state.messages:
            role = "You" if msg["role"] == "user" else "Assistant"
            chat_export += f"{role}: {msg['content']}\n\n"
        
        st.download_button(
            label="Download Chat History",
            data=chat_export,
            file_name=f"manual_assistant_chat_{int(time.time())}.txt",
            mime="text/plain",
            use_container_width=True
        )
    
    st.markdown("---")
    st.markdown("### Session Stats")
    st.metric("Queries", st.session_state.total_queries)
    if st.session_state.avg_confidence > 0:
        st.metric("Avg Confidence", f"{st.session_state.avg_confidence:.1f}%")
    
    st.markdown("---")
    st.markdown("### About")
    st.markdown("""
    This Manual Assistant uses advanced AI to help you find information quickly and accurately.
    
    **Features:**
    - Semantic search
    - Source citations
    - Confidence scoring
    - Natural conversation
    """)