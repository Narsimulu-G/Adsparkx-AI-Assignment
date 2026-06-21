# CloudScale Persona-Adaptive Support Agent

An intelligent, persona-aware customer support agent built for the CloudScale SaaS Platform. The system automatically detects user personas (Technical Expert, Frustrated User, Business Executive) and sentiment, retrieves grounded information from a local vector database (RAG), adapts its response tone accordingly, evaluates configurable escalation rules, and generates a structured JSON handoff summary on escalation.

The system is fully orchestrated as a state machine using **LangGraph** and runs inside a **Streamlit Web Application** dashboard or an interactive **CLI chatbot**.

---

## 🏗️ Architecture Diagram

```mermaid
graph TD
    User([Customer Query]) --> Input[User Message & Session History]
    Input --> PersonaNode[1. Persona & Sentiment Detection]
    
    subgraph Agentic Orchestrator (LangGraph State Machine)
        PersonaNode --> RAGNode[2. Vector DB Retrieval & Matching]
        RAGNode --> EscNode[3. Escalation Rules Evaluation]
        
        EscNode -- "No Escalation" --> GenNode[4. Tone-Adaptive Response Generation]
        EscNode -- "Escalation Triggered" --> HandoffNode[5. Structured Handoff Summary Extraction]
    end
    
    GenNode --> Response([Empathetic / Technical / Concise Response])
    HandoffNode --> Handoff([Structured JSON Ticket + Transfer Notice])
    
    classDef graphNode fill:#1e293b,stroke:#818cf8,stroke-width:2px,color:#f8fafc;
    classDef exitNode fill:#0f172a,stroke:#34d399,stroke-width:2px,color:#f8fafc;
    classDef alertNode fill:#450a0a,stroke:#ef4444,stroke-width:2px,color:#f8fafc;
    
    class PersonaNode,RAGNode,EscNode graphNode;
    class GenNode,Response exitNode;
    class HandoffNode,Handoff alertNode;
```

---

## 🛠️ Tech Stack & Versions

*   **Language**: Python 3.12+ (supports Python 3.11+)
*   **Orchestration Framework**: `langgraph` (v1.2.6) & `langchain-core` (v1.4.8)
*   **LLM Provider**: **Groq API** (`llama-3.3-70b-versatile`) or **OpenRouter API** (`google/gemini-2.5-flash`)
*   **Vector Database**: `faiss-cpu` (v1.14.3)
*   **Embedding Model**: `openai/text-embedding-3-small` (via OpenRouter API, avoiding PyTorch system DLL issues)
*   **PDF Extraction**: `pypdf` (v6.13.3)
*   **UI Dashboard**: `streamlit` (v1.58.0)
*   **Data Visualization**: `altair` (v6.2.1) & `pandas` (v3.0.3)
*   **Configuration**: `python-dotenv` (v1.2.2)

---

## 🧠 Persona Detection Strategy

The system classifies incoming messages and conversation history into one of the three required personas using a structured prompt with system instructions executed in **JSON Mode**:

1.  **Technical Expert**: Characterized by technical jargon, queries about logs, APIs, databases, CNAME records, SSL handshakes, and configs. Prefers step-by-step root cause analysis.
2.  **Frustrated User**: Characterized by emotional outbursts, urgency, exclamation marks, caps lock, and complaints about repeat failures. Prefers high empathy and reassurance.
3.  **Business Executive**: Characterized by outcome focus, operational delays, cost questions, concise statements, and SLA metrics. Prefers short bullet points and resolution ETAs.

### Sentiment Analysis
Alongside the persona, the system computes the customer's sentiment (`Positive`, `Neutral`, `Negative`) and urgency level (`high`, `medium`, `low`). This sentiment history is plotted as an analytics metric and is used to count consecutive turns of user frustration.

---

## 📖 RAG Pipeline Design

