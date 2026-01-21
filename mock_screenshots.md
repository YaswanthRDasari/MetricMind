# MetricMind Mock Screenshots

### 1. Chat Interface (Analyst View)
**Description**: A sleek, dark-mode chat interface with a glassmorphism sidebar.
- **Input**: "How did revenue trend last month compared to the previous one?"
- **Output**: 
  - A friendly text summary explaining the trend (e.g., "Revenue increased by 12%...").
  - **Tabs**:
    - **Summary**: The text explanation.
    - **Charts**: A line chart showing the two months.
    - **SQL**: The generated SQL query (`SELECT sum(amount) ...`) highlighted in green.
    - **Evidence**: A card showing "Evidence Query: Monthly Revenue" was executed.

### 2. Semantic Layer - Metric Builder
**Description**: A form-based UI to define business logic without code.
- A "Metric Name" field filled with "Customer Acquisition Cost".
- A "Numerator SQL" large text area with `SUM(marketing_spend)`.
- A "Denominator SQL" area with `COUNT(new_customers)`.
- A "Test SQL" button that glows when hovered.
- The design features neon-blue accents on specific active fields.

### 3. Schema Builder
**Description**: A grid layout of database tables.
- **Card**: "Orders" table card with columns listed (`id`, `amount`, `customer_id`).
- **Feature**: A small "Lock" icon next to `customer_id` indicating it is flagged as PII (Personally Identifiable Information).
- **Header**: "Schema Builder" in a gradient text style (Blue to Purple).
