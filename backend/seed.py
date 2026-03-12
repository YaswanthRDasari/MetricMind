"""Database seed script – initializes SQLite with demo users, metrics, schema, and policies."""
import os
import sys

# Ensure backend/ is on path
sys.path.insert(0, os.path.dirname(__file__))

from passlib.context import CryptContext
from sqlalchemy.orm import Session

from database import Base, sqlite_engine, SqliteSession
from models.auth import User
from models.semantic import (
    SemanticTable, SemanticColumn, SemanticJoin,
    SemanticMetric, SemanticTerm, Policy, MySQLConnection,
)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def seed():
    print("Creating database tables...")
    Base.metadata.create_all(bind=sqlite_engine)

    db: Session = SqliteSession()

    try:
        # ── Users ──────────────────────────────────────────────────────────────
        if not db.query(User).first():
            admin = User(
                username="admin",
                email="admin@metricmind.io",
                hashed_password=pwd_context.hash("admin123"),
                role="admin",
            )
            user = User(
                username="analyst",
                email="analyst@metricmind.io",
                hashed_password=pwd_context.hash("analyst123"),
                role="user",
            )
            db.add_all([admin, user])
            db.commit()
            print("[OK] Users seeded (admin / analyst)")

        # ── Policy ─────────────────────────────────────────────────────────────
        if not db.query(Policy).first():
            policy = Policy(
                allowlisted_tables=["orders", "products", "employees", "tasks", "resources", "customers"],
                blocked_columns=["customers.ssn", "employees.salary_raw", "employees.national_id"],
                max_joins=5,
                timeout_seconds=30,
                row_limit_default=1000,
            )
            db.add(policy)
            db.commit()
            print("[OK] Default policy seeded")

        # ── MySQL Connection (demo placeholder) ────────────────────────────────
        if not db.query(MySQLConnection).first():
            conn = MySQLConnection(
                name="Demo Analytics DB",
                host="localhost",
                port=3306,
                user="root",
                password="password",
                database="demo_analytics",
                is_default=True,
            )
            db.add(conn)
            db.commit()
            print("[OK] Demo MySQL connection seeded (update credentials in the UI)")

        # ── Semantic Tables ────────────────────────────────────────────────────
        if not db.query(SemanticTable).first():
            tables_data = [
                {
                    "name": "orders",
                    "description": "Customer orders / transactions",
                    "columns": [
                        {"name": "id", "data_type": "INT", "description": "Order ID"},
                        {"name": "customer_id", "data_type": "INT", "description": "Customer FK"},
                        {"name": "product_id", "data_type": "INT", "description": "Product FK"},
                        {"name": "amount", "data_type": "DECIMAL", "description": "Order amount (USD)"},
                        {"name": "status", "data_type": "VARCHAR", "description": "Order status (completed/pending/cancelled)"},
                        {"name": "region", "data_type": "VARCHAR", "description": "Sales region"},
                        {"name": "created_at", "data_type": "DATETIME", "description": "Order timestamp"},
                    ],
                },
                {
                    "name": "products",
                    "description": "Product catalog",
                    "columns": [
                        {"name": "id", "data_type": "INT"},
                        {"name": "name", "data_type": "VARCHAR"},
                        {"name": "category", "data_type": "VARCHAR"},
                        {"name": "unit_price", "data_type": "DECIMAL"},
                    ],
                },
                {
                    "name": "customers",
                    "description": "Customer master",
                    "columns": [
                        {"name": "id", "data_type": "INT"},
                        {"name": "name", "data_type": "VARCHAR"},
                        {"name": "email", "data_type": "VARCHAR"},
                        {"name": "ssn", "data_type": "VARCHAR", "is_pii": True, "is_blocked": True, "description": "SSN [PII]"},
                        {"name": "segment", "data_type": "VARCHAR"},
                    ],
                },
                {
                    "name": "employees",
                    "description": "Employee master",
                    "columns": [
                        {"name": "id", "data_type": "INT"},
                        {"name": "name", "data_type": "VARCHAR"},
                        {"name": "department", "data_type": "VARCHAR"},
                        {"name": "national_id", "data_type": "VARCHAR", "is_pii": True, "is_blocked": True},
                        {"name": "salary_raw", "data_type": "DECIMAL", "is_blocked": True},
                        {"name": "hire_date", "data_type": "DATE"},
                    ],
                },
                {
                    "name": "tasks",
                    "description": "Employee tasks / work items",
                    "columns": [
                        {"name": "id", "data_type": "INT"},
                        {"name": "employee_id", "data_type": "INT"},
                        {"name": "tasks_completed", "data_type": "INT"},
                        {"name": "task_date", "data_type": "DATE"},
                        {"name": "status", "data_type": "VARCHAR"},
                    ],
                },
                {
                    "name": "resources",
                    "description": "Resource allocation / capacity",
                    "columns": [
                        {"name": "id", "data_type": "INT"},
                        {"name": "resource_name", "data_type": "VARCHAR"},
                        {"name": "resource_type", "data_type": "VARCHAR"},
                        {"name": "hours_used", "data_type": "DECIMAL"},
                        {"name": "hours_available", "data_type": "DECIMAL"},
                        {"name": "period_date", "data_type": "DATE"},
                    ],
                },
            ]

            for tdata in tables_data:
                tbl = SemanticTable(name=tdata["name"], description=tdata.get("description"))
                db.add(tbl)
                db.flush()
                for cdata in tdata.get("columns", []):
                    col = SemanticColumn(
                        table_id=tbl.id,
                        name=cdata["name"],
                        data_type=cdata.get("data_type"),
                        description=cdata.get("description"),
                        is_pii=cdata.get("is_pii", False),
                        is_blocked=cdata.get("is_blocked", False),
                    )
                    db.add(col)

            db.commit()
            print("[OK] Semantic tables + columns seeded")

        # ── Joins ──────────────────────────────────────────────────────────────
        if not db.query(SemanticJoin).first():
            joins = [
                SemanticJoin(left_table="orders", right_table="products",
                             join_condition="orders.product_id = products.id", join_type="LEFT"),
                SemanticJoin(left_table="orders", right_table="customers",
                             join_condition="orders.customer_id = customers.id", join_type="LEFT"),
                SemanticJoin(left_table="tasks", right_table="employees",
                             join_condition="tasks.employee_id = employees.id", join_type="LEFT"),
            ]
            db.add_all(joins)
            db.commit()
            print("[OK] Semantic joins seeded")

        # ── Metrics ────────────────────────────────────────────────────────────
        if not db.query(SemanticMetric).first():
            metrics = [
                SemanticMetric(
                    name="Revenue",
                    description="Total net revenue from completed orders",
                    version="1.0",
                    numerator_sql="SUM(orders.amount)",
                    denominator_sql=None,
                    formula_sql=None,
                    filters=[{"column": "orders.status", "operator": "=", "value": "completed"}],
                    time_column="orders.created_at",
                    default_grain="month",
                    allowed_dimensions={
                        "region": "orders.region",
                        "product_category": "products.category",
                        "customer_segment": "customers.segment",
                    },
                    join_paths=[
                        "orders LEFT JOIN products ON orders.product_id = products.id",
                        "orders LEFT JOIN customers ON orders.customer_id = customers.id",
                    ],
                    synonyms=["sales", "income", "earnings", "revenue", "total revenue", "net revenue"],
                ),
                SemanticMetric(
                    name="Productivity",
                    description="Average tasks completed per employee",
                    version="1.0",
                    numerator_sql="SUM(tasks.tasks_completed)",
                    denominator_sql="COUNT(DISTINCT tasks.employee_id)",
                    formula_sql=None,
                    filters=[{"column": "tasks.status", "operator": "=", "value": "done"}],
                    time_column="tasks.task_date",
                    default_grain="week",
                    allowed_dimensions={
                        "department": "employees.department",
                    },
                    join_paths=["tasks LEFT JOIN employees ON tasks.employee_id = employees.id"],
                    synonyms=["productivity", "output", "tasks per employee", "efficiency", "throughput"],
                ),
                SemanticMetric(
                    name="Utilization",
                    description="Resource utilization rate as a percentage of available capacity",
                    version="1.0",
                    numerator_sql=None,
                    denominator_sql=None,
                    formula_sql="SUM(resources.hours_used) / NULLIF(SUM(resources.hours_available), 0) * 100",
                    filters=[],
                    time_column="resources.period_date",
                    default_grain="month",
                    allowed_dimensions={
                        "resource_type": "resources.resource_type",
                        "resource_name": "resources.resource_name",
                    },
                    join_paths=[],
                    synonyms=["utilization", "capacity utilization", "usage rate", "resource usage", "utilisation"],
                ),
            ]
            db.add_all(metrics)
            db.commit()
            print("[OK] 3 metrics seeded (Revenue, Productivity, Utilization)")

        # ── Terms / Synonyms ───────────────────────────────────────────────────
        if not db.query(SemanticTerm).first():
            terms = [
                SemanticTerm(
                    term="Completed Order",
                    definition="An order where payment was received and goods/services were delivered.",
                    synonyms=["completed transaction", "successful order", "paid order"],
                ),
                SemanticTerm(
                    term="Active Employee",
                    definition="An employee currently on payroll and not on leave.",
                    synonyms=["current employee", "active staff"],
                ),
                SemanticTerm(
                    term="Reporting Period",
                    definition="The time window for which metrics are aggregated.",
                    synonyms=["period", "time range", "date range"],
                ),
            ]
            db.add_all(terms)
            db.commit()
            print("[OK] Business terms seeded")

        print("\n[SUCCESS] Seed complete! Login: admin/admin123 or analyst/analyst123")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