1.  **Documents Directory**: Support articles are kept under the `data/` directory. It consists of **10 Markdown files** and **1 PDF file** (`enterprise_sla_support.pdf`, programmatically compiled using `reportlab` with full SLA commitments, credits, support response times, and escalation hierarchies).
2.  **Chunking Strategy**: Since importing standard `langchain_text_splitters` pulls in PyTorch packages (which can fail due to local GPU DLL conflicts on Windows), we wrote a **pure Python Recursive Character Text Splitter** (`CustomRecursiveSplitter`). It splits text using delimiters (`\n\n`, `\n`, `" "`, `""`) until chunk lengths fall under `chunk_size = 600` with an overlap of `chunk_overlap = 120`.
3.  **Embeddings**: We generate embeddings using **OpenRouter's `openai/text-embedding-3-small`** model. This is cost-efficient, accurate, and runs completely over the API, bypassing local CUDA/MKL library issues.
4.  **Vector Store**: The chunks are stored in a local **FAISS index** (`vector_db/faiss_index`).
5.  **Retrieval & Scoring**: Chunks are fetched via cosine similarity. FAISS returns the L2 distance, which we convert to a mathematically exact **Cosine Similarity score** (`score = 1.0 - (L2_distance / 2.0)`), clamped between 0 and 1, indicating retrieval confidence.

---

## 🚨 Configurable Escalation Logic

The orchestrator checks four escalation criteria:
1.  **Low Confidence**: If the top retrieved chunk similarity score falls below `CONFIDENCE_THRESHOLD = 0.40` (configurable), signifying the knowledge base does not cover the topic.
2.  **Sensitive Keywords**: If the user query contains phrases like `close my account`, `cancel subscription`, `billing dispute`, `legal action`, etc.
3.  **Dissatisfaction Loop**: If the user persona is `Frustrated User` and sentiment is `Negative` for `MAX_TURNS_FRUSTRATED = 2` (configurable) consecutive turns.
4.  **Manual Request**: If the user explicitly asks for a human agent (`human`, `agent`, `representative`, `real person`).

### Structured Handoff Summary
When escalation triggers, the bot is muted, and a structured summary is generated:
```json
{
  "persona": "Frustrated User",
  "issue": "Customer's database backup reset is failing",
  "documents_used": ["database_backup_restore.md"],
  "attempted_steps": ["Resetting database backup three times"],
  "recommendation": "Verify database status, check for potential IP blocks, and assist with a successful backup reset"
}
```

---

## ⚡ Setup Instructions

### Environment Variables (.env)
Create a `.env` file in the root directory (based on `.env.example`) and fill in your keys:
```env
LLM_PROVIDER=groq
EMBEDDING_PROVIDER=openrouter

GROQ_API_KEY=your_groq_api_key
OPENROUTER_API_KEY=your_openrouter_api_key

CONFIDENCE_THRESHOLD=0.40
MAX_TURNS_FRUSTRATED=2
```

### 🚀 Running the App
The project includes a Windows batch script (`run.bat`) to fully automate installation, document generation, vector database building, and startup.

#### 1. Running the Streamlit Web UI (Default)
Double-click `run.bat` or run:
```bash
run.bat
```
This launches the Streamlit app on `http://localhost:8501`.

#### 2. Running the Scenario Tests
To run the 5 automated test queries and print their persona-adaptive outputs and handoff JSONs:
```bash
run.bat --test
```

#### 3. Running the Interactive CLI Chatbot
To start a real-time chat in the terminal:
```bash
run.bat --cli
```

---

## 📋 Example Queries

1.  **Technical Expert**: *"Can you explain the API authentication failure and how to configure custom HTTP headers?"* (Should show `Technical Expert` persona, API auth guide details, and code blocks).
2.  **Business Executive**: *"How does the service outage affect our SLA compliance uptime, and what are the financial service credits?"* (Should show `Business Executive` persona, concise SLA credit breakdowns, and no jargon).
3.  **Frustrated User (Escalated)**: *"I've tried resetting my database backup three times and it keeps failing! This is extremely urgent!"* (Should show `Frustrated User` persona, low confidence or repeated frustration, and trigger a structured handoff).
4.  **Sensitive (Escalated)**: *"I want to close my account and cancel my subscription immediately because of a billing dispute!"* (Should trigger immediate billing escalation).
5.  **Low Confidence (Escalated)**: *"How do I bake a chocolate chip cookie?"* (Unrelated topic, should escalate with low confidence score).

---

## ⚠️ Known Limitations & Future Work

*   **Dependency Separation**: PyTorch GPU DLLs clash on certain Windows systems running Anaconda. We bypassed this by building an isolated virtual environment (`venv`) and switching to API-driven OpenRouter embeddings. Future work includes packaging the local models in ONNX format via `onnxruntime` to run local embeddings without PyTorch.
*   **Asynchronous Processing**: The RAG vector build process is synchronous. For directories containing thousands of articles, we should migrate to an async worker queue (e.g. Celery).
