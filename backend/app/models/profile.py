from sqlalchemy import Column, Integer, String, Float, Boolean, Text

from app.database import Base


class HealthProfile(Base):
    __tablename__ = "health_profiles"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        String(20),
        unique=True,
        index=True,
        nullable=False
    )

    age = Column(Integer, nullable=False)
    gender = Column(String(20), nullable=False)

    height_cm = Column(Float, nullable=False)
    weight_kg = Column(Float, nullable=False)
    target_weight_kg = Column(Float, nullable=False)

    goal = Column(String(30), nullable=False)
    activity_level = Column(String(30), nullable=False)

    diet_type = Column(String(30), nullable=False)

    food_preferences = Column(Text, nullable=True)
    allergies = Column(Text, nullable=True)
    medical_conditions = Column(Text, nullable=True)

    has_diabetes = Column(Boolean, default=False)
    has_hypertension = Column(Boolean, default=False)
    has_thyroid = Column(Boolean, default=False)

    recent_surgery = Column(Boolean, default=False)
    surgery_details = Column(Text, nullable=True)

    exercise_frequency = Column(String(30), nullable=True)
    sleep_hours = Column(Float, nullable=True)