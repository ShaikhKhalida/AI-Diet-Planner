from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime

from app.database import Base


class DietPlan(Base):
    __tablename__ = "diet_plans"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        String(20),
        unique=True,
        index=True,
        nullable=False
    )

    plan_type = Column(
        String(50),
        nullable=False,
        default="7_day_personalized_plan"
    )

    plan_data = Column(
        Text,
        nullable=False
    )

    profile_signature = Column(
        String(255),
        nullable=True
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )