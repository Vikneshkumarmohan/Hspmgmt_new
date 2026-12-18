
import json
import sys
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
# SESSION STATE
# ==================================================

DEFAULT_SESSION_VALUES = {
    "agent1_result": None,
    "agent1_package": None,
    "agent2_result": None,
    "agent2_error": None,
    "agent3_result": None,
    "agent3_error": None,
    "uploaded_filename": None,
}

for key, value in DEFAULT_SESSION_VALUES.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==================================================
# LIGHT THEME STYLING
# ==================================================

st.markdown("""
<style>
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

    h1, h2, h3, h4 {
        color: #173B70 !important;
    }

    .metric-card {
        background-color: #FFFFFF;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        min-height: 100px;
    }

    .metric-value {
        font-size: 25px;
        font-weight: 750;
        color: #2563EB;
        overflow-wrap: anywhere;
    }

    .metric-label {
        font-size: 13px;
        color: #64748B;
        margin-top: 5px;
    }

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

    [data-testid="stFileUploader"] {
        background-color: #FFFFFF;
        border: 1px dashed #94A3B8;
        border-radius: 10px;
        padding: 15px;
    }

    .stTextInput input {
        background-color: #FFFFFF;
        color: #1E293B;
        border-radius: 7px;
        border: 1px solid #CBD5E1;
    }

    [data-testid="stExpander"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 9px;
    }

    hr {
        border-color: #E2E8F0;
    }

    .footer {
        color: #94A3B8;
        text-align: center;
        font-size: 12px;
    }
</style>
""", unsafe_allow_html=True)


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def render_metric(label, value):
    """Render a dashboard metric card."""

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-value">{value}</div>
            <div class="metric-label">{label}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def save_uploaded_file(uploaded_file, folder, filename=None):
    """Save an uploaded file and return its path."""

    folder_path = BASE_DIR / folder
    folder_path.mkdir(parents=True, exist_ok=True)

    safe_filename = Path(
        filename or uploaded_file.name
    ).name

    file_path = folder_path / safe_filename
    file_path.write_bytes(uploaded_file.getvalue())

    return file_path


def load_json_upload(uploaded_file, folder, filename):
    """Save and load an uploaded JSON file."""

    file_path = save_uploaded_file(
        uploaded_file,
        folder,
        filename
    )

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("The uploaded JSON must contain an object.")

    return file_path, data


def get_paragraph_text(paragraph):
    return (
        paragraph.get("text")
        or paragraph.get("content")
        or paragraph.get("paragraph_text")
        or ""
    )


def get_paragraph_id(paragraph):
    return (
        paragraph.get("paragraph_id")
        or paragraph.get("id")
        or "Unknown"
    )


def get_change_list(comparison):
    """Support the expected Agent 2 output structure."""

    changes = comparison.get("changes", [])

    if isinstance(changes, list):
        return changes

    return []


def get_obligations(change):
    obligations = change.get("obligations", [])

    if isinstance(obligations, list):
        return obligations

    return []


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

    if st.session_state.get("agent1_result"):
        st.success("🟢 Agent 1 - Document Ingestion")
    else:
        st.markdown("⚪ Agent 1 - Document Ingestion")

    if st.session_state.get("agent2_result"):
        st.success("🟢 Agent 2 - Regulatory Comparison")
    else:
        st.markdown("⚪ Agent 2 - Regulatory Comparison")

    if st.session_state.get("agent3_result"):
        st.success("🟢 Agent 3 - Control Impact Mapping")
    else:
        st.markdown("⚪ Agent 3 - Control Impact Mapping")

    st.divider()

    st.markdown("### Agent Status")

    if st.session_state.get("agent1_result"):
        st.success("Agent 1: Completed")
    else:
        st.info("Agent 1: Waiting for document")

    if st.session_state.get("agent2_result"):
        st.success("Agent 2: Completed")
    else:
        st.info("Agent 2: Waiting for source packages")

    if st.session_state.get("agent3_result"):
        st.success("Agent 3: Completed")
    elif st.session_state.get("agent2_result"):
        st.info("Agent 3: Ready to run")
    else:
        st.info("Agent 3: Waiting for Agent 2")


