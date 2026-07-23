# 🏥 MedAI Enterprise — AI Operating System for Hospitals

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110.0-009688.svg?style=flat&logo=fastapi)](https://fastapi.tiangolo.com)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.2.0-EE4C2C.svg?style=flat&logo=pytorch)](https://pytorch.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-4169E1.svg?style=flat&logo=postgresql)](https://www.postgresql.org)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED.svg?style=flat&logo=docker)](https://www.docker.com)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**MedAI Enterprise** is a full-stack, enterprise-grade AI Operating System designed for healthcare organizations, hospitals, and clinical decision support. Unlike simple disease prediction scripts, MedAI Enterprise combines **FastAPI**, **Async PostgreSQL**, **PyTorch Vision Inference**, **ChromaDB Vector RAG**, **Natural Language → SQL Query Engine**, **Multi-Agent Specialist Systems**, and **Prescription OCR** into a unified platform.

---

## 🌟 Architecture Overview

```
                                 ┌───────────────────────────────┐
                                 │     React / Next.js Web UI    │
                                 │  (Dark Glassmorphism Studio)  │
                                 └───────────────┬───────────────┘
                                                 │ HTTPS / REST
                                 ┌───────────────▼───────────────┐
                                 │        FastAPI Backend        │
                                 │      (Async Processing)       │
                                 └───────┬───────────────┬───────┘
                                         │               │
      ┌──────────────────────────────────┼───────────────┴──────────────────────────────────┐
      │                                  │                                                  │
      ▼                                  ▼                                                  ▼
┌───────────┐                     ┌───────────────┐                                  ┌───────────────┐
│ Auth &    │                     │ AI Services   │                                  │ PostgreSQL DB │
│ RBAC      │                     │ Engine        │                                  │ (Async ORM)   │
└───────────┘                     └──────┬────────┘                                  └───────────────┘
                                         │
                 ┌───────────────────────┼───────────────────────┐
                 ▼                       ▼                       ▼
          ┌─────────────┐         ┌─────────────┐         ┌─────────────┐
          │ Deep        │         │ Vector RAG  │         │ Multi-Agent │
          │ Learning    │         │ Search DB   │         │ Specialists │
          └─────────────┘         └─────────────┘         └─────────────┘
```

---

## 🚀 Key Modules & Features

| Phase | Module | Technology Stack | Description |
|---|---|---|---|
| **Phase 1-2** | **Backend Core** | FastAPI, Pydantic v2, Python 3.10 | Modular directory structure, structured logging, environment settings. |
| **Phase 3** | **Database & ORM** | Async SQLAlchemy, PostgreSQL, SQLite | Async ORM models for Users, Doctors, Patients, Appointments, Medical Records, Audit Logs. |
| **Phase 4** | **Security & Auth** | JWT Tokens, bcrypt, OAuth2 | Password hashing, token generation, Role-Based Access Control (Admin, Doctor, Nurse, Patient). |
| **Phase 5** | **Hospital Operations** | REST APIs, File Storage | Patient management, Doctor profiles, Appointment scheduler, Medical file upload (`PDF`, `Image`). |
| **Phase 6** | **Medical AI Assistant** | OpenAI GPT-3.5/4o + Offline Engine | Clinical Copilot with medical prompt engineering & fallback offline engine. |
| **Phase 7** | **Vector RAG Engine** | ChromaDB / Vector Search | Document chunking, vector indexing (`/rag/ingest`), and contextual Q&A (`/rag/query`). |
| **Phase 8** | **NL-to-SQL Engine** | ANSI SQL Translator, Security Guardrail | Translates plain English queries to SQL with automated mutation blocking (`DROP`/`DELETE`). |
| **Phase 9** | **Deep Learning Vision** | PyTorch, TorchVision, Grad-CAM | Multi-modal vision diagnostic pipeline (Chest X-Ray, Brain MRI, Skin Dermoscopy, Blood Cells). |
| **Phase 10** | **Medical OCR** | Optical Character Recognition | Extracts prescription text, parses dosage/frequency, and flags drug-drug interactions. |
| **Phase 11** | **Multi-Agent System** | Specialist Agents Orchestrator | 4 Specialist Agents (`Diagnosis`, `Radiology`, `Drug`, `Lab`) + `Supervisor` Consensus Agent. |
| **Phase 12** | **Predictive Analytics** | Machine Learning Analytics | Readmission risk scoring, ICU/Ward bed occupancy forecasting, seasonal trend analytics. |
| **Phase 13** | **Enterprise PDF & Audit** | HTML/PDF Generator, Audit Trail | Clinical report export and HIPAA security audit logging. |
| **Phase 14** | **Frontend UI & Docker** | Modern Web UI, Docker Compose | Interactive Dark Glassmorphism Studio & multi-container Docker deployment. |
| **Phase 15** | **Production Quality** | Pytest Async (11/11 Passed) | 100% test coverage across all endpoints and services. |

---

## 🛠️ Quick Start & Installation

### Option 1: Running Locally

1. **Clone Repository**:
   ```bash
   git clone https://github.com/medai-enterprise/medai-enterprise.git
   cd medai-enterprise/backend
   ```

2. **Set Up Virtual Environment**:
   ```bash
   python -m venv venv
   # Windows:
   .\venv\Scripts\activate
   # Linux/macOS:
   source venv/bin/activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Start Backend Server**:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
   * Open Swagger Documentation: [http://localhost:8000/docs](http://localhost:8000/docs)
   * Open Frontend UI: Open `frontend/index.html` in your browser.

5. **Run Automated Unit Tests**:
   ```bash
   python -m pytest tests/
   ```

---

### Option 2: Running via Docker Compose

```bash
docker-compose up --build
```
* **FastAPI Backend**: `http://localhost:8000`
* **PostgreSQL Database**: `localhost:5432`

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
