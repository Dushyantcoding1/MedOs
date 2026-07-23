# 🏥 MedAI Enterprise — Multi-Tenant Hospital Operating System

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110.0-009688.svg?style=flat&logo=fastapi)](https://fastapi.tiangolo.com)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.2.0-EE4C2C.svg?style=flat&logo=pytorch)](https://pytorch.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-4169E1.svg?style=flat&logo=postgresql)](https://www.postgresql.org)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED.svg?style=flat&logo=docker)](https://www.docker.com)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**MedAI Enterprise** is a next-generation, multi-tenant AI Hospital Operating System (Hospital OS) designed for enterprise healthcare management, clinical decision support, and patient care workflows.

---

## 📋 Table of Contents
- [The Big Picture](#-the-big-picture)
- [Multi-Tenant Hierarchy](#-multi-tenant-hierarchy)
- [Complete Patient Journey (Suresh Kumar Story)](#-complete-patient-journey-suresh-kumar-story)
- [System Architecture & Stack](#-system-architecture--stack)
- [Key Features & AI Modules](#-key-features--ai-modules)
- [Quick Start](#-quick-start)
- [License](#-license)

---

## 🌐 The Big Picture

MedAI Enterprise functions as a unified platform running multiple isolated hospital tenants (like Shopify for hospitals).

```
                            SUPER ADMIN (YOU)
                                   │
    ┌──────────────────────────────┼──────────────────────────────┐
    │                              │                              │
    ▼                              ▼                              ▼
Hospital A (Apollo)           Hospital B (Fortis)            Hospital C (Max)
├── Admin: Dr. Sharma         ├── Admin: Dr. Patel           ├── Admin: Dr. Singh
├── Staff: Doctors, Nurses    ├── Staff: Doctors, Nurses     ├── Staff: Doctors, Nurses
└── Patients: 12,456          └── Patients: 8,234            └── Patients: 4,567
```

**Key Data Shield Rule:** Data NEVER mixes between hospital tenants. Apollo staff cannot see Fortis patients, and Fortis admins cannot view Max data. Only Super Admin has cross-tenant oversight.

---

## 🏥 Multi-Tenant Hierarchy

| Layer | Persona | Capabilities |
|---|---|---|
| **🌐 Layer 1: Super Admin** | YOU | Create hospital tenants, assign admins, manage subscriptions (Basic/Pro/Enterprise), enforce data isolation. |
| **🏥 Layer 2: Hospital Admin** | Hospital Admin | View isolated hospital KPIs, manage staff directory, patient queue, revenue, and reports. |
| **👤 Layer 3: Staff & Patients** | Doctors, Nurses, Lab Techs, Pharmacists, Patients | Work strictly within their assigned hospital tenant environment. |

---

## 🔄 Complete Patient Journey (Suresh Kumar Story)

```
[1. Reception] ──► [2. Nurse Vitals] ──► [3. Doctor Consult] ──► [4. Laboratory]
                                                                        │
[8. Discharge] ◄── [7. Billing] ◄── [6. Pharmacy] ◄── [5. Radiology] ◄──┘
```

1. **🛎️ Reception Arrival:** Suresh Kumar arrives. AI Symptom Assistant evaluates chest pain & hypertension history. AI Triage: **Priority 🟡 URGENT (Score 78/100)**, assigned to **Dr. Mehta (Cardiology)**, Token **T-101** printed with thermal ticket & QR.
2. **💊 Nurse Station:** Vitals recorded (BP 138/90, Temp 38.2°C). AI calculates **Cardiac Risk 7/10 (🚨 Urgent Alert)**. Priority escalated to **🔴 CRITICAL**, live ICU telemetry active.
3. **🩺 Doctor Consultation:** Dr. Mehta reviews summary, runs **SOAP Note Generator**, **RAG Clinical Query** (2024 ACC/AHA guidelines), and **Multi-Agent Specialist Panel**. Diagnosis: *Community Acquired Pneumonia + Hypertension*.
4. **🧪 Laboratory Processing:** Lab Tech processes specimen **LAB-001**. DL Analyzer detects **Platelets 1,20,000/μL (🚨 PANIC VALUE!)**, sending instant alerts.
5. **🩻 Radiology & DL Vision:** Chest X-Ray DICOM viewer with toggleable AI heatmap overlay. DL model detects lower left lobe opacity (92% pneumonia confidence).
6. **💊 Pharmacy & Knowledge Graph:** Pharmacist verifies prescription **RX001**. **Knowledge Graph Drug Check** verifies safe compatibility between Azithromycin, Paracetamol, and Enalapril.
7. **💳 Billing & Insurance:** Charges consolidated (₹2,950 total). Insurance Provider ABC applied (**70% coverage = ₹2,065**, Patient Pay: **₹885**). UPI payment processed.
8. **📋 Discharge & Follow-up:** AI auto-generates Discharge Summary. Follow-up scheduled for 20-Jan-2026 at 10:00 AM. Patient Portal updated.

---

## 🛠️ Quick Start

### 1. Run Interactive Frontend Simulation

You can open the self-contained frontend interactive command center directly in any browser:

```bash
# Serve frontend locally using Python
python -m http.server 8080 --directory medai-enterprise/frontend
```

Open `http://localhost:8080` in your web browser to play the automated 8-step patient journey simulation!

### 2. Run Backend API Server

```bash
cd medai-enterprise/backend
python -m venv venv
# Activate virtual environment
# On Windows: .\venv\Scripts\activate
# On Linux/macOS: source venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

- **Swagger Docs:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more details.