# ==================================================
# AGENT 1 - DOCUMENT INGESTION
# ==================================================

st.markdown("## 📄 Agent 1 - Regulatory Document Ingestion")

st.write(
    "Upload an RBI regulatory notification or circular "
    "to extract document metadata and paragraph-level content."
)

uploaded_file = st.file_uploader(
    "Upload Regulatory PDF",
    type=["pdf"],
    help="Select an RBI regulatory PDF document.",
    key="agent1_pdf_uploader"
)

if uploaded_file:

    file_bytes = uploaded_file.getvalue()

    col1, col2 = st.columns([3, 1])

    with col1:
        st.info(f"📄 {uploaded_file.name}")

    with col2:
        st.caption(f"Size: {len(file_bytes) / 1024:.2f} KB")

    if st.button(
        "🚀 Run Agent 1 Extraction",
        use_container_width=True,
        key="run_agent1"
    ):

        try:
            pdf_path = save_uploaded_file(
                uploaded_file,
                "data/uploads"
            )

            # Reset previous Agent 1 output.
            st.session_state["agent1_result"] = None
            st.session_state["agent1_package"] = None

            from main import extract_document

            with st.spinner(
                "Agent 1 is processing the regulatory document..."
            ):
                result = extract_document(str(pdf_path))

            st.session_state["agent1_result"] = result
            st.session_state["uploaded_filename"] = uploaded_file.name

            st.success("Agent 1 extraction completed!")

        except Exception as e:

            st.error(f"Agent 1 execution failed: {str(e)}")

            with st.expander("View technical error details"):
                st.code(traceback.format_exc())


# ==================================================
# AGENT 1 - DISPLAY EXTRACTION RESULTS
# ==================================================

result = st.session_state.get("agent1_result")

if result:

    st.divider()
    st.markdown("### 📊 Agent 1 - Extraction Results")

    try:

        if isinstance(result, (str, Path)):

            result_path = Path(result)

            if not result_path.exists():
                raise FileNotFoundError(
                    f"Agent 1 output file not found: {result_path}"
                )

            with open(
                result_path,
                "r",
                encoding="utf-8"
            ) as file:
                package = json.load(file)

        elif isinstance(result, dict):
            package = result

        else:
            raise ValueError(
                "Unsupported output returned by Agent 1."
            )

        st.session_state["agent1_package"] = package

    except Exception as e:

        st.error(f"Unable to read Agent 1 output: {str(e)}")
        package = None

    if package:

        metadata = package.get("metadata", {})
        paragraphs = package.get("paragraphs", [])
        warnings = package.get("warnings", [])

        validation = package.get(
            "validation",
            package.get("validation_results", {})
        )

        total_pages = package.get("total_pages", 0)

        total_paragraphs = package.get(
            "paragraph_count",
            len(paragraphs)
        )

        # --------------------------------------------------
        # AGENT 1 METRICS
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
                st.write(metadata.get(key, "Not available"))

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
                disabled=True,
                key="agent1_source_id"
            )

            st.text_input(
                "Version ID",
                value=str(package.get("version_id", "")),
                disabled=True,
                key="agent1_version_id"
            )

        with source_col2:

            st.text_input(
                "Content Hash",
                value=str(package.get("content_hash", "")),
                disabled=True,
                key="agent1_content_hash"
            )

            st.text_input(
                "Retrieval Timestamp",
                value=str(package.get("retrieval_timestamp", "")),
                disabled=True,
                key="agent1_timestamp"
            )

        st.divider()

        # --------------------------------------------------
        # PARAGRAPH VIEWER
        # --------------------------------------------------

        st.markdown("### 📑 Extracted Paragraphs")

        if paragraphs:

            search_text = st.text_input(
                "Search extracted paragraphs",
                placeholder="Search keywords...",
                key="agent1_paragraph_search"
            )

            filtered_paragraphs = [
                paragraph
                for paragraph in paragraphs
                if search_text.lower() in get_paragraph_text(
                    paragraph
                ).lower()
            ]

            st.caption(
                f"Showing {len(filtered_paragraphs)} "
                f"of {len(paragraphs)} paragraphs"
            )

            for paragraph in filtered_paragraphs:

                paragraph_id = get_paragraph_id(paragraph)

                page_number = paragraph.get(
                    "page_number",
                    paragraph.get("page", "N/A")
                )

                with st.expander(
                    f"{paragraph_id} | Page {page_number}"
                ):

                    st.write(get_paragraph_text(paragraph))

                    st.caption(f"Paragraph ID: {paragraph_id}")

        else:
            st.warning("No paragraph records found.")

        st.divider()

        # --------------------------------------------------
        # VALIDATION
        # --------------------------------------------------

        st.markdown("### ✅ Agent 1 Validation Results")

        validation_status = package.get(
            "validation_status",
            "Not available"
        )

        if validation_status in [
            "PASSED",
            "STRUCTURAL_VALIDATION_PASSED"
        ]:
            st.success(f"Validation Status: {validation_status}")
        else:
            st.warning(f"Validation Status: {validation_status}")

        if warnings:
            for warning in warnings:
                st.warning(str(warning))
        else:
            st.success("No warnings reported.")

        if package.get("validation_scope"):
            st.caption(package["validation_scope"])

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
            use_container_width=True,
            key="download_agent1_json"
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
# AGENT 2 - REGULATORY COMPARISON
# ==================================================

