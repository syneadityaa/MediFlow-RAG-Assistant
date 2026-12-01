# 🩺 MediFlow AI Assistant

### Your Intelligent Guide to the MediFlow Appointment & Queue Management Platform

<p align="center">
  <a href="https://mediflow-rag-assistant.streamlit.app/"><strong>🚀 LIVE DEMO</strong></a> •
  <a href="https://github.com/syneadityaa/MediFlow-RAG-Assistant"><strong>💻 GITHUB REPOSITORY</strong></a> •
  <a href="https://mediflow-delta-seven.vercel.app/"><strong>🏥 MEDIFLOW PLATFORM</strong></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-blue?logo=python" />
  <img src="https://img.shields.io/badge/Framework-Streamlit-FF4B4B?logo=streamlit" />
  <img src="https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi" />
  <img src="https://img.shields.io/badge/LLM-Google%20Gemini-4285F4?logo=google" />
  <img src="https://img.shields.io/badge/Architecture-RAG-purple" />
  <img src="https://img.shields.io/badge/Vector%20Search-FAISS-blue" />
  <img src="https://img.shields.io/badge/Status-Live%20Deployment-success" />
</p>

---

## 🌟 Overview

**MediFlow AI Assistant** is an intelligent, document-grounded AI application built to help users understand and navigate the MediFlow Smart Medical Appointment & Queue Optimization System.

Powered by **Retrieval-Augmented Generation (RAG)** and Google's Gemini API, the assistant retrieves relevant information from project documentation and uses it to generate natural, context-aware responses.

Instead of relying entirely on general-purpose AI knowledge, it uses a dedicated MediFlow knowledge base to answer questions about platform features, workflows, and functionality.

The application also generates visual flowcharts to make complex processes easier to understand.

The project provides two ways to access the RAG system:

- **Streamlit application:** A standalone conversational interface for users.
- **FastAPI service:** An API that exposes RAG functionality and integrates with the main MediFlow backend.

<p align="center">
  <strong>Ask questions. Understand workflows. Explore MediFlow.</strong>
</p>

---

## 🚀 Live Applications

