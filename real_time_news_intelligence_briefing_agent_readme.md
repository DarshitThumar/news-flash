<div align="center">

<!-- Futuristic Header Banner -->
<img src="https://capsule-render.vercel.app/api?type=waving&color=0:020617,50:0f172a,100:0284c7&height=240&section=header&text=NEXUS%20BRIEF%20AI&fontSize=60&fontColor=38bdf8&animation=fadeIn&fontAlignY=38&desc=Real-Time%20News%20Intelligence%20%26%20Autonomous%20Briefing%20Agent&descAlignY=58&descSize=18&descColor=94a3b8" alt="Nexus Brief AI Banner" width="100%"/>

<!-- Tech Stack & Status Badges -->
<p align="center">
  <img src="https://img.shields.io/badge/Architecture-Agentic%20AI%20%7C%20LangGraph-0284c7?style=for-the-badge&logo=langchain&logoColor=white" alt="LangGraph"/>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"/>
  <img src="https://img.shields.io/badge/Frontend-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit"/>
  <img src="https://img.shields.io/badge/NLP-BERTopic%20%7C%20SBERT-f59e0b?style=for-the-badge&logo=huggingface&logoColor=white" alt="NLP"/>
  <img src="https://img.shields.io/badge/Database-MongoDB-47A248?style=for-the-badge&logo=mongodb&logoColor=white" alt="MongoDB"/>
</p>

<p align="center">
  <strong>Autonomous Multi-Source Synthesis • Semantic Deduplication • Cross-Publisher Contradiction Detection</strong>
</p>

