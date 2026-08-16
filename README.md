<div align="center">

# 📄 NVIDIA Nemotron Document OCR

### Turn any PDF or image into clean, structured Markdown — in seconds.

A fast OCR-based document & image processing app powered by **[Nebius Token Factory](https://dub.sh/nebius)** and **NVIDIA's Nemotron-Nano-V2-12b** vision-language model. Upload PDFs or images and watch structured content get extracted in real time with a sleek, interactive UI.

[![Live Demo](https://img.shields.io/badge/🚀_Live_Demo-Streamlit_Cloud-FF4B4B?style=for-the-badge)](https://nvidia-nemotron-document-ocr.streamlit.app)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

**[✨ Try the Live App →](https://nvidia-nemotron-document-ocr.streamlit.app)**

</div>

---

## 🌟 Why This Project?

Traditional OCR tools give you a wall of unformatted text. **Nemotron Document OCR** goes further — it *understands* your documents. Invoices become tables. Forms keep their structure. Multi-page PDFs are processed page by page with live streaming output, so you see results as they're generated, not after a long wait.

All of this runs on NVIDIA's **Nemotron-Nano-V2-12b**, a state-of-the-art vision-language model served through Nebius Token Factory's blazing-fast, OpenAI-compatible API.

## ✨ Features

| Feature | Description |
|---|---|
| 📤 **Upload PDFs or Images** | Drag & drop PDFs, JPGs, or PNGs straight into the sidebar |
| 🧠 **AI-Powered OCR** | `nvidia/Nemotron-Nano-V2-12b` — a 12B-parameter vision-language model |
| 📊 **Table-Style Extraction** | Structured info (invoices, receipts, forms) comes back as clean Markdown tables |
| 📚 **Multi-Page PDF Processing** | Each page is rendered at high resolution and processed in real time with a progress bar |
| ⚡ **Live Streaming Output** | Watch extracted text appear token by token as the model reads your document |
| 🔌 **OpenAI-Compatible API** | Built on the Nebius Chat Completions API via the official OpenAI Python client |
| 👀 **Inline File Preview** | See exactly what you uploaded — embedded PDF viewer or image preview |
| ⬇️ **One-Click Export** | Download all extracted content as a single Markdown file |
| 🔄 **One-Click Reset** | Clear results and state instantly |
| 🎨 **Streamlit UI** | Clean, responsive, zero-config web interface |

## 🏗️ Architecture

```mermaid
flowchart LR
    A[📄 PDF / Image Upload] --> B[Streamlit Frontend]
    B --> C{File Type?}
    C -- PDF --> D[PyMuPDF<br/>page → PNG]
    C -- Image --> E[Base64 Encode]
    D --> E
    E --> F[Nebius Token Factory API<br/>OpenAI-compatible client]
    F --> G[NVIDIA Nemotron-Nano-V2-12b]
    G --> H[📊 Structured Markdown<br/>streamed to UI]
```

| Layer | Technology |
|---|---|
| **Frontend** | Streamlit |
| **OCR Backend** | Nebius Token Factory + NVIDIA Nemotron-Nano-V2-12b |
| **PDF Parsing** | PyMuPDF (`fitz`) |
| **Env Handling** | python-dotenv |
| **Dependencies** | Managed via [uv](https://github.com/astral-sh/uv) |

## 📋 Prerequisites

- **Python 3.10+**
- A **[Nebius Token Factory](https://dub.sh/nebius)** account
- A **[Nebius API Key](https://dub.sh/nebius)**
- **uv** installed for dependency management:

```bash
pip install uv
```

## 🚀 Installation

**1. Clone the repository:**

```bash
git clone https://github.com/tirth1263/NVIDIA-Nemotron-Document-OCR.git
cd NVIDIA-Nemotron-Document-OCR
```

**2. Install dependencies using `uv`:**

```bash
uv sync
```

**3. Set up environment variables** — create a `.env` file in the project root:

```env
NEBIUS_API_KEY=your_api_key_here
```

## 💻 Usage

Start the Streamlit application:

```bash
uv run streamlit run app.py
```

Then open your browser at: **http://localhost:8501**

> 💡 **No `.env` file?** No problem — you can also paste your Nebius API key directly into the sidebar of the app.

## ⚙️ How It Works

1. **Upload & Preview** — The sidebar lets you upload a PDF or image (JPG/PNG), with an inline preview for visual feedback before processing.
2. **OCR Processing** — PDFs are split into pages and each page is rendered to a high-resolution image with PyMuPDF. Images are Base64-encoded and passed to the Nebius Chat Completions API via the OpenAI-compatible client.
3. **Structured Output** — The model returns extracted text — prose as paragraphs, structured data as Markdown tables — streamed live into the app.
4. **Export** — Download everything as a single, clean Markdown file.

## 🧠 Model Details

| | |
|---|---|
| **Model** | `nvidia/Nemotron-Nano-V2-12b` |
| **Provider** | [Nebius Token Factory](https://dub.sh/nebius) |
| **Input** | Base64-encoded document image |
| **Output** | Extracted text, structured as Markdown (tables where appropriate) |

## 🌐 Live Deployment

The app is deployed on **Streamlit Community Cloud**:

### 👉 [nvidia-nemotron-document-ocr.streamlit.app](https://nvidia-nemotron-document-ocr.streamlit.app)

Bring your own free [Nebius API key](https://dub.sh/nebius), paste it in the sidebar, and start extracting!

## 🤝 Contributing

Contributions are welcome! Feel free to open an issue or submit a pull request.

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<div align="center">

**⭐ If you find this project useful, please consider giving it a star!**

Built with ❤️ by [Tirth Rank](https://github.com/tirth1263)

</div>
