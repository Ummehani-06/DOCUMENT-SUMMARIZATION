import streamlit as st

from src.analysis import build_document_metrics, extract_keywords
from src.document_loader import (
    MAX_DOCUMENT_CHARACTER_TEXT,
    MAX_DOCUMENT_CHARACTERS,
    load_document,
)
from src.evaluation import evaluate_summary
from src.summarizer import SummarizationEngine

st.set_page_config(
    page_title="Document Intelligence",
    page_icon="D",
    layout="wide",
    initial_sidebar_state="expanded",
)

@st.cache_resource
def get_engine(model_name: str) -> SummarizationEngine:
    return SummarizationEngine(model_name=model_name)


st.sidebar.title("Document Intelligence")
st.sidebar.caption("Balanced summaries keep key points; detailed summaries retain more context.")

mode = st.sidebar.radio("Summary type", ["Balanced", "Detailed"])
model_name = st.sidebar.selectbox(
    "Transformer model",
    [
        "sshleifer/distilbart-cnn-12-6",
        "facebook/bart-large-cnn",
    ],
)
st.sidebar.divider()
st.sidebar.markdown("**Supported formats**  \nPDF, DOCX, TXT")

st.title("Document Summary Studio")
st.caption("Upload a document or paste text for a clear summary that keeps the key information.")

tab_upload, tab_paste = st.tabs(["Upload document", "Paste text"])

text = ""
document_name = "Pasted document"

with tab_upload:
    uploaded_file = st.file_uploader(
        "Choose a PDF, DOCX, or TXT file",
        type=["pdf", "docx", "txt"],
    )
    if uploaded_file is not None:
        document_name = uploaded_file.name
        try:
            text = load_document(uploaded_file.getvalue(), uploaded_file.name)
            st.success(f"Loaded {document_name}")
        except ValueError as exc:
            st.error(str(exc))

with tab_paste:
    pasted_text = st.text_area(
        "Document text",
        height=280,
        placeholder="Paste an article, report, transcript, or research document...",
    )
    if pasted_text:
        text = pasted_text
        document_name = "Pasted document"

if text:
    if len(text) > MAX_DOCUMENT_CHARACTERS:
        st.warning(
            f"Document truncated to the first {MAX_DOCUMENT_CHARACTER_TEXT} characters "
            "for efficient processing."
        )

    metrics = build_document_metrics(text)
    col1, col2, col3 = st.columns(3)
    col1.metric("Words", f"{metrics['words']:,}")
    col2.metric("Sentences", f"{metrics['sentences']:,}")
    col3.metric("Reading time", f"{metrics['reading_minutes']} min")

if st.button("Generate summary", type="primary", use_container_width=True):
    if not text.strip():
        st.error("Upload a document or paste text before generating a summary.")
    else:
        if len(text) > MAX_DOCUMENT_CHARACTERS:
            text = text[:MAX_DOCUMENT_CHARACTERS]
            st.warning(
                f"Document truncated to the first {MAX_DOCUMENT_CHARACTER_TEXT} characters "
                "for efficient processing."
            )

        with st.spinner("Analyzing and summarizing the document..."):
            engine = get_engine(model_name)
            summary = engine.summarize(text, detailed=(mode == "Detailed"))
            keywords = extract_keywords(text)
            evaluation = evaluate_summary(text, summary)

        st.subheader("Executive summary")
        st.write(summary)

        left, right = st.columns([2, 1])
        with left:
            st.subheader("Document insights")
            st.write(
                f"{evaluation['compression_ratio']:.1f}% of the original text "
                "was retained in the summary."
            )
        with right:
            st.subheader("Keywords")
            st.write(", ".join(keywords))

        st.download_button(
            "Download summary",
            data=summary,
            file_name=f"{document_name.rsplit('.', 1)[0]}-summary.txt",
            mime="text/plain",
        )