st.divider()

st.markdown("## 🔍 Agent 2 - Regulatory Comparison")

st.write(
    "Upload the old and new Agent 1 source packages. "
    "Agent 2 compares paragraph versions and extracts "
    "candidate obligations from added or modified content."
)

st.info(
    "Agent 2 processes source packages generated by Agent 1. "
    "Upload both versions of the same regulatory instrument."
)

# --------------------------------------------------
# OLD AND NEW SOURCE PACKAGE UPLOADERS
# --------------------------------------------------

old_col, new_col = st.columns(2)

with old_col:

    old_uploaded_file = st.file_uploader(
        "Upload OLD source_package.json",
        type=["json"],
        key="agent2_old_uploader"
    )

with new_col:

    new_uploaded_file = st.file_uploader(
        "Upload NEW source_package.json",
        type=["json"],
        key="agent2_new_uploader"
    )


if old_uploaded_file and new_uploaded_file:

    st.success("Both source packages uploaded.")

    if st.button(
        "🚀 Run Agent 2 Regulatory Comparison",
        use_container_width=True,
        key="run_agent2"
    ):

        try:

            # Save and load both JSON packages.
            old_path, old_package = load_json_upload(
                old_uploaded_file,
                "data/agent2_inputs",
                "old_source_package.json"
            )

            new_path, new_package = load_json_upload(
                new_uploaded_file,
                "data/agent2_inputs",
                "new_source_package.json"
            )

            # Basic input validation.
            if not isinstance(old_package.get("paragraphs"), list):
                raise ValueError(
                    "OLD source package does not contain a paragraphs list."
                )

            if not isinstance(new_package.get("paragraphs"), list):
                raise ValueError(
                    "NEW source package does not contain a paragraphs list."
                )

            old_source_id = old_package.get("source_id")
            new_source_id = new_package.get("source_id")

            if not old_source_id or not new_source_id:
                raise ValueError(
                    "Source ID is missing from one or both packages."
                )

            # Source IDs may differ when Agent 1 generated IDs from
            # different filenames. Confirm instrument identity using
            # document metadata and reviewer knowledge instead.
            st.info(
                f"Comparing OLD source {old_source_id} with "
                f"NEW source {new_source_id}. Verify both are versions "
                "of the same regulatory instrument."
            )

            # Clear previous result.
            st.session_state["agent2_result"] = None
            st.session_state["agent2_error"] = None

            # Import Agent 2.
            from agent2 import run_regulatory_comparison

            with st.spinner(
                "Agent 2 is comparing regulatory versions "
                "and extracting candidate obligations..."
            ):

                comparison_result = run_regulatory_comparison(
                    str(old_path),
                    str(new_path)
                )

            if not isinstance(comparison_result, dict):
                raise ValueError(
                    "Agent 2 did not return a comparison dictionary. "
                    "Check the return value of run_regulatory_comparison()."
                )

            st.session_state["agent2_result"] = comparison_result
            st.session_state["agent3_result"] = None
            st.session_state["agent3_error"] = None

            # Persist Agent 2 output so Agent 3 can consume it.
            comparison_output_path = BASE_DIR / "output" / "regulatory_comparison.json"
            comparison_output_path.parent.mkdir(parents=True, exist_ok=True)
            comparison_output_path.write_text(
                json.dumps(comparison_result, indent=2, ensure_ascii=False),
                encoding="utf-8"
            )

            st.success(
                "Agent 2 regulatory comparison completed!"
            )

        except Exception as e:

            st.session_state["agent2_error"] = str(e)

            st.error(
                f"Agent 2 execution failed: {str(e)}"
            )

            with st.expander("View technical error details"):
                st.code(traceback.format_exc())

