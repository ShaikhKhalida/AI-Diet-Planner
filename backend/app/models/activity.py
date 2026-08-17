from datetime import date, datetime

from sqlalchemy import Column, Date, DateTime, Integer, String, UniqueConstraint

from app.database import Base


class ActivityRecord(Base):
    __tablename__ = "activity_records"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        String(20),
        nullable=False,
        index=True
    )

    activity_date = Column(
        Date,
        nullable=False,
        index=True
    )

    steps = Column(
        Integer,
        default=0,
        nullable=False
    )

    source = Column(
        String(50),
        default="health_connect",
        nullable=False
    )

    synced_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "activity_date",
            name="uq_activity_user_date"
        ),
    )