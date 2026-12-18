
import json
import sys
import hashlib
import traceback
import streamlit as st

from pathlib import Path


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="RegulaTrace AI",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


# ==================================================
# LIGHT THEME STYLING
# ==================================================

st.markdown("""
<style>

    /* Main application background */

    .stApp {
        background-color: #F5F7FB;
        color: #1E293B;
    }

    [data-testid="stHeader"] {
        background-color: #FFFFFF;
    }

    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
    }

    [data-testid="stSidebar"] * {
        color: #334155;
    }

    /* Main title */

    .main-title {
        font-size: 34px;
        font-weight: 750;
        color: #173B70;
        letter-spacing: -0.8px;
    }

    .subtitle {
        color: #64748B;
        font-size: 15px;
        margin-top: 5px;
    }

    /* Section headings */

    h1, h2, h3, h4 {
        color: #173B70 !important;
    }

    /* Metric cards */

    .metric-card {
        background-color: #FFFFFF;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        min-height: 100px;
    }

    .metric-value {
        font-size: 27px;
        font-weight: 750;
        color: #2563EB;
    }

    .metric-label {
        font-size: 13px;
        color: #64748B;
        margin-top: 5px;
    }

    /* Buttons */

    div.stButton > button {
        background-color: #2563EB;
        color: #FFFFFF;
        border-radius: 8px;
        border: 1px solid #2563EB;
        padding: 10px 20px;
        font-weight: 600;
        transition: 0.2s ease;
    }

    div.stButton > button:hover {
        background-color: #1D4ED8;
        border-color: #1D4ED8;
        color: #FFFFFF;
    }

    /* Download button */

    div.stDownloadButton > button {
        background-color: #0F766E;
        color: #FFFFFF;
        border-radius: 8px;
        border: none;
        font-weight: 600;
    }

    div.stDownloadButton > button:hover {
        background-color: #115E59;
        color: #FFFFFF;
    }

    /* File uploader */

    [data-testid="stFileUploader"] {
        background-color: #FFFFFF;
        border: 1px dashed #94A3B8;
        border-radius: 10px;
        padding: 15px;
    }

    /* Input fields */

    .stTextInput input {
        background-color: #FFFFFF;
        color: #1E293B;
        border-radius: 7px;
        border: 1px solid #CBD5E1;
    }

    /* Expanders */

    [data-testid="stExpander"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 9px;
    }

    /* Divider */

    hr {
        border-color: #E2E8F0;
    }

    /* Footer */

    .footer {
        color: #94A3B8;
        text-align: center;
        font-size: 12px;
    }

</style>
""", unsafe_allow_html=True)


# ==================================================
# APPLICATION HEADER
# ==================================================

