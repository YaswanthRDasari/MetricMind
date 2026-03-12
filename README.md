# MetricMind – Governed BI Analyst Agent

MetricMind is a production-ready BI Analyst agent that answers natural language questions using a governed Semantic Layer. It translates questions into safe, read-only SQL queries against your analytical database (MySQL) and provides structured reports, visualizations, and evidence-backed insights.

Built with **FastAPI**, **LangGraph** (LangChain), **React** (Vite), and **Tailwind CSS**.

---

## Features

- **Governed AI Queries**: All generated SQL is strictly validated against a Semantic Policy (allowlisted tables, blocked PII columns, row limits, max joins).
- **Semantic Layer Manager**: Define metrics, schemas, and terms centrally. Auto-seed includes sample tables (orders, products, employees, etc.) and metrics (Revenue, Utilization, Productivity).
- **Interactive Chat Interface**: A rich ChatGPT-like UI tailored for BI with tabs for Summary, Charts, Generated SQL, and tabular Evidence.
- **Root Cause & Evidence Analysis**: Multi-step AI workflows to analyze "why" metrics changed and find evidence.
- **Full Role-Based Admin**: Secure JWT authentication handling users vs admins.

## Tech Stack

- **Backend**: Python 3.12+, FastAPI, SQLAlchemy, Pydantic, LangGraph, OpenAI gpt-4o
- **Databases**: SQLite (Metadata / Semantic Layer) + MySQL (Analytical querying)
- **Frontend**: React 18, Vite, Tailwind CSS, Zustand, Recharts

---

## Setup Instructions

### Prerequisites
- Python 3.12+
- Node.js 18+
- MySQL Server (Optional for testing pure metadata, but required to test SQL execution)
- OpenAI API Key

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate   # or `source venv/bin/activate` on Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Environment variables
cp .env.example .env
```

**Important:** Edit `backend/.env` and add your `OPENAI_API_KEY`. 

#### Seeding the Database
To populate the SQLite metadata database with a default policy, demo users, semantic tables, and 3 example metrics:
```bash
python seed.py
```

#### Running the Server
```bash
uvicorn main:app --reload
```
*API docs available at: http://localhost:8000/docs*

### 2. Frontend Setup

```bash
cd frontend

# Install UI dependencies
npm install

# Start development server
npm run dev
```
*Frontend available at: http://localhost:5173* (Vite proxies `/apiUrl` -> `localhost:8000`)

---

## Default Users (Created by Seeder)

| Role | Username | Password |
|---|---|---|
| **Admin** | admin | admin123 |
| **User** | analyst | analyst123 |

## Using the Platform

1. **Log in** at `http://localhost:5173` using admin credentials.
2. Ensure you have an active MySQL connection set up (Admin > Semantic Layer > Connections). The seeder creates a dummy one pointing to `localhost:3306(root:password)`. You can edit this via the API or update the DB directly if needed for your environment.
3. Open the **Chat Agent** and ask a question. Examples:
   - *"What was the total revenue last month?"*
   - *"Show me productivity by region."*
4. Explore the **Semantic Layer** page to see the schema builder and metric builder. Test generated metric SQL formulas directly by clicking **Test SQL**.

---

## Key Backend Dependencies Note

We are specifically pinning `bcrypt==4.0.1` and `passlib[bcrypt]==1.7.4` to avoid a known breaking change in bcrypt 4.1+ that throws a `ValueError: password cannot be longer than 72 bytes` during standard initialization.

## Sample API Payloads

#### POST `/auth/login`
```json
{
  "username": "admin",
  "password": "admin123"
}
```

#### POST `/chat/` (Ask the BI Agent)
```json
{
  "question": "What was the total revenue last month?",
  "connection_id": 1
}
```

#### POST `/metrics/{id}/test-sql` (Test Metric Definition)
```json
{
  "connection_id": 1,
  "limit": 10
}
```
