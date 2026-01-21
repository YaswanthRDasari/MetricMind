from sqlalchemy.orm import Session
from app.models.semantic import Metric, Term, TableMetadata
from app.models.api import MetricCreate
import json

class SemanticLayerService:
    def __init__(self, db: Session):
        self.db = db

    def get_metric(self, name: str) -> Metric:
        return self.db.query(Metric).filter(Metric.name == name).first()

    def list_metrics(self):
        return self.db.query(Metric).all()

    def create_metric(self, metric: MetricCreate):
        db_metric = Metric(
            name=metric.name,
            description=metric.description,
            numerator_sql=metric.numerator_sql,
            denominator_sql=metric.denominator_sql,
            filters_json=metric.filters_json,
            time_column=metric.time_column,
            default_grain=metric.default_grain
        )
        self.db.add(db_metric)
        self.db.commit()
        self.db.refresh(db_metric)
        return db_metric

    def seed_defaults(self):
        # 1. Revenue
        if not self.get_metric("revenue"):
            self.create_metric(MetricCreate(
                name="revenue",
                description="Total revenue from sales",
                numerator_sql="SUM(total_amount)",
                time_column="order_date",
                default_grain="month"
            ))
        
        # 2. Productivity
        if not self.get_metric("productivity"):
            self.create_metric(MetricCreate(
                name="productivity",
                description="Tasks completed per active hour",
                numerator_sql="COUNT(completed_tasks)",
                denominator_sql="SUM(active_hours)",
                time_column="work_date",
                default_grain="week"
            ))

        # 3. Utilization
        if not self.get_metric("utilization"):
            self.create_metric(MetricCreate(
                name="utilization",
                description="Resource usage percentage",
                numerator_sql="SUM(used_capacity)",
                denominator_sql="SUM(total_capacity)",
                time_column="usage_date",
                default_grain="day"
            ))
        
        # Seed Terms
        if not self.db.query(Term).filter(Term.term == "sales").first():
            self.db.add(Term(term="sales", synonyms_json=json.dumps(["revenue", "income", "bookings"]), definition="Money from orders"))
            self.db.commit()

        return True
