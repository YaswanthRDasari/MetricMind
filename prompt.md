You are a senior full-stack engineer and AI architect.

Build a production-ready project called “MetricMind”:
A governed BI Analyst agent using LangChain + LangGraph that answers natural language questions using a semantic layer and executes safe read-only SQL against a MySQL database.

Key requirements:
1) Tech stack
- Backend: FastAPI (Python)
- Orchestration: LangGraph (LangChain)
- MySQL as the analytics database (read-only execution)
- App metadata DB: SQLite (for simplicity)
- Frontend: React (Vite) + Tailwind

22) UI features
- Chat interface: question input + results
- Tabs: Summary, Charts (basic), SQL, Evidence, Report
- Semantic Layer Manager:
  - Schema builder UI: tables, columns, join edges, PII flags
  - Term/Synonym manager
  - Metric builder UI:
    - metric name, description, version
    - numerator_sql, denominator_sql (or single formula SQL)
    - filters list
    - time_column, default_grain
    - allowed_dimensions (map name -> SQL expression)
    - join paths
    - test SQL button
- Policy settings:
  - allowlisted tables
  - blocked columns
  - max joins
  - timeout
  - row limit default

3) Semantic layer
- Store schema/metrics/terms/policies in SQLite.
- Backend exposes CRUD APIs to manage these items.
- LangGraph uses this semantic layer to generate SQL and prevent hallucinations.

4) BI Analyst agent behavior
- Parse question: metric, timeframe, grain, dimension, comparison intent.
- Select metric via synonym/fuzzy match.
- If ambiguity high: ask 1 clarification question.
- Generate SQL using metric definition and schema constraints.
- Validate SQL:
  - only SELECT/WITH
  - deny DDL/DML
  - allowlist tables and columns
  - enforce LIMIT when applicable
  - enforce max joins and runtime
  - prevent selecting PII columns
- Execute SQL on MySQL with timeout.
- Analyze results and produce insights.
- If question is “why” (root cause): run investigation workflow:
  - trend query
  - breakdown by dimensions
  - identify top drivers
  - verify insights using evidence queries.
- Always produce evidence: each insight references an evidence query.
- Save runs, SQL logs, insight logs, and allow saving as reports.

5) Code quality
- clean architecture and modular code
- type hints everywhere
- pydantic models for API
- proper error handling and logging
- include .env.example
- include seeded sample data in SQLite and sample semantic layer entries.

Deliverables:
- Complete folder structure for backend and frontend
- All code files
- README with setup/run instructions
- Example screenshots mock description (text)
- Provide sample API payloads
- Include at least 3 example metrics:
  - revenue
  - productivity
  - utilization

Important:
- Do NOT hardcode MySQL schema; it must be configurable via UI.
- Provide default demo schema+metrics stored in SQLite.
- Add a minimal role system: admin vs user.

Start by generating the folder structure, then generate the full code for each file.