"""Streamlit UI for the GTM content agent."""

from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from document import extract_text
from generate import generate_suite
from review import review_suite

load_dotenv()

EXAMPLE_PDF_PATH = Path(__file__).parent / "data" / "source_doc.pdf"
EXAMPLE_PROMPTS = [
    "our new AI analytics dashboard launching July 1st",
    "Lumen Insights Q3 Launch",
    "our annual user conference, Lumen Connect 2026",
]

CUSTOM_CSS = """
<style>
.stApp {
    background: linear-gradient(180deg, #E6F6F4 0%, #FFFFFF 280px);
}
h1 {
    background: linear-gradient(90deg, #0F9B8E, #14C9B6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 800;
}
.tagline {
    color: #0F9B8E;
    font-size: 1.05rem;
    font-weight: 600;
    margin-top: -8px;
}
h2, h3 {
    color: #0B2B2A;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    background-color: #E6F6F4;
    border-radius: 8px 8px 0 0;
    padding: 8px 16px;
}
.stTabs [aria-selected="true"] {
    background-color: #0F9B8E !important;
    color: white !important;
}
div[data-testid="stButton"] button[kind="primary"] {
    background-color: #0F9B8E;
    border: none;
}
div[data-testid="stButton"] button[kind="primary"]:hover {
    background-color: #0B7A70;
}
hr {
    border-color: #CFEEEA;
}
</style>
"""


def parse_sections(markdown_text: str) -> dict[str, str]:
    """Split a markdown string into sections keyed by their '## ' headers."""
    sections: dict[str, str] = {}
    title = None
    lines: list[str] = []
    for line in markdown_text.splitlines():
        if line.startswith("## "):
            if title is not None:
                sections[title] = "\n".join(lines).strip()
            title = line[3:].strip()
            lines = []
        else:
            lines.append(line)
    if title is not None:
        sections[title] = "\n".join(lines).strip()
    return sections


st.set_page_config(page_title="Go to Market Content Agent", layout="wide")
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
st.title("Go to Market Content Agent")
st.markdown('<p class="tagline">From idea to launch ready copy, instantly.</p>', unsafe_allow_html=True)
st.caption(
    "Give the agent something to work with: an uploaded document, a typed description, or "
    "both, and it will generate a go to market content suite grounded in it."
)

if "topic" not in st.session_state:
    st.session_state.topic = ""
if "_pending_topic" in st.session_state:
    st.session_state.topic = st.session_state.pop("_pending_topic")

upload_tab, topic_tab = st.tabs(["Upload a document", "Describe a topic"])

with upload_tab:
    st.markdown(
        "Upload a product or event brief (PDF, DOCX, MD, or TXT). Its text will be extracted "
        "and used to ground every generated claim, spec, date, and price."
    )
    uploaded_file = st.file_uploader(
        "Source document", type=["md", "txt", "pdf", "docx"], label_visibility="collapsed"
    )

with topic_tab:
    st.markdown(
        "Describe what you want to promote in your own words. Use this on its own, or "
        "alongside an uploaded document to point the agent at a specific topic within it."
    )
    st.text_input(
        "What do you want to promote",
        key="topic",
        placeholder="e.g. our new AI analytics dashboard launching July 1st",
        label_visibility="collapsed",
    )

topic = st.session_state.topic
st.divider()
st.markdown("Once you've provided a document, a topic, or both, generate the content suite.")
run = st.button(
    "Generate content suite", type="primary", disabled=not (uploaded_file or topic.strip())
)

if run:
    context = ""
    if uploaded_file:
        with st.spinner("Reading source document..."):
            context = extract_text(uploaded_file.getvalue(), uploaded_file.name)
        with st.expander("Source document text", expanded=False):
            st.markdown(context)

    with st.spinner("Generating draft content suite..."):
        suite = generate_suite(topic, context)

    with st.spinner("Running review/critique pass..."):
        final = review_suite(topic, context, suite)

    st.subheader("Target Audience & Tone")
    st.write(suite["audience_tone"])

    st.subheader("Reviewed Content Suite")
    sections = parse_sections(final)
    if sections:
        result_tabs = st.tabs(list(sections.keys()))
        for result_tab, content in zip(result_tabs, sections.values()):
            with result_tab:
                st.markdown(content)
    else:
        st.markdown(final)

    st.download_button(
        "Download as Markdown",
        data=(
            f"# GTM Content Suite: {topic}\n\n"
            f"## Target Audience & Tone\n{suite['audience_tone']}\n\n{final}\n"
        ),
        file_name="sample_suite.md",
        mime="text/markdown",
    )

st.divider()
st.subheader("Examples to try")
st.caption(
    "Not sure where to start? Download a sample source document to upload above, or click a "
    "prompt to drop it into the topic field."
)

example_col, prompt_col = st.columns(2)

with example_col:
    st.markdown("**Sample source document**")
    if EXAMPLE_PDF_PATH.exists():
        st.download_button(
            "Download example PDF",
            data=EXAMPLE_PDF_PATH.read_bytes(),
            file_name="source_doc.pdf",
            mime="application/pdf",
        )
        st.caption(
            "A fictional product & event calendar for 'Lumen Analytics'. Download it, then "
            "upload it in the tab above to test the full flow."
        )

with prompt_col:
    st.markdown("**Example prompts**")
    for prompt in EXAMPLE_PROMPTS:
        if st.button(prompt, key=f"example_{prompt}"):
            st.session_state["_pending_topic"] = prompt
            st.rerun()
