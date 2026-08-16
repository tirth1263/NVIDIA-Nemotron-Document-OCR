import base64
import gc
import os
import uuid

import fitz  # PyMuPDF
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

st.set_page_config(
    page_title="Nemotron Document OCR",
    page_icon="📄",
    layout="wide",
)

NEBIUS_BASE_URL = "https://api.tokenfactory.nebius.com/v1"
MODEL_ID = "nvidia/Nemotron-Nano-V2-12b"

SYSTEM_PROMPT = (
    "You are a precise OCR and document-understanding assistant. "
    "Extract ALL text content from the provided document image accurately. "
    "Preserve the reading order and structure of the original document. "
    "Format structured information (invoices, receipts, forms, schedules, "
    "financial data) as clean Markdown tables. Use plain paragraphs for prose. "
    "Do not wrap the output in code blocks and do not invent headings that are "
    "not present in the document. Do not add commentary — return only the "
    "extracted content."
)

USER_PROMPT = (
    "Extract the full content of this document image. "
    "Return structured data as Markdown tables where appropriate."
)


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
if "id" not in st.session_state:
    st.session_state.id = uuid.uuid4()
    st.session_state.file_cache = {}
    st.session_state.results = []
    st.session_state.processed_file = None


def reset_chat():
    st.session_state.results = []
    st.session_state.processed_file = None
    gc.collect()


def get_configured_key() -> str | None:
    """Resolve the Nebius API key from Streamlit secrets or the environment."""
    try:
        key = st.secrets.get("NEBIUS_API_KEY", None)
    except Exception:
        key = None
    return key or os.getenv("NEBIUS_API_KEY") or None


def get_api_key() -> str | None:
    """Resolve the API key from secrets/env, falling back to the sidebar input."""
    return get_configured_key() or st.session_state.get("sidebar_api_key") or None


@st.cache_resource(show_spinner=False)
def get_client(api_key: str) -> OpenAI:
    return OpenAI(base_url=NEBIUS_BASE_URL, api_key=api_key)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def display_file_preview(file_bytes: bytes, file_name: str) -> None:
    """Render an inline preview of the uploaded PDF or image."""
    if file_name.lower().endswith(".pdf"):
        b64_pdf = base64.b64encode(file_bytes).decode("utf-8")
        pdf_display = (
            f'<iframe src="data:application/pdf;base64,{b64_pdf}" '
            'width="100%" height="420" type="application/pdf" '
            'style="border:1px solid #333;border-radius:8px;"></iframe>'
        )
        st.markdown(pdf_display, unsafe_allow_html=True)
    else:
        st.image(file_bytes, use_container_width=True)


def pdf_to_page_images(file_bytes: bytes) -> list[bytes]:
    """Convert each PDF page to a high-resolution PNG image."""
    images = []
    with fitz.open(stream=file_bytes, filetype="pdf") as doc:
        for page in doc:
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
            images.append(pix.tobytes("png"))
    return images


def ocr_image(client: OpenAI, image_bytes: bytes, mime: str = "image/png"):
    """Stream an OCR completion for a single image."""
    b64_image = base64.b64encode(image_bytes).decode("utf-8")
    return client.chat.completions.create(
        model=MODEL_ID,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": USER_PROMPT},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:{mime};base64,{b64_image}"},
                    },
                ],
            },
        ],
        temperature=0.0,
        max_tokens=4096,
        stream=True,
    )


def stream_to_placeholder(stream, placeholder) -> str:
    """Render a streaming completion into a placeholder and return full text."""
    full_text = ""
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            full_text += chunk.choices[0].delta.content
            placeholder.markdown(full_text + "▌")
    placeholder.markdown(full_text)
    return full_text


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("📄 Nemotron Document OCR")
    st.caption(
        "Powered by **NVIDIA Nemotron-Nano-V2-12b** via "
        "[Nebius Token Factory](https://dub.sh/nebius)"
    )

    if not get_configured_key():
        st.text_input(
            "Nebius API Key",
            type="password",
            key="sidebar_api_key",
            help="Get a free API key at https://dub.sh/nebius",
        )

    st.divider()

    uploaded_file = st.file_uploader(
        "Upload a PDF or image",
        type=["pdf", "jpg", "jpeg", "png"],
        help="PDFs are processed page by page.",
    )

    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
        st.success(f"Loaded **{uploaded_file.name}**")
        st.subheader("Preview")
        display_file_preview(file_bytes, uploaded_file.name)

    st.divider()
    st.button("🔄 Reset", on_click=reset_chat, use_container_width=True)


# ---------------------------------------------------------------------------
# Main area
# ---------------------------------------------------------------------------
st.title("NVIDIA Nemotron Document OCR")
st.markdown(
    "Upload a **PDF or image** in the sidebar and extract structured content "
    "with state-of-the-art vision-language OCR — tables included."
)

api_key = get_api_key()

if uploaded_file is None:
    st.info("👈 Upload a PDF, JPG, or PNG file in the sidebar to get started.")
elif not api_key:
    st.warning(
        "🔑 No Nebius API key found. Enter one in the sidebar, or set the "
        "`NEBIUS_API_KEY` environment variable / Streamlit secret. "
        "Get a free key at [Nebius Token Factory](https://dub.sh/nebius)."
    )
else:
    client = get_client(api_key)
    file_bytes = uploaded_file.getvalue()

    if st.button("🚀 Extract content", type="primary"):
        st.session_state.results = []
        try:
            if uploaded_file.name.lower().endswith(".pdf"):
                page_images = pdf_to_page_images(file_bytes)
                st.caption(f"Processing {len(page_images)} page(s)…")
                progress = st.progress(0.0)
                for i, img in enumerate(page_images, start=1):
                    st.subheader(f"Page {i}")
                    placeholder = st.empty()
                    with st.spinner(f"Running OCR on page {i}…"):
                        stream = ocr_image(client, img)
                        text = stream_to_placeholder(stream, placeholder)
                    st.session_state.results.append((f"Page {i}", text))
                    progress.progress(i / len(page_images))
                progress.empty()
            else:
                ext = uploaded_file.name.rsplit(".", 1)[-1].lower()
                mime = "image/jpeg" if ext in ("jpg", "jpeg") else "image/png"
                placeholder = st.empty()
                with st.spinner("Running OCR…"):
                    stream = ocr_image(client, file_bytes, mime=mime)
                    text = stream_to_placeholder(stream, placeholder)
                st.session_state.results.append(("Image", text))

            st.session_state.processed_file = uploaded_file.name
            st.toast("Extraction complete ✅")
        except Exception as exc:
            st.error(f"OCR failed: {exc}")

    # Re-render previous results after button reruns
    elif st.session_state.results and st.session_state.processed_file == uploaded_file.name:
        for label, text in st.session_state.results:
            st.subheader(label)
            st.markdown(text)

    if st.session_state.results and st.session_state.processed_file == uploaded_file.name:
        combined = "\n\n---\n\n".join(
            f"## {label}\n\n{text}" for label, text in st.session_state.results
        )
        st.download_button(
            "⬇️ Download extracted text (Markdown)",
            data=combined,
            file_name=f"{uploaded_file.name.rsplit('.', 1)[0]}_extracted.md",
            mime="text/markdown",
        )