| Component | Deployment | Link |
|---|---|---|
| Streamlit chatbot | Streamlit Community Cloud | [Open AI Assistant](https://mediflow-rag-assistant.streamlit.app/) |
| FastAPI RAG service | Render | [API Health](https://mediflow-rag-api.onrender.com/health) |
| Main MediFlow platform | Vercel | [Open MediFlow](https://mediflow-delta-seven.vercel.app/) |
| Main backend | Render | [Backend Health](https://mediflow-backend-pue4.onrender.com/health) |

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 🧠 RAG-Based Question Answering | Retrieves relevant project information before generating responses. |
| 💬 Natural Conversations | Handles greetings, casual interactions, and contextual questions. |
| 📚 Knowledge-Grounded Responses | Uses MediFlow project documentation as its information source. |
| 📊 Flowchart Generation | Converts supported workflows into visual step-by-step flowcharts. |
| 🔍 Semantic Document Retrieval | Uses embeddings and FAISS vector similarity search to find relevant information. |
| 🔗 FastAPI Integration | Exposes RAG functionality through API endpoints. |
| 🏥 MediFlow Integration | Connects with the main MediFlow backend to power its integrated chatbot. |
| 🛡️ Safety-Aware Responses | Avoids providing medical diagnosis or treatment advice. |
| 🎨 Interactive Interface | Provides a clean, conversational Streamlit interface. |

---

## 🏗️ System Architecture

The project uses a shared RAG pipeline with two application interfaces: a standalone Streamlit application and a FastAPI service.

### Overall architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit Application]
    A --> C[MediFlow React Frontend]

    C --> D[Express Backend]
    D -->|Authenticated Request| E[FastAPI RAG Service]

    B --> F[Shared RAG Pipeline]
    E --> F

    F --> G[Document Processing]
    G --> H[Embedding Generation]
    H --> I[FAISS Vector Search]
    I --> J[Relevant Document Chunks]
    J --> K[Google Gemini API]
    K --> L[Grounded Response]

    L --> B
    L --> E
    E --> D
    D --> C
```

### RAG Pipeline Explained

1. **Document Loading:** MediFlow documentation is loaded from the knowledge base.
2. **Text Chunking:** Documents are divided into smaller, manageable text chunks.
3. **Embedding Generation:** Text is converted into numerical vector representations.
4. **Vector Storage:** FAISS stores and indexes embeddings for efficient similarity search.
5. **Retrieval:** When a user asks a question, relevant document chunks are retrieved.
6. **Contextual Generation:** Retrieved information is passed to Google Gemini to generate a natural-language answer.
7. **Response Presentation:** The application displays the answer, relevant sources, and flowcharts where applicable.

### Embedding approaches

The project uses different embedding approaches for its two deployment environments:

- **Streamlit application:** Sentence Transformers with `all-MiniLM-L6-v2` (384-dimensional embeddings).
- **FastAPI service:** Google's `gemini-embedding-001` model (768-dimensional embeddings).

Both approaches use FAISS for vector similarity search. The FastAPI deployment uses Gemini embeddings to avoid loading heavyweight local embedding models in the hosted API environment.

---

## 🔌 FastAPI Integration

The FastAPI service makes the RAG pipeline available to external applications through HTTP endpoints.

The main MediFlow application uses this service to provide an AI chatbot inside its patient dashboard.

### Request flow

1. The patient submits a question through the MediFlow chatbot.
2. The React frontend sends the request to the Express backend.
3. The Express backend validates the user's authentication.
4. The backend forwards the question to the FastAPI service using a shared service authentication token.
5. FastAPI retrieves relevant information and generates a response through the RAG pipeline.
6. The response, source references and optional flowchart are returned to the Express backend.
7. The frontend displays the answer to the patient.

### API endpoints

| Method | Endpoint | Authentication | Purpose |
|---|---|---|---|
| GET | `/health` | Public | Check API and initialization status |
| GET | `/documents` | Service token | Retrieve available document information |
| POST | `/chat` | Service token | Generate a RAG-based response |

The document and chat endpoints use the `X-RAG-Service-Token` header for service-to-service authentication.

### Example API request

```bash
curl -X POST https://mediflow-rag-api.onrender.com/chat \
  -H "Content-Type: application/json" \
  -H "X-RAG-Service-Token: YOUR_SERVICE_TOKEN" \
  -d '{
    "question": "How does appointment booking work?",
    "history": []
  }'
```

The response contains the generated answer, available source references, grounding information and an optional flowchart.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application and RAG pipeline |
| Streamlit | Interactive chatbot interface |
| FastAPI | RAG API and backend integration |
| Google Gemini API | Response generation |
| Gemini Embedding API | Hosted text embeddings for FastAPI |
| Sentence Transformers | Local text embedding generation for Streamlit |
| FAISS | Vector indexing and similarity search |
| NumPy | Numerical operations |
| PyPDF | PDF document processing |
| Uvicorn | ASGI server for FastAPI |
| Python Dotenv | Environment variable management |

---

## 📂 Project Structure

```text
MediFlow-RAG-Assistant/
│
├── app.py                  # Streamlit application
├── api.py                  # FastAPI application
│
├── src/
│   ├── rag_pipeline.py     # Core RAG pipeline
│   ├── embeddings.py       # Embedding generation
│   ├── vector_store.py     # FAISS vector operations
│   ├── document_loader.py  # Knowledge-base document loading
│   └── text_chunker.py     # Text chunking
│
├── knowledge_base/         # MediFlow project documents
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## ⚙️ Run Locally

### Prerequisites

- Python 3.11
- pip
- Google Gemini API key

### 1. Clone the repository

```bash
git clone https://github.com/syneadityaa/MediFlow-RAG-Assistant.git
```

### 2. Navigate to the project directory

```bash
cd MediFlow-RAG-Assistant
```

### 3. Create a virtual environment

```bash
python3 -m venv .venv
```

Activate it:

**macOS / Linux**

```bash
source .venv/bin/activate
```

**Windows**

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_supported_gemini_model
RAG_SERVICE_TOKEN=your_secure_service_token
```

`GEMINI_MODEL` is optional if the application has a default model configured. `RAG_SERVICE_TOKEN` is required when running the authenticated FastAPI endpoints.

Obtain your Gemini API key from [Google AI Studio](https://aistudio.google.com/).

Never upload your actual API key, service token or `.env` file to GitHub.

### 6. Launch the Streamlit application

```bash
streamlit run app.py
```

The application will open in your browser.

### 7. Launch the FastAPI service

Open another terminal, activate the same virtual environment and run:

```bash
uvicorn api:app --host 127.0.0.1 --port 8000
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

Health check:

```text
http://127.0.0.1:8000/health
```

---

## 💡 Example Questions

Try asking the assistant:

- How do I register on MediFlow?
- How can a patient search for doctors?
- Explain the appointment booking process.
- How does the queue management system work?
- What can doctors do through their dashboard?
- How does appointment cancellation work?

The assistant can also present supported workflows as visual flowcharts.

---

## 🛡️ Responsible AI & Limitations

MediFlow AI Assistant is designed specifically for explaining the MediFlow software platform.

- Responses are grounded in the available project documentation.
- The assistant may not answer questions that are outside its knowledge base.
- It does not provide medical diagnoses, prescriptions or treatment recommendations.
- Generated responses should not be treated as a replacement for official platform documentation.
- Response quality depends on the relevance and completeness of the available documents.
- The application depends on external Gemini API availability.

---

## ☁️ Deployment

### 1. Streamlit Community Cloud

The standalone chatbot is deployed using Streamlit Community Cloud.

- **Application:** [mediflow-rag-assistant.streamlit.app](https://mediflow-rag-assistant.streamlit.app/)
- **Entry point:** `app.py`
- **Secrets:** Gemini API credentials are configured through Streamlit Secrets.

### 2. Render — FastAPI service

The FastAPI service is independently deployed on Render.

- **Service:** MediFlow-RAG-API
- **Entry point:** `api.py`
- **Build command:** `pip install -r requirements.txt`
- **Start command:**

```bash
uvicorn api:app --host 0.0.0.0 --port $PORT
```

Required environment variables:

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Google Gemini API authentication |
| `RAG_SERVICE_TOKEN` | Service-to-service authentication token |
| `PYTHON_VERSION` | Python runtime version (`3.11.11`) |

The API initializes its document index in the background so that the service can start listening for requests while initialization takes place. The health endpoint reports initialization status.

### 3. Main MediFlow integration

The FastAPI service is connected to the main MediFlow backend through the following environment variables:

| Variable | Purpose |
|---|---|
| `RAG_SERVICE_URL` | FastAPI service URL |
| `RAG_SERVICE_TOKEN` | Shared authentication token |

The Express backend handles patient authentication and forwards authorized chatbot requests to the RAG API.

---

## 🔮 Future Enhancements

Potential areas for future development:

- More advanced conversational memory and contextual retrieval.
- Improved document management and automatic knowledge-base updates.
- Enhanced retrieval accuracy and response evaluation.
- Additional interactive workflow visualizations.
- Better performance monitoring and API-level testing.

---

## 👨‍💻 Author

**Aditya Raj**

B.Tech – Computer Science & Artificial Intelligence and Machine Learning

GitHub: [@syneadityaa](https://github.com/syneadityaa)

---

<p align="center">
  <strong>Built with Python, RAG, and Google Gemini ❤️</strong>
  <br/>
  <em>Making MediFlow easier to understand, one question at a time.</em>
</p>
