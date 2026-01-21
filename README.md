# MetricMind: Governed BI Analyst Agent

MetricMind is a production-ready BI Agent project that answers natural language questions using a semantic layer and executes safe, read-only SQL against your database.

## Tech Stack
- **Backend**: FastAPI, LangGraph, LangChain, SQLAlchemy, Pydantic, MySQL Connector.
- **Frontend**: React (Vite), Tailwind CSS, Lucide Icons.
- **Database**:
  - **Data Warehouse**: MySQL (Read-Only target).
  - **App Metadata**: SQLite (Semantic Layer storage).

## Features
- **Semantic Layer**: Define Metrics, Dimensions, and Synonyms to prevent hallucinations.
- **Governed SQL**: Strictly read-only execution with PII protection.
- **Agent Workflow**: Parses intent -> Selects Metric -> Generates SQL -> Validates -> Executes -> Analyzes.
- **Rich UI**: Dark-mode, glassmorphism design with Tabs for Charts and SQL evidence.

## Setup Instructions

### Backend
1. Navigate to `backend/`:
   ```bash
   cd backend
   ```
2. Create virtual environment and install dependencies:
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   pip install -e .
   ```
3. Set up environment variables:
   - Copy `.env.example` to `.env`.
   - Add your `OPENAI_API_KEY`.
   - Configure `TARGET_DATABASE_URL` for your MySQL instance.
4. Run the server:
   ```bash
   cd backend
   python app.main
   ```
   The API will be available at `http://localhost:8000`.

### Frontend
1. Navigate to `frontend/`:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```
4. Open `http://localhost:5173` in your browser.

## Sample Metrics
The system comes seeded with:
- **Revenue**: `SUM(total_amount)` (Monthly)
- **Productivity**: `COUNT(tasks) / SUM(hours)` (Weekly)
- **Utilization**: `SUM(used) / SUM(total)` (Daily)

## API Documentation
Once the backend is running, visit:
- Swagger UI: `http://localhost:8000/docs`