elif old_uploaded_file or new_uploaded_file:

    st.warning(
        "Please upload both OLD and NEW source packages "
        "before running Agent 2."
    )


# ==================================================
# AGENT 2 - DISPLAY COMPARISON RESULTS
# ==================================================

comparison = st.session_state.get("agent2_result")

if comparison:

    st.divider()

    st.markdown("### 📊 Agent 2 - Comparison Results")

    summary = comparison.get("summary", {})

    # --------------------------------------------------
    # CHANGE COUNTS
    # --------------------------------------------------

    st.markdown("#### Paragraph Change Summary")

    # Agent 2 emits *_count fields in its summary.
    added_count = summary.get("added_count", 0)
    modified_count = summary.get("modified_count", 0)
    removed_count = summary.get("removed_count", 0)
    unchanged_count = summary.get("unchanged_count", 0)

    changes = get_change_list(comparison)

    all_obligations = []
    for change in changes:
        all_obligations.extend(get_obligations(change))

    obligation_count = summary.get(
        "extracted_obligation_count", len(all_obligations)
    )
    rejected_count = summary.get(
        "rejected_obligation_count",
        len(comparison.get("rejected_obligations", []))
    )

    col1, col2, col3, col4, col5, col6 = st.columns(6)

    with col1:
        render_metric("Added", added_count)

    with col2:
        render_metric("Modified", modified_count)

    with col3:
        render_metric("Removed", removed_count)

    with col4:
        render_metric("Unchanged", unchanged_count)

    with col5:
        render_metric("Obligations", obligation_count)

    with col6:
        render_metric("Rejected", rejected_count)

    st.divider()

    # --------------------------------------------------
    # SOURCE TRACEABILITY
    # --------------------------------------------------

    st.markdown("#### 🔐 Comparison Traceability")

    trace_col1, trace_col2 = st.columns(2)

    with trace_col1:

        st.text_input(
            "Comparison ID",
            value=str(comparison.get("comparison_id", "")),
            disabled=True,
            key="agent2_comparison_id"
        )

        st.text_input(
            "Source ID",
            value=str(comparison.get("source_id", "")),
            disabled=True,
            key="agent2_source_id"
        )

        st.text_input(
            "Old Version ID",
            value=str(comparison.get("old_version_id", "")),
            disabled=True,
            key="agent2_old_version"
        )

    with trace_col2:

        st.text_input(
            "New Version ID",
            value=str(comparison.get("new_version_id", "")),
            disabled=True,
            key="agent2_new_version"
        )

        st.text_input(
            "Comparison Timestamp",
            value=str(comparison.get("comparison_timestamp", "")),
            disabled=True,
            key="agent2_timestamp"
        )

        st.text_input(
            "Validation Status",
            value=str(comparison.get("validation_status", "N/A")),
            disabled=True,
            key="agent2_validation_status"
        )

    st.divider()

    # --------------------------------------------------
    # COMPARISON WARNING
    # --------------------------------------------------

    old_count = summary.get(
        "old_paragraph_count",
        summary.get("old_total_paragraphs")
    )

    new_count = summary.get(
        "new_paragraph_count",
        summary.get("new_total_paragraphs")
    )

    if old_count is not None and new_count is not None:

        if old_count > 0 and new_count < old_count * 0.5:

            st.warning(
                f"The old package contains {old_count} paragraphs, "
                f"while the new package contains {new_count}. "
                "This is a substantial difference. Verify that both "
                "PDFs are complete versions of the same instrument "
                "and were processed using consistent extraction settings. "
                "Unmatched old paragraphs are not automatically proof "
                "that regulatory requirements were repealed."
            )

    if comparison.get("warnings"):

        st.markdown("#### ⚠️ Comparison Warnings")

        for warning in comparison["warnings"]:
            st.warning(str(warning))

    # --------------------------------------------------
    # CHANGE FILTER
    # --------------------------------------------------

    st.divider()

    st.markdown("### 📑 Paragraph-Level Comparison")

    change_types = sorted({
        str(change.get("change_type", change.get("status", "UNKNOWN"))).upper()
        for change in changes
    })

    if not change_types:
        change_types = ["ADDED", "MODIFIED", "REMOVED", "UNCHANGED"]

    selected_change_type = st.selectbox(
        "Filter by change type",
        options=["ALL"] + change_types,
        key="agent2_change_filter"
    )

    filtered_changes = []

    for change in changes:

        current_type = str(
            change.get(
                "change_type",
                change.get("status", "UNKNOWN")
            )
        ).upper()

        if (
            selected_change_type == "ALL"
            or current_type == selected_change_type
        ):
            filtered_changes.append(change)

    st.caption(
        f"Showing {len(filtered_changes)} of {len(changes)} changes"
    )

    if filtered_changes:

        for index, change in enumerate(filtered_changes):

            change_type = str(
                change.get(
                    "change_type",
                    change.get("status", "UNKNOWN")
                )
            ).upper()

            old_ids = change.get("old_paragraph_ids", [])
            new_ids = change.get("new_paragraph_ids", [])
            old_paragraph_id = ", ".join(map(str, old_ids)) if old_ids else "N/A"
            new_paragraph_id = ", ".join(map(str, new_ids)) if new_ids else "N/A"

            significance = change.get(
                "significance",
                "Not available"
            )

            change_summary = change.get(
                "change_summary",
                change.get("summary", "No summary available.")
            )

            heading = (
                f"{change_type} | "
                f"OLD: {old_paragraph_id} | "
                f"NEW: {new_paragraph_id}"
            )

            with st.expander(heading):

                st.markdown(f"**Change type:** {change_type}")

                st.markdown(f"**Significance:** {significance}")

                st.markdown("**Change summary**")
                st.write(change_summary)

                # Similarity, if returned by Agent 2.
                similarity = change.get(
                    "similarity",
                    change.get("similarity_score")
                )

                if similarity is not None:
                    st.caption(f"Similarity score: {similarity}")

                old_pages = change.get("old_page_numbers", [])
                new_pages = change.get("new_page_numbers", [])
                old_page = ", ".join(map(str, old_pages)) if old_pages else "N/A"
                new_page = ", ".join(map(str, new_pages)) if new_pages else "N/A"

                old_text = (
                    change.get("old_text")
                    or change.get("old_paragraph_text")
                    or ""
                )

                new_text = (
                    change.get("new_text")
                    or change.get("new_paragraph_text")
                    or ""
                )

                old_text_col, new_text_col = st.columns(2)

                with old_text_col:

                    st.markdown("**OLD VERSION**")

                    st.caption(f"Page: {old_page}")

                    if old_text:
                        st.write(old_text)
                    else:
                        st.info("No old paragraph text.")

                with new_text_col:

                    st.markdown("**NEW VERSION**")

                    st.caption(f"Page: {new_page}")

                    if new_text:
                        st.write(new_text)
                    else:
                        st.info("No new paragraph text.")

                # --------------------------------------------------
                # OBLIGATIONS
                # --------------------------------------------------

                obligations = get_obligations(change)

                st.divider()

                st.markdown("**Extracted Candidate Obligations**")

                if obligations:

                    for obligation_index, obligation in enumerate(
                        obligations,
                        start=1
                    ):

                        st.markdown(
                            f"##### Obligation {obligation_index}"
                        )

                        st.write(
                            obligation.get(
                                "obligation_text",
                                "No obligation text available."
                            )
                        )

                        obligation_col1, obligation_col2 = st.columns(2)

                        with obligation_col1:

                            st.markdown("**Required Action**")

                            st.write(
                                obligation.get(
                                    "required_action",
                                    "Not specified"
                                )
                            )

                            st.markdown("**Responsible Entity**")

                            st.write(
                                obligation.get(
                                    "responsible_entity",
                                    "Not specified"
                                )
                            )

                            st.markdown("**Condition**")

                            st.write(
                                obligation.get(
                                    "condition",
                                    "Not specified"
                                )
                            )

                        with obligation_col2:

                            st.markdown("**Deadline**")

                            st.write(
                                obligation.get(
                                    "deadline",
                                    "Not specified"
                                )
                            )

                            st.markdown("**Confidence**")

                            st.write(
                                obligation.get(
                                    "confidence",
                                    "Not specified"
                                )
                            )

                            st.markdown("**Obligation ID**")

                            st.write(
                                obligation.get(
                                    "obligation_id",
                                    "Not available"
                                )
                            )

                        st.markdown("**Evidence Quote**")

                        st.info(
                            obligation.get(
                                "evidence_quote",
                                "No evidence quote returned."
                            )
                        )

                        st.markdown("**Source References**")

                        st.write(
                            obligation.get(
                                "source_paragraph_ids",
                                obligation.get(
                                    "source_paragraph_id",
                                    "Not available"
                                )
                            )
                        )

                        if obligation.get("uncertainty_reason"):

                            st.warning(
                                obligation["uncertainty_reason"]
                            )

                        st.caption(
                            "Reviewer decision: Pending human review"
                        )

                        if obligation_index < len(obligations):
                            st.divider()

                else:

                    st.caption(
                        "No candidate obligations extracted for this change."
                    )

    else:

        st.info("No changes found for the selected filter.")

    # --------------------------------------------------
    # REJECTED OBLIGATIONS
    # --------------------------------------------------

    rejected_obligations = comparison.get(
        "rejected_obligations",
        []
    )

    if rejected_obligations:

        st.divider()

        st.markdown("### ⚠️ Rejected Obligation Outputs")

        st.warning(
            "These model outputs did not pass the Agent 2 validation "
            "checks and are not included as accepted obligations."
        )

        with st.expander(
            f"View {len(rejected_obligations)} rejected outputs"
        ):
            st.json(rejected_obligations)

    # --------------------------------------------------
    # VALIDATION DETAILS
    # --------------------------------------------------

    st.divider()

    st.markdown("### ✅ Agent 2 Validation")

    validation_status = comparison.get(
        "validation_status",
        "Not available"
    )

    if validation_status == "PASSED":
        st.success(f"Validation Status: {validation_status}")

    elif validation_status == "PASSED_WITH_REJECTIONS":
        st.warning(f"Validation Status: {validation_status}")

    else:
        st.warning(f"Validation Status: {validation_status}")

    if comparison.get("validation_scope"):
        st.caption(comparison["validation_scope"])

    if comparison.get("validation_details"):

        with st.expander("View validation details"):
            st.json(comparison["validation_details"])

    # --------------------------------------------------
    # DOWNLOAD COMPARISON RESULT
    # --------------------------------------------------

    st.divider()

    st.markdown("### ⬇️ Export Regulatory Comparison")

    comparison_json = json.dumps(
        comparison,
        indent=4,
        ensure_ascii=False
    )

    st.download_button(
        label="Download Regulatory Comparison JSON",
        data=comparison_json,
        file_name="regulatory_comparison.json",
        mime="application/json",
        use_container_width=True,
        key="download_agent2_json"
    )

    st.success(
        "Agent 2 completed. Candidate obligations are available "
        "for human reviewer inspection."
    )