[Explore Architecture](#-system-architecture) • [Core Intelligence](#-core-intelligence--algorithms) • [Quickstart](#-installation--setup) • [Roadmap](#-4-week-execution-roadmap)

</div>

---

## ⚡ Executive Overview

In an era of hyper-accelerated digital media, executives, analysts, and researchers drown in redundant headlines, fragmented reporting, and algorithmic noise. Traditional news aggregators dump raw links without synthesis, forcing humans to manually cross-reference facts and filter duplicates.

The **Real-Time News Intelligence Briefing Agent** is an autonomous, state-driven AI pipeline that transforms raw global news streams into high-signal, verified daily intelligence briefings. By fusing **Transformer embeddings**, **neural topic modeling**, **Natural Language Inference (NLI)**, and **LangGraph agentic orchestration**, the system ingests 10+ global publishers, eliminates semantic noise, detects conflicting narratives across outlets, and delivers executive-grade briefings via an interactive dashboard and automated SMTP dispatches.

---

## 🔮 Core Capabilities

* **🌐 Multi-Source Autonomous Ingestion:** Continuously harvests structured and unstructured feeds from 10+ global outlets (BBC, The Guardian, NYT, TechCrunch, Al Jazeera, NPR, DW, The Verge, Ars Technica, France 24) plus NewsAPI/GDELT endpoints.
* **🧬 Semantic Deduplication Engine:** Converts headlines and abstracts into dense vector spaces using **Sentence-BERT (SBERT)** and cosine similarity to collapse duplicate wire reports into unified event nodes—even when worded differently.
* **🧠 Neural Topic Clustering:** Dynamically discovers and groups emerging narratives using **BERTopic** (UMAP dimensionality reduction + HDBSCAN density clustering + c-TF-IDF) without rigid, predefined keyword rules.
* **🎯 Hyper-Personalized Relevance Scoring:** Evaluates incoming intelligence against user-defined domains, keywords, and semantic interest vectors using a tunable multi-factor scoring equation.
* **⚖️ Cross-Source Contradiction & Claim Verification:** Extracts atomic claims from competing publishers and runs **Natural Language Inference (NLI)** to flag `Entailment`, `Neutrality`, or `Contradiction`—surfacing media bias and conflicting facts for human review.
* **🤖 LangGraph Agentic Orchestration:** Coordinates five specialized autonomous agents via a deterministic-meets-generative state machine with built-in fault tolerance for dead RSS feeds or API rate limits.
* **📊 Interactive Command Center & Scheduled Dispatch:** Real-time **Streamlit** analytics dashboard paired with **APScheduler** + **SMTP** automated morning intelligence briefings.

---

## 🏗️ System Architecture

The platform operates on a seven-layer modular architecture orchestrated by **LangGraph**:

```mermaid
graph TD
    subgraph External ["🌐 Global Data Ingestion Layer"]
        RSS[10+ RSS Feeds & News APIs]
    end

    subgraph Orchestrator ["🤖 LangGraph Agentic State Machine"]
        A1[News Collection Agent] --> A2[News Analysis Agent]
        A2 --> A3[Relevance Agent]
        A3 --> A4[Intelligence & NLI Agent]
        A4 --> A5[Briefing Delivery Agent]
    end

    subgraph Pipeline ["⚙️ NLP, ML & Generative Engine"]
        P1[HTML Strip & Metadata Normalization]
        P2[SBERT Embeddings & Cosine Deduplication]
        P3[BERTopic Clustering: UMAP + HDBSCAN]
        P4["Personalised Scoring: R = 0.50S + 0.30K + 0.20T"]
        P5[LLM Multi-Source Synthesis & Claim NLI]
    end

    subgraph Storage_UI ["💾 Persistence & Delivery Layer"]
        DB[(MongoDB Cluster)]
        API[FastAPI Backend]
        UI[Streamlit Intelligence Dashboard]
        MAIL[APScheduler + SMTP Email Dispatch]
    end

    RSS --> A1
    A1 --- P1
    A2 --- P2 & P3
    A3 --- P4
    A4 --- P5
    P1 & P2 & P3 & P4 & P5 <--> DB
    DB <--> API
    API <--> UI
    A5 --> MAIL
```

### 🤖 Autonomous Agent Roster

| Agent Node | Primary Directive |
| :--- | :--- |
| **News Collection Agent** | Polls RSS feeds and REST APIs, handles HTTP retries, normalizes schemas, and isolates dead endpoints. |
| **News Analysis Agent** | Executes text sanitization, generates dense SBERT vectors, purges semantic duplicates, and updates BERTopic clusters. |
| **Relevance Agent** | Computes personalized affinity scores against stored user profiles, domain weights, and custom keyword vectors. |
| **Intelligence Agent** | Prompts LLMs (Gemini / OpenAI) for consolidated event synthesis and runs NLI claim comparison to detect cross-source contradictions. |
| **Briefing Delivery Agent** | Compiles the Top-5 ranked intelligence dossier, archives history in MongoDB, and triggers scheduled SMTP dispatches. |

---

## 🧮 Core Intelligence & Algorithms

### 1. Personalized Relevance Scoring Model
Articles are ranked dynamically against a user's interest profile using a weighted linear combination of semantic, lexical, and topical alignment:

$$R = 0.50S + 0.30K + 0.20T$$

* **$S$ (Semantic Similarity):** Cosine similarity between the user's interest embedding vector and the article's SBERT representation.
* **$K$ (Keyword Matching Score):** Normalized TF-IDF / exact-match density for user-specified tracking terms.
* **$T$ (Topic Relevance Score):** Alignment weight between the article's assigned BERTopic cluster and user-selected domains.

### 2. Contradiction & Claim Verification Pipeline
To prevent single-source hallucination or blind spots, related articles covering the same event undergo cross-source verification:
1. **Claim Extraction:** An LLM isolates factual assertions from each publisher's report.
2. **Pairwise NLI Classification:** A pretrained Hugging Face NLI transformer evaluates claim pairs across publishers into three states:
   * `ENTAILMENT` — Publishers corroborate the exact same fact.
   * `NEUTRAL` — One publisher provides additional context absent in another.
   * `CONTRADICTION` — Direct factual disagreement (flagged with warning badges on the dashboard).

---

## 🛠️ Technology Stack

| Architectural Layer | Technologies & Frameworks |
| :--- | :--- |
| **Core Language** | Python 3.10+ |
| **Agent Orchestration** | LangGraph |
| **Generative AI & LLMs** | Google Gemini API / OpenAI API |
| **Embeddings & Transformers** | Sentence-Transformers (SBERT), Hugging Face Transformers |
| **Topic Modeling & ML** | BERTopic, UMAP, HDBSCAN, Scikit-learn |
| **NLP & Data Processing** | spaCy, NLTK, Pandas, NumPy |
| **Data Ingestion** | Feedparser, Requests (RSS / NewsAPI / GDELT) |
| **Backend & API** | FastAPI, Uvicorn |
| **Frontend Dashboard** | Streamlit |
| **Database** | MongoDB |
| **Automation & Comms** | APScheduler, Python `smtplib` (SMTP) |

---

## 📡 Integrated Intelligence Sources

The ingestion engine monitors a balanced cross-section of global journalism (plus optional NewsAPI/GDELT discovery):

| # | Publisher | Protocol | Primary Domain | # | Publisher | Protocol | Primary Domain |
| :-: | :--- | :--- | :--- | :-: | :--- | :--- | :--- |
| **01** | **BBC News** | RSS | General / Global | **06** | **NPR** | RSS | General / Policy |
| **02** | **The Guardian** | RSS / API | International | **07** | **Deutsche Welle** | RSS | European / Global |
| **03** | **New York Times** | RSS / API | General / Finance | **08** | **The Verge** | RSS | Consumer Tech |
| **04** | **TechCrunch** | RSS | Startups / AI | **09** | **Ars Technica** | RSS | Deep Tech / Science |
| **05** | **Al Jazeera** | RSS | Geopolitics | **10** | **France 24** | RSS | International |

> *Benchmarking & Experimentation Datasets:* **Microsoft MIND Dataset** (recommendation evaluation) & **AG News Dataset** (supervised topic classification baselines).

---

## 🚀 Installation & Setup

### Prerequisites
* **Python:** `3.10` or higher
* **Hardware:** Minimum 8 GB RAM (16 GB recommended for local transformer/BERTopic inference)
* **Database:** Local or Atlas MongoDB instance
* **API Keys:** Gemini API Key (or OpenAI API Key) + SMTP credentials for email briefings

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/realtime-news-intelligence-agent.git
cd realtime-news-intelligence-agent
```

### 2. Initialize Virtual Environment & Dependencies
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 3. Configure Environment Variables
Create a `.env` file in the project root:
```env
# LLM Configuration
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_api_key_here
# OPENAI_API_KEY=your_openai_api_key_here

# News Discovery APIs (Optional supplements to RSS)
NEWS_API_KEY=your_newsapi_key_here

# Database Configuration
MONGO_URI=mongodb://localhost:27017
MONGO_DB_NAME=news_intelligence_db

# SMTP Email Dispatch Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_specific_password
BRIEFING_SCHEDULE_CRON="0 7 * * *"
```

### 4. Launch the Platform
Start the **FastAPI** backend service and the **Streamlit** command center in separate terminals:

```bash
# Terminal 1: Launch FastAPI Backend & LangGraph Orchestrator
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2: Launch Streamlit Intelligence Dashboard
streamlit run frontend/app.py
```
Access the dashboard at `http://localhost:8501` and API documentation at `http://localhost:8000/docs`.

---

## 🖥️ Dashboard Interface Architecture

1. **🔐 Auth & Identity Portal:** Secure user registration, login, and credential management.
2. **🎛️ Interest Calibration Matrix:** Configure target domains (AI, Finance, Geopolitics, Science), custom tracking keywords, preferred outlets, and email delivery cadence.
3. **📰 Executive Intelligence Feed:** Displays the **Top-5 Ranked Stories** of the day with relevance scores, multi-source summaries, and direct citation links.
4. **🔍 Cross-Source Comparison Lab:** Deep-dive view comparing publisher narratives side-by-side, highlighting extracted entities and NLI contradiction alerts.
5. **🗄️ Briefing Archive:** Searchable historical vault of past daily intelligence reports and email dispatch logs.

---

## 🎯 Evaluation Benchmarks & Acceptance Targets

| Pipeline Module | Primary Metric | Target Threshold |
| :--- | :--- | :--- |
| **Source Ingestion** | Active Publisher Feeds | $\ge 10$ distinct publishers |
| **Semantic Deduplication** | Precision | $\ge 90\%$ |
| **Topic Clustering** | Silhouette Score | $\ge 0.50$ |
| **Relevance Ranking** | Precision@5 | $\ge 80\%$ |
| **LLM Summarization** | Human Quality Score | $\ge 4.0 / 5.0$ |
| **Citation Integrity** | Verifiable Source Traceability | $100\%$ |
| **Email Dispatch** | Delivery Reliability | $\ge 95\%$ |

---

## 🗓️ 4-Week Execution Roadmap

* **Phase 1 — Foundation & Ingestion (Week 1):** Literature review, MongoDB schema design, RSS/API connector engineering for 10+ sources, and initial dataset harvesting.
* **Phase 2 — Semantic NLP & ML Core (Week 2):** HTML/text sanitization pipeline, SBERT vectorization, cosine deduplication, BERTopic clustering integration, and personalized relevance scoring ($R$).
* **Phase 3 — Agentic AI & Contradiction Engine (Week 3):** LLM structured summarization prompts, NLI claim-pair contradiction detection, importance ranking heuristics, and LangGraph state machine wiring.
* **Phase 4 — Interface, Automation & QA (Week 4):** FastAPI endpoints, Streamlit interactive UI, APScheduler + SMTP email integration, unit/integration testing, and benchmark evaluation.

---

## 🔭 Future Horizon (Post-MVP)

* 💬 **Conversational News RAG:** Interactive chat interface to interrogate historical briefing archives and cross-publisher timelines.
* ⚡ **Real-Time Breaking Anomaly Alerts:** Push webhooks (Slack/Telegram) triggered when cross-source velocity spikes abruptly.
* 🌍 **Multilingual Cross-Border Synthesis:** Zero-shot translation and embedding alignment across non-English global outlets.

---

## 📚 Academic & Theoretical Foundations

1. **Sentence-BERT:** Reimers, N., & Gurevych, I. (2019). *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks*. EMNLP-IJCNLP.
2. **BERTopic:** Grootendorst, M. (2022). *BERTopic: Neural Topic Modeling with a Class-Based TF-IDF Procedure*. arXiv:2203.05794.
3. **BERT:** Devlin, J., et al. (2019). *BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding*. NAACL-HLT.
4. **TextRank:** Mihalcea, R., & Tarau, P. (2004). *TextRank: Bringing Order into Text*. EMNLP.
5. **MIND Dataset:** Wu, F., et al. (2020). *MIND: A Large-scale Dataset for News Recommendation*. ACL.

---

<div align="center">
  <sub>Built with LangGraph, Transformers & Generative AI • Transforming Information Overload into Actionable Intelligence</sub>
</div>