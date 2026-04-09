"""
Gemini-Powered Text Summarizer
================================
• Extractive  vs. Abstractive summarization
• Query-focused summarization
• Length control (Short / Medium / Long)
• NLP Quality Report (Coherence, Conciseness, Thematic Continuity)
• Compression Ratio metric
• PDF upload via PyPDF2
• python-dotenv for GEMINI_API_KEY
"""

import os
import re
import json
import streamlit as st
from dotenv import load_dotenv

# ── Load environment ──────────────────────────────────────────────────────────
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# ── Page config (must be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="AI Text Summarizer · Gemini",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════════════════════════
#  Global CSS
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ── Hero ─────────────────────────────────────────── */
.hero-wrap {
    padding: 2rem 0 1.2rem;
    text-align: center;
}
.hero-title {
    font-size: 2.8rem;
    font-weight: 800;
    background: linear-gradient(135deg, #a78bfa, #60a5fa, #34d399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.2;
    margin: 0;
}
.hero-badge {
    display: inline-block;
    margin-top: 0.6rem;
    padding: 4px 14px;
    background: rgba(167,139,250,0.15);
    border: 1px solid rgba(167,139,250,0.4);
    border-radius: 20px;
    color: #c4b5fd;
    font-size: 0.8rem;
    font-weight: 500;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}
.hero-sub {
    color: #94a3b8;
    font-size: 1rem;
    margin-top: 0.5rem;
}

/* ── Summary result card ──────────────────────────── */
.summary-card {
    background: linear-gradient(145deg, #0f172a, #1e1b4b);
    border: 1px solid rgba(167,139,250,0.25);
    border-left: 4px solid #a78bfa;
    border-radius: 14px;
    padding: 1.6rem 2rem;
    color: #e2e8f0;
    font-size: 1.05rem;
    line-height: 1.9;
    margin-top: 0.8rem;
    box-shadow: 0 8px 32px rgba(0,0,0,0.4);
}

/* ── Metric cards ─────────────────────────────────── */
.metric-row {
    display: flex;
    gap: 1rem;
    margin: 1rem 0;
}
.metric-card {
    flex: 1;
    background: linear-gradient(145deg, #1e293b, #0f172a);
    border: 1px solid rgba(96,165,250,0.2);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    text-align: center;
}
.metric-label {
    color: #64748b;
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}
.metric-value {
    color: #60a5fa;
    font-size: 1.8rem;
    font-weight: 700;
    margin-top: 4px;
}
.metric-sub {
    color: #94a3b8;
    font-size: 0.75rem;
    margin-top: 2px;
}

/* ── NLP quality score bars ───────────────────────── */
.score-row {
    display: flex;
    align-items: center;
    gap: 0.8rem;
    margin: 0.55rem 0;
}
.score-label {
    color: #cbd5e1;
    font-size: 0.88rem;
    font-weight: 500;
    width: 180px;
    flex-shrink: 0;
}
.score-bar-bg {
    flex: 1;
    height: 10px;
    background: rgba(255,255,255,0.08);
    border-radius: 99px;
    overflow: hidden;
}
.score-bar-fill {
    height: 100%;
    border-radius: 99px;
    background: linear-gradient(90deg, #a78bfa, #60a5fa);
    transition: width 0.6s ease;
}
.score-num {
    color: #a78bfa;
    font-size: 0.88rem;
    font-weight: 700;
    width: 32px;
    text-align: right;
}

/* ── Section divider text ─────────────────────────── */
.section-title {
    font-size: 1rem;
    font-weight: 700;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin: 1.5rem 0 0.5rem;
}

/* ── Sidebar tweaks ───────────────────────────────── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f172a 0%, #1e1b4b 100%);
}
[data-testid="stSidebar"] * {
    color: #e2e8f0 !important;
}

/* ── Button glow ──────────────────────────────────── */
div[data-testid="stButton"] > button[kind="primary"] {
    background: linear-gradient(135deg, #7c3aed, #2563eb);
    border: none;
    border-radius: 10px;
    font-weight: 600;
    font-size: 1rem;
    padding: 0.6rem 1.2rem;
    box-shadow: 0 4px 20px rgba(124,58,237,0.4);
    transition: all 0.2s ease;
}
div[data-testid="stButton"] > button[kind="primary"]:hover {
    box-shadow: 0 6px 28px rgba(124,58,237,0.6);
    transform: translateY(-1px);
}

/* ── Expander ─────────────────────────────────────── */
[data-testid="stExpander"] {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 10px;
}

/* ── Warning / error boxes ────────────────────────── */
.err-box {
    background: rgba(239,68,68,0.1);
    border: 1px solid rgba(239,68,68,0.4);
    border-radius: 10px;
    padding: 0.9rem 1.1rem;
    color: #fca5a5;
    font-size: 0.95rem;
}
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  Helper utilities
# ══════════════════════════════════════════════════════════════════════════════

def extract_pdf_text(file_obj) -> str:
    """
    Extract plain text from an uploaded PDF.
    Tries multiple backends in order of preference:
      PyPDF2 → pypdf → PyMuPDF (fitz) → raw-bytes heuristic
    """
    raw_bytes = file_obj.read()

    # ── Strategy 1: PyPDF2 ────────────────────────────────────────────────────
    try:
        import io
        import PyPDF2  # type: ignore
        reader = PyPDF2.PdfReader(io.BytesIO(raw_bytes))
        pages = [page.extract_text() or "" for page in reader.pages]
        text = "\n".join(pages).strip()
        if text:
            return text
    except ImportError:
        pass
    except Exception:
        pass

    # ── Strategy 2: pypdf (successor to PyPDF2) ───────────────────────────────
    try:
        import io
        from pypdf import PdfReader  # type: ignore
        reader = PdfReader(io.BytesIO(raw_bytes))
        pages = [page.extract_text() or "" for page in reader.pages]
        text = "\n".join(pages).strip()
        if text:
            return text
    except ImportError:
        pass
    except Exception:
        pass

    # ── Strategy 3: PyMuPDF ───────────────────────────────────────────────────
    try:
        import fitz  # type: ignore
        doc = fitz.open(stream=raw_bytes, filetype="pdf")
        pages = [page.get_text() for page in doc]
        doc.close()
        text = "\n".join(pages).strip()
        if text:
            return text
    except ImportError:
        pass
    except Exception:
        pass

    # ── Strategy 4: Raw-bytes heuristic (pure Python, no deps) ───────────────
    # Extracts embedded text streams from PDF binary using regex.
    # Works for many text-layer PDFs, fails for scanned/image PDFs.
    try:
        raw_str = raw_bytes.decode("latin-1", errors="replace")
        # Extract all BT...ET (Begin Text / End Text) blocks
        bt_blocks = re.findall(r"BT\s*(.*?)\s*ET", raw_str, re.DOTALL)
        tokens = []
        for block in bt_blocks:
            # Grab Tj / TJ string operands
            tj = re.findall(r"\(((?:[^()\\]|\\.)*)\)\s*Tj", block)
            tj_arr = re.findall(r"\[(.*?)\]\s*TJ", block, re.DOTALL)
            for t in tj:
                tokens.append(t.replace("\\n", "\n").replace("\\r", " "))
            for arr in tj_arr:
                sub = re.findall(r"\(((?:[^()\\]|\\.)*)\)", arr)
                tokens.extend(s.replace("\\n", "\n") for s in sub)
        text = " ".join(tokens).strip()
        # Clean up common PDF escapes
        text = re.sub(r"\\(\d{3})", lambda m: chr(int(m.group(1), 8)), text)
        if text:
            return text
    except Exception:
        pass

    return ""


def word_count(text: str) -> int:
    return len(text.split())


def compression_ratio(original: str, summary: str) -> float:
    """Return percentage reduction in word count."""
    orig = word_count(original)
    summ = word_count(summary)
    if orig == 0:
        return 0.0
    return round((1 - summ / orig) * 100, 1)


def parse_quality_scores(raw: str) -> dict:
    """
    Try to extract JSON quality scores from the model response.
    Fallback to regex if JSON block is not cleanly delimited.
    """
    # Attempt JSON block
    json_match = re.search(r"```json\s*(\{.*?\})\s*```", raw, re.DOTALL | re.IGNORECASE)
    if json_match:
        try:
            return json.loads(json_match.group(1))
        except json.JSONDecodeError:
            pass

    # Attempt bare JSON object
    json_match2 = re.search(r"\{[^{}]+\}", raw, re.DOTALL)
    if json_match2:
        try:
            return json.loads(json_match2.group())
        except json.JSONDecodeError:
            pass

    # Regex fallback
    scores = {}
    for key in ("coherence", "conciseness", "thematic_continuity"):
        m = re.search(rf'"{key}"\s*:\s*(\d+(?:\.\d+)?)', raw, re.IGNORECASE)
        if m:
            scores[key] = float(m.group(1))
    return scores


def build_system_prompt(method: str, length_label: str, focus_query: str) -> str:
    """Construct a rich, research-grade system prompt."""

    length_map = {
        "Short":  "1–3 concise sentences (≈ 60–100 words)",
        "Medium": "4–6 sentences (≈ 150–250 words)",
        "Long":   "7–12 sentences (≈ 300–500 words)",
    }
    length_instruction = length_map.get(length_label, length_map["Medium"])

    if method == "Extractive":
        method_instruction = (
            "Use the EXTRACTIVE summarization method: select and reproduce sentences "
            "verbatim or near-verbatim from the source document. Do NOT paraphrase or "
            "add external knowledge. Preserve the author's exact wording to maintain "
            "factual fidelity."
        )
    else:
        method_instruction = (
            "Use the ABSTRACTIVE summarization method: synthesize and rephrase the key "
            "ideas in novel, fluent sentences. Fuse related ideas, eliminate redundancy, "
            "and produce a coherent narrative — but stay strictly within the information "
            "present in the source document."
        )

    focus_instruction = ""
    if focus_query.strip():
        focus_instruction = (
            f"\n\nQUERY-FOCUSED SUMMARIZATION: The user has provided the following focus query — "
            f"'{focus_query.strip()}'. Prioritize sections of the document that are most relevant "
            f"to this query. The summary should address this query first and foremost."
        )

    return f"""You are a world-class NLP summarization engine. Your primary objectives are:

1. FACTUAL CONSISTENCY — You MUST NOT hallucinate. Every claim in the summary must be directly supported by the source document. Do not infer, extrapolate, or add background knowledge not present in the text.

2. SUMMARIZATION METHOD — {method_instruction}

3. LENGTH TARGET — Produce a summary of approximately: {length_instruction}.
{focus_instruction}

4. QUALITY SELF-ASSESSMENT — After the summary, append a JSON block (exactly as shown) with your honest self-assessment of the summary quality on a scale of 1–10:

```json
{{
  "coherence": <score>,
  "conciseness": <score>,
  "thematic_continuity": <score>,
  "rationale": "<one sentence explaining your scores>"
}}
```

DEFINITIONS:
- coherence: Logical flow and readability of the summary.
- conciseness: Absence of redundancy; every sentence adds value.
- thematic_continuity: The summary maintains the core themes of the original without topic drift.

CRITICAL RULES:
- Output the summary first, then the JSON block.
- Separate them with the marker: ---QUALITY_REPORT---
- Do not include any other text after the JSON block.
"""


def call_gemini(api_key: str, system_prompt: str, user_text: str) -> str:
    """Call Gemini 1.5 Flash via google-generativeai SDK."""
    try:
        import google.generativeai as genai  # type: ignore
    except ImportError:
        return "__ERROR__:google-generativeai is not installed. Run: `pip install google-generativeai`"

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(
            model_name="gemini-2.5-pro",
            system_instruction=system_prompt,
        )
        response = model.generate_content(
            f"Please summarize the following document:\n\n{user_text}"
        )
        return response.text
    except Exception as exc:
        return f"__ERROR__:{exc}"


def render_score_bar(label: str, score: float, max_score: float = 10.0):
    pct = min(max(score / max_score * 100, 0), 100)
    st.markdown(f"""
    <div class="score-row">
        <span class="score-label">{label}</span>
        <div class="score-bar-bg">
            <div class="score-bar-fill" style="width:{pct}%"></div>
        </div>
        <span class="score-num">{score:.1f}</span>
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  SESSION STATE INIT
# ══════════════════════════════════════════════════════════════════════════════
for key, default in {
    "raw_text": "",
    "summary_text": "",
    "quality_scores": {},
    "full_response": "",
    "last_orig_wc": 0,
    "last_summ_wc": 0,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# ══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR — Settings
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## ⚙️ Summarization Settings")
    st.divider()

    # API Key
    api_key_input = st.text_input(
        "🔑 Gemini API Key",
        value=GEMINI_API_KEY,
        type="password",
        help="Loaded from .env automatically. Override here if needed.",
        placeholder="AIza…"
    )
    effective_api_key = api_key_input.strip() or GEMINI_API_KEY.strip()

    st.divider()

    # Summarization method
    method = st.radio(
        "📋 Summarization Method",
        ["Abstractive", "Extractive"],
        help=(
            "**Abstractive**: Rewrites ideas in new sentences (like a human).\n\n"
            "**Extractive**: Pulls sentences verbatim from the source."
        ),
    )

    st.divider()

    # Length
    length_label = st.select_slider(
        "📏 Summary Length",
        options=["Short", "Medium", "Long"],
        value="Medium",
    )

    st.divider()

    # Focus query
    focus_query = st.text_input(
        "🔍 Focus Query (optional)",
        placeholder="e.g. What are the main risks?",
        help="If provided, the summary will prioritize content relevant to this question.",
    )

    st.divider()
    st.markdown(
        "<small style='color:#4b5563;'>Powered by **Google Gemini 1.5 Flash** · "
        "Built with Streamlit</small>",
        unsafe_allow_html=True,
    )


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN PAGE — Hero
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="hero-wrap">
    <p class="hero-title">✨ AI Text Summarizer</p>
    <div class="hero-badge">Powered by Gemini 1.5 Flash</div>
    <p class="hero-sub">
        Extractive · Abstractive · Query-Focused · NLP Quality Metrics
    </p>
</div>
""", unsafe_allow_html=True)

st.divider()

# ── API Key guard ─────────────────────────────────────────────────────────────
if not effective_api_key:
    st.markdown("""
    <div class="err-box">
    🔑 <strong>API Key Missing</strong> — Add your <code>GEMINI_API_KEY</code> to a
    <code>.env</code> file in this directory, or paste it directly in the sidebar.
    </div>
    """, unsafe_allow_html=True)
    st.stop()


# ══════════════════════════════════════════════════════════════════════════════
#  INPUT SECTION
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<p class="section-title">📥 Input Document</p>', unsafe_allow_html=True)

input_mode = st.radio(
    "Input method",
    ["✍️ Paste / Type Text", "📁 Upload PDF"],
    horizontal=True,
    label_visibility="collapsed",
)

if input_mode == "✍️ Paste / Type Text":
    user_text = st.text_area(
        "Enter your document text below:",
        height=280,
        placeholder="Paste a research paper, news article, legal document, or any long text…",
        key="text_input_area",
    )
    if user_text.strip():
        st.session_state.raw_text = user_text.strip()
    else:
        st.session_state.raw_text = ""

else:
    uploaded_file = st.file_uploader("Upload a PDF document", type=["pdf"], key="pdf_uploader")
    if uploaded_file:
        with st.spinner("📖 Extracting text from PDF…"):
            extracted = extract_pdf_text(uploaded_file)
        if extracted.strip():
            st.session_state.raw_text = extracted.strip()
            wc = word_count(extracted)
            st.success(f"✅ Extracted **{wc:,} words** from `{uploaded_file.name}`.")
            with st.expander("👁️ Preview extracted text"):
                st.text(extracted[:3000] + ("…" if len(extracted) > 3000 else ""))
        else:
            st.session_state.raw_text = ""
            st.error("❌ Could not extract readable text from this PDF. It may be scanned or image-based.")
    elif st.session_state.raw_text:
        st.info(f"📄 Using previously loaded text: **{word_count(st.session_state.raw_text):,} words**.")


# ══════════════════════════════════════════════════════════════════════════════
#  ACTION BUTTONS
# ══════════════════════════════════════════════════════════════════════════════
st.divider()
col_run, col_clear = st.columns([5, 1])

with col_run:
    run_btn = st.button(
        "🚀 Generate Summary",
        type="primary",
        use_container_width=True,
        disabled=(not st.session_state.raw_text),
    )

with col_clear:
    if st.button("🗑️ Clear", use_container_width=True):
        for k in ("raw_text", "summary_text", "quality_scores", "full_response",
                  "last_orig_wc", "last_summ_wc"):
            st.session_state[k] = {} if k == "quality_scores" else (0 if "wc" in k else "")
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  SUMMARIZATION LOGIC
# ══════════════════════════════════════════════════════════════════════════════
if run_btn:
    raw = st.session_state.raw_text
    if not raw:
        st.warning("⚠️ Please provide text or upload a PDF first.")
    elif word_count(raw) < 30:
        st.warning("⚠️ Document is too short for meaningful summarization (minimum ~30 words).")
    else:
        system_prompt = build_system_prompt(method, length_label, focus_query)

        with st.spinner(f"🔮 Generating {method.lower()} summary with Gemini…"):
            full_response = call_gemini(effective_api_key, system_prompt, raw)

        if full_response.startswith("__ERROR__:"):
            err_msg = full_response.replace("__ERROR__:", "")
            st.markdown(f'<div class="err-box">❌ <strong>API Error:</strong> {err_msg}</div>',
                        unsafe_allow_html=True)
        else:
            # Split on the quality report marker
            parts = full_response.split("---QUALITY_REPORT---", 1)
            summary_part = parts[0].strip()
            quality_part = parts[1].strip() if len(parts) > 1 else full_response

            # Parse quality scores
            scores = parse_quality_scores(quality_part)

            # Persist
            st.session_state.summary_text = summary_part
            st.session_state.quality_scores = scores
            st.session_state.full_response = full_response
            st.session_state.last_orig_wc = word_count(raw)
            st.session_state.last_summ_wc = word_count(summary_part)


# ══════════════════════════════════════════════════════════════════════════════
#  RESULTS
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.summary_text:
    summary = st.session_state.summary_text
    orig_wc = st.session_state.last_orig_wc
    summ_wc = st.session_state.last_summ_wc
    ratio   = compression_ratio(
        " " * orig_wc,   # dummy; we already have counts
        " " * summ_wc,
    )
    # Recalculate properly from stored counts
    ratio = round((1 - summ_wc / orig_wc) * 100, 1) if orig_wc else 0.0

    # ── Compression Metrics ───────────────────────────────────────────────────
    st.markdown('<p class="section-title">📊 Compression Metrics</p>', unsafe_allow_html=True)

    st.markdown(f"""
    <div class="metric-row">
        <div class="metric-card">
            <div class="metric-label">Original</div>
            <div class="metric-value">{orig_wc:,}</div>
            <div class="metric-sub">words</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">Summary</div>
            <div class="metric-value">{summ_wc:,}</div>
            <div class="metric-sub">words</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">Compression Ratio</div>
            <div class="metric-value" style="color:#34d399">{ratio:.1f}%</div>
            <div class="metric-sub">reduction in length</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">Method</div>
            <div class="metric-value" style="font-size:1.1rem;color:#a78bfa">
                {"✂️ Extract" if "Extractive" in (st.session_state.get("_method","")) else "🧠 Abstract"}
            </div>
            <div class="metric-sub">{method}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Summary Output ────────────────────────────────────────────────────────
    st.markdown('<p class="section-title">📝 Generated Summary</p>', unsafe_allow_html=True)
    st.markdown(f'<div class="summary-card">{summary}</div>', unsafe_allow_html=True)

    col_dl, col_copy = st.columns([3, 1])
    with col_dl:
        st.download_button(
            label="⬇️ Download Summary (.txt)",
            data=summary,
            file_name="gemini_summary.txt",
            mime="text/plain",
            use_container_width=True,
        )

    # ── NLP Quality Report ────────────────────────────────────────────────────
    st.markdown('<p class="section-title">🔬 NLP Quality Report</p>', unsafe_allow_html=True)

    scores = st.session_state.quality_scores
    with st.expander("📈 View Quality Assessment (Model Self-Evaluation)", expanded=True):
        if scores:
            coherence   = float(scores.get("coherence", 0))
            conciseness = float(scores.get("conciseness", 0))
            thematic    = float(scores.get("thematic_continuity", 0))
            rationale   = scores.get("rationale", "")

            render_score_bar("🔗 Coherence",            coherence)
            render_score_bar("✂️ Conciseness",          conciseness)
            render_score_bar("🧵 Thematic Continuity",  thematic)

            avg = round((coherence + conciseness + thematic) / 3, 1)
            st.markdown(f"""
            <div style="margin-top:1rem;padding:0.8rem 1rem;
                        background:rgba(167,139,250,0.08);
                        border-radius:8px;border:1px solid rgba(167,139,250,0.2);">
                <span style="color:#c4b5fd;font-weight:600;">Overall Score: {avg}/10</span>
                {"  ·  <span style='color:#94a3b8;font-size:0.9rem;'>" + rationale + "</span>" if rationale else ""}
            </div>
            """, unsafe_allow_html=True)

            # Definitions expander
            with st.expander("ℹ️ Metric Definitions"):
                st.markdown("""
| Metric | Definition |
|---|---|
| **Coherence** | Logical flow, sentence connectivity, and readability |
| **Conciseness** | Absence of filler — every sentence carries unique value |
| **Thematic Continuity** | The summary tracks the core themes without drifting off-topic |
                """)
        else:
            st.info("ℹ️ Quality scores could not be parsed from the model response. "
                    "See the raw response below.")
            with st.expander("Raw model response"):
                st.text(st.session_state.full_response[:2000])

    # ── Full raw response (debug) ─────────────────────────────────────────────
    with st.expander("🛠️ Raw Model Response (debug)"):
        st.text(st.session_state.full_response)