# ==================================================
# AGENT 3 - CONTROL IMPACT MAPPING
# ==================================================

st.divider()
st.markdown("## 🎯 Agent 3 - Control Impact Mapping")
st.write(
    "Map Agent 2 candidate obligations to the approved policy, control, "
    "product and owner catalogue. All mappings remain pending human review."
)

comparison_for_agent3 = st.session_state.get("agent2_result")

if comparison_for_agent3:
    obligation_total = sum(
        len(get_obligations(change))
        for change in get_change_list(comparison_for_agent3)
    )
    st.info(
        f"Agent 2 is available. Candidate obligations detected: {obligation_total}."
    )

    catalogue_candidates = [
        BASE_DIR / "data" / "control_catalogue.json",
        BASE_DIR / "control_catalogue.json",
    ]
    catalogue_path = next(
        (candidate for candidate in catalogue_candidates if candidate.exists()),
        None
    )

    if catalogue_path:
        st.caption(f"Control catalogue: {catalogue_path.relative_to(BASE_DIR)}")
    else:
        st.error(
            "Control catalogue not found. Expected "
            "data/control_catalogue.json or control_catalogue.json."
        )

    if st.button(
        "🚀 Run Agent 3 Control Impact Mapping",
        use_container_width=True,
        key="run_agent3",
        disabled=(catalogue_path is None or obligation_total == 0)
    ):
        try:
            st.session_state["agent3_result"] = None
            st.session_state["agent3_error"] = None

            comparison_output_path = BASE_DIR / "output" / "regulatory_comparison.json"
            comparison_output_path.parent.mkdir(parents=True, exist_ok=True)
            comparison_output_path.write_text(
                json.dumps(comparison_for_agent3, indent=2, ensure_ascii=False),
                encoding="utf-8"
            )

            from agent3 import run_agent3

            with st.spinner(
                "Agent 3 is analysing obligations and suggesting catalogue mappings..."
            ):
                mapping_result = run_agent3(
                    str(comparison_output_path),
                    str(catalogue_path)
                )

            if not isinstance(mapping_result, dict):
                raise ValueError("Agent 3 did not return a mapping result dictionary.")

            st.session_state["agent3_result"] = mapping_result
            st.success("Agent 3 control impact mapping completed!")

        except Exception as e:
            st.session_state["agent3_error"] = str(e)
            st.error(f"Agent 3 execution failed: {e}")
            with st.expander("View technical error details"):
                st.code(traceback.format_exc())

