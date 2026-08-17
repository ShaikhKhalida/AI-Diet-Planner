from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.activity import ActivityRecord
from app.routes.auth import get_current_user
from app.models.user import User


router = APIRouter(
    prefix="/api/activity",
    tags=["Activity"]
)


class StepsSyncRequest(BaseModel):
    activity_date: date
    steps: int = Field(
        ge=0,
        description="Total steps recorded for the day"
    )
    source: str = "health_connect"


@router.post("/steps")
def sync_steps(
    data: StepsSyncRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Save or update the authenticated user's daily step count.
    """

    record = (
        db.query(ActivityRecord)
        .filter(
            ActivityRecord.user_id == current_user.user_id,
            ActivityRecord.activity_date == data.activity_date
        )
        .first()
    )

    if record:

        record.steps = data.steps
        record.source = data.source
        record.synced_at = datetime.utcnow()

    else:

        record = ActivityRecord(
            user_id=current_user.user_id,
            activity_date=data.activity_date,
            steps=data.steps,
            source=data.source,
            synced_at=datetime.utcnow()
        )

        db.add(record)

    db.commit()
    db.refresh(record)

    return {
        "message": "Steps synced successfully",
        "activity": {
            "id": record.id,
            "user_id": record.user_id,
            "date": record.activity_date.isoformat(),
            "steps": record.steps,
            "source": record.source,
            "synced_at": record.synced_at.isoformat()
        }
    }


@router.get("/today")
def get_today_activity(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Return today's activity for the authenticated user.
    """

    today = date.today()

    record = (
        db.query(ActivityRecord)
        .filter(
            ActivityRecord.user_id == current_user.user_id,
            ActivityRecord.activity_date == today
        )
        .first()
    )

    if not record:

        return {
            "user_id": current_user.user_id,
            "date": today.isoformat(),
            "steps": 0,
            "source": None,
            "synced_at": None
        }

    return {
        "user_id": current_user.user_id,
        "date": record.activity_date.isoformat(),
        "steps": record.steps,
        "source": record.source,
        "synced_at": record.synced_at.isoformat()
    }


@router.get("/history")
def get_activity_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Return daily activity history for the authenticated user.
    """

    records = (
        db.query(ActivityRecord)
        .filter(
            ActivityRecord.user_id == current_user.user_id
        )
        .order_by(
            ActivityRecord.activity_date.desc()
        )
        .limit(30)
        .all()
    )

    return {
        "user_id": current_user.user_id,
        "count": len(records),
        "activity": [
            {
                "date": record.activity_date.isoformat(),
                "steps": record.steps,
                "source": record.source,
                "synced_at": record.synced_at.isoformat()
            }
            for record in records
        ]
    }