st.markdown(
    '<div class="main-title">🏦 RegulaTrace AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Regulatory Intelligence & Compliance Workbench'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.markdown("## 🏦 RegulaTrace AI")

    st.caption("AI-powered regulatory compliance")

    st.divider()

    st.markdown("### Agents")

    st.success("🟢 Agent 1 - Document Ingestion")

    st.markdown("⚪ Agent 2 - Regulatory Comparison")

    st.markdown("⚪ Agent 3 - Control Impact Mapping")

    st.divider()

    st.markdown("### Agent 1 Status")

    st.success("Ready")

    st.caption(
        "Upload and extract regulatory documents."
    )


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def render_metric(label, value):

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-value">{value}</div>
            <div class="metric-label">{label}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ==================================================
# DOCUMENT UPLOAD
# ==================================================

st.markdown("## 📄 Regulatory Document Ingestion")

st.write(
    "Upload an RBI regulatory notification or circular "
    "to extract document metadata and paragraph-level content."
)

uploaded_file = st.file_uploader(
    "Upload Regulatory PDF",
    type=["pdf"],
    help="Select an RBI regulatory PDF document."
)


if uploaded_file:

    file_bytes = uploaded_file.getvalue()

    st.markdown("### Selected Document")

    col1, col2 = st.columns([3, 1])

    with col1:
        st.info(f"📄 {uploaded_file.name}")

    with col2:
        st.caption(
            f"Size: {len(file_bytes) / 1024:.2f} KB"
        )

    st.divider()

    if st.button(
        "🚀 Run Agent 1 Extraction",
        use_container_width=True
    ):

        upload_dir = BASE_DIR / "data" / "uploads"

        upload_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        safe_filename = Path(uploaded_file.name).name

        pdf_path = upload_dir / safe_filename

        pdf_path.write_bytes(file_bytes)

        st.session_state["agent1_result"] = None

        try:

            # Import from the correct main.py

            from main import extract_document

            with st.spinner(
                "Agent 1 is processing the document..."
            ):

                result = extract_document(
                    str(pdf_path)
                )

                st.session_state["agent1_result"] = result

                st.session_state["uploaded_filename"] = safe_filename

            st.success("Agent 1 extraction completed!")

        except Exception as e:

            st.error(
                f"Agent 1 execution failed: {str(e)}"
            )

            with st.expander("View technical error details"):
                st.code(traceback.format_exc())


# ==================================================
# DISPLAY EXTRACTION RESULTS
# ==================================================

result = st.session_state.get("agent1_result")


if result:

    st.divider()

    st.markdown("## 📊 Extraction Results")

    # Support dictionary or JSON file path

    if isinstance(result, (str, Path)):

        result_path = Path(result)

        if not result_path.exists():

            st.error(
                "Agent 1 returned a path that does not exist."
            )

            st.stop()

        with open(
            result_path,
            "r",
            encoding="utf-8"
        ) as file:

            package = json.load(file)

    elif isinstance(result, dict):

        package = result

    else:

        st.error(
            "Unsupported output returned by Agent 1."
        )

        st.stop()

    metadata = package.get("metadata", {})

    paragraphs = package.get("paragraphs", [])

    validation = package.get(
        "validation",
        package.get("validation_results", {})
    )

    total_pages = package.get("total_pages", 0)

    total_paragraphs = package.get(
        "paragraph_count",
        len(paragraphs)
    )

    warnings = package.get("warnings", [])

    # --------------------------------------------------
    # METRICS
    # --------------------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        render_metric("Total Pages", total_pages)

    with col2:
        render_metric("Paragraphs", total_paragraphs)

    with col3:
        render_metric("Warnings", len(warnings))

    with col4:
        render_metric(
            "Validation",
            package.get("validation_status", "N/A")
        )

    st.divider()

    # --------------------------------------------------
    # DOCUMENT METADATA
    # --------------------------------------------------

    st.markdown("### 🏛️ Document Metadata")

    metadata_fields = [
        ("Title", "title"),
        ("Regulator", "regulator"),
        ("Document Type", "document_type"),
        ("Circular Reference", "circular_reference"),
        ("Publication Date", "publication_date"),
        ("Effective Date", "effective_date"),
        ("Issuing Department", "issuing_department")
    ]

    metadata_col1, metadata_col2 = st.columns(2)

    for index, (label, key) in enumerate(metadata_fields):

        target = (
            metadata_col1
            if index % 2 == 0
            else metadata_col2
        )

        with target:

            st.markdown(f"**{label}**")

            st.write(
                metadata.get(key, "Not available")
            )

    st.divider()

    # --------------------------------------------------
    # SOURCE TRACEABILITY
    # --------------------------------------------------

    st.markdown("### 🔐 Source Traceability")

    source_col1, source_col2 = st.columns(2)

    with source_col1:

        st.text_input(
            "Source ID",
            value=str(package.get("source_id", "")),
            disabled=True
        )

        st.text_input(
            "Version ID",
            value=str(package.get("version_id", "")),
            disabled=True
        )

    with source_col2:

        st.text_input(
            "Content Hash",
            value=str(package.get("content_hash", "")),
            disabled=True
        )

        st.text_input(
            "Retrieval Timestamp",
            value=str(package.get("retrieval_timestamp", "")),
            disabled=True
        )

    st.divider()

    # --------------------------------------------------
    # PARAGRAPH VIEWER
    # --------------------------------------------------

    st.markdown("### 📑 Extracted Paragraphs")

    if paragraphs:

        search_text = st.text_input(
            "Search extracted paragraphs",
            placeholder="Search keywords..."
        )

        filtered_paragraphs = [
            paragraph
            for paragraph in paragraphs
            if (
                not search_text
                or search_text.lower()
                in paragraph.get("text", "").lower()
            )
        ]

        st.caption(
            f"Showing {len(filtered_paragraphs)} "
            f"of {len(paragraphs)} paragraphs"
        )

        for paragraph in filtered_paragraphs:

            text = paragraph.get("text", "")

            paragraph_id = paragraph.get(
                "paragraph_id",
                paragraph.get("id", "Unknown")
            )

            page_number = paragraph.get(
                "page_number",
                "N/A"
            )

            with st.expander(
                f"{paragraph_id} | Page {page_number}"
            ):

                st.write(text)

                st.caption(
                    f"Paragraph ID: {paragraph_id}"
                )

    else:

        st.warning(
            "No paragraph records found in the output."
        )

    st.divider()

    # --------------------------------------------------
    # VALIDATION RESULTS
    # --------------------------------------------------

    st.markdown("### ✅ Validation Results")

    validation_status = package.get(
        "validation_status",
        "Not available"
    )

    if validation_status in [
        "PASSED",
        "STRUCTURAL_VALIDATION_PASSED"
    ]:

        st.success(
            f"Validation Status: {validation_status}"
        )

    else:

        st.warning(
            f"Validation Status: {validation_status}"
        )

    if warnings:

        for warning in warnings:
            st.warning(str(warning))

    else:

        st.success("No warnings reported.")

    if validation:

        with st.expander("View validation details"):
            st.json(validation)

    st.divider()

    # --------------------------------------------------
    # DOWNLOAD SOURCE PACKAGE
    # --------------------------------------------------

    st.markdown("### ⬇️ Export Source Package")

    json_data = json.dumps(
        package,
        indent=4,
        ensure_ascii=False
    )

    st.download_button(
        label="Download Source Package JSON",
        data=json_data,
        file_name="source_package.json",
        mime="application/json",
        use_container_width=True
    )

    st.success(
        "Agent 1 completed. The extracted source package "
        "is ready for reviewer inspection."
    )


else:

    st.info(
        "Upload a regulatory PDF and click "
        "'Run Agent 1 Extraction' to begin."
    )


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.markdown(
    """
    <div class="footer">
        RegulaTrace AI | Regulatory Intelligence Workbench
        | AI Fridays Hackathon 2026
    </div>
    """,
    unsafe_allow_html=True
)
