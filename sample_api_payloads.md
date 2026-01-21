# MetricMind API Sample Payloads

## 1. Chat Request
**Endpoint**: `POST /api/v1/chat`

```json
{
  "message": "What is the productivity trend for the last 3 months?",
  "session_id": "session_123"
}
```

## 2. Chat Response
```json
{
  "response": "Productivity has been steadily increasing over the last 3 months, with a 5% jump in March.",
  "sql": "SELECT date, COUNT(tasks)/SUM(hours) as productivity FROM tasks GROUP BY date ORDER BY date DESC LIMIT 3",
  "data": [
    { "date": "2024-03-01", "productivity": 1.2 },
    { "date": "2024-02-01", "productivity": 1.15 },
    { "date": "2024-01-01", "productivity": 1.1 }
  ],
  "evidence": [
    { "sql": "SELECT ...", "query_type": "trend_analysis" }
  ]
}
```

## 3. Create Metric
**Endpoint**: `POST /api/v1/metrics`

```json
{
  "name": "churn_rate",
  "description": "Percentage of customers lost",
  "numerator_sql": "COUNT(churned_users)",
  "denominator_sql": "COUNT(total_users)",
  "filters_json": "[]",
  "time_column": "churn_date",
  "default_grain": "month"
}
```

## 4. List Metrics
**Endpoint**: `GET /api/v1/metrics`
```json
[
  {
    "id": 1,
    "name": "revenue",
    "description": "Total revenue from sales",
    "numerator_sql": "SUM(total_amount)",
    "denominator_sql": null,
    "default_grain": "month"
  }
]
```