elif st.session_state.get("agent3_result") is None:
    st.warning("Complete Agent 2 first. Agent 3 uses its extracted obligations as input.")

if st.session_state.get("agent3_error"):
    st.error(st.session_state["agent3_error"])

mapping_result = st.session_state.get("agent3_result")

if mapping_result:
    st.divider()
    st.markdown("### 📊 Agent 3 - Mapping Results")

    map_col1, map_col2, map_col3, map_col4 = st.columns(4)
    with map_col1:
        render_metric("Obligations", mapping_result.get("input_obligation_count", 0))
    with map_col2:
        render_metric("Mappings", mapping_result.get("mapping_count", 0))
    with map_col3:
        render_metric("Validation", mapping_result.get("validation_status", "N/A"))
    with map_col4:
        render_metric("Catalogue Version", mapping_result.get("catalogue_version", "N/A"))

    st.markdown("#### Mapping Traceability")
    trace_col1, trace_col2 = st.columns(2)
    with trace_col1:
        st.text_input(
            "Agent 2 Comparison ID",
            value=str(mapping_result.get("comparison_id", "")),
            disabled=True,
            key="agent3_comparison_id"
        )
        st.text_input(
            "Source ID",
            value=str(mapping_result.get("source_id", "")),
            disabled=True,
            key="agent3_source_id"
        )
    with trace_col2:
        st.text_input(
            "Catalogue ID",
            value=str(mapping_result.get("catalogue_id", "")),
            disabled=True,
            key="agent3_catalogue_id"
        )
        st.text_input(
            "Generated At",
            value=str(mapping_result.get("generated_at", "")),
            disabled=True,
            key="agent3_generated_at"
        )

    if mapping_result.get("governance_note"):
        st.info(mapping_result["governance_note"])

    mappings = mapping_result.get("mappings", [])
    if mappings:
        st.markdown("#### Obligation-to-Control Mapping")
        impact_filter = st.selectbox(
            "Filter by impact level",
            options=["ALL", "High", "Medium", "Low", "Unclear"],
            key="agent3_impact_filter"
        )

        for idx, mapping in enumerate(mappings, start=1):
            impact = str(mapping.get("impact_level", "Unclear"))
            if impact_filter != "ALL" and impact.lower() != impact_filter.lower():
                continue

            obligation = mapping.get("obligation", {}) or {}
            obligation_id = mapping.get("obligation_id", "Unknown")
            heading = f"{idx}. {obligation_id} | Impact: {impact}"

            with st.expander(heading):
                st.markdown("**Candidate obligation**")
                st.write(
                    obligation.get("obligation_text", "Obligation text unavailable.")
                )

                st.markdown("**Required action**")
                st.write(obligation.get("required_action", "Not specified"))

                st.markdown("**Source evidence**")
                st.info(obligation.get("evidence_quote", "No evidence quote available."))

                st.caption(
                    "Source paragraph(s): "
                    + str(obligation.get("source_paragraph_ids", "Not available"))
                )

                st.divider()
                st.markdown("**Suggested catalogue links**")

                link_col1, link_col2 = st.columns(2)
                with link_col1:
                    st.markdown("**Controls**")
                    st.write(mapping.get("matched_control_ids", []) or "No control suggested")
                    st.markdown("**Policies**")
                    st.write(mapping.get("matched_policy_ids", []) or "No policy suggested")
                with link_col2:
                    st.markdown("**Products / Channels**")
                    st.write(mapping.get("matched_product_ids", []) or "No product suggested")
                    st.markdown("**Responsible owners**")
                    st.write(mapping.get("matched_owner_ids", []) or "No owner suggested")

                st.markdown("**Mapping rationale**")
                st.write(mapping.get("rationale", "No rationale provided."))

                st.markdown("**Recommended reviewer action**")
                st.write(mapping.get("recommended_review_action", "Human review required."))

                status_col1, status_col2 = st.columns(2)
                with status_col1:
                    st.caption(
                        f"Validation: {mapping.get('validation_status', 'Not available')}"
                    )
                with status_col2:
                    st.caption(
                        f"Review status: {mapping.get('review_status', 'PENDING_HUMAN_REVIEW')}"
                    )

                if mapping.get("rejected_catalogue_ids"):
                    st.warning(
                        "Unknown catalogue IDs rejected: "
                        + ", ".join(map(str, mapping["rejected_catalogue_ids"]))
                    )
                if mapping.get("uncertainty_reason"):
                    st.warning(mapping["uncertainty_reason"])

        st.divider()
        st.markdown("### ⬇️ Export Control Impact Mapping")
        mapping_json = json.dumps(mapping_result, indent=2, ensure_ascii=False)
        st.download_button(
            label="Download Control Impact Mapping JSON",
            data=mapping_json,
            file_name="control_impact_mapping.json",
            mime="application/json",
            use_container_width=True,
            key="download_agent3_json"
        )
    else:
        st.warning("Agent 3 returned no mappings.")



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
