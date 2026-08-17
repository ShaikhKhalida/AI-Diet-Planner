import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.profile import HealthProfile
from app.models.user import User
from app.models.conversation import ChatConversation, ChatMessage
from app.routes.auth import get_current_user
from app.nutrition.calculator import calculate_nutrition_profile
from app.services.diet_planner import generate_7_day_plan
from app.ai.assistant import create_ai_response


router = APIRouter(
    prefix="/api/ai",
    tags=["AI Assistant"]
)


class AIChatRequest(BaseModel):
    message: str
    conversation_id: str | None = None


@router.post("/chat")
def chat_with_ai(
    data: AIChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = (
        db.query(HealthProfile)
        .filter(
            HealthProfile.user_id == current_user.user_id
        )
        .first()
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail=(
                "Health profile not found. "
                "Please create your health profile first."
            )
        )

    try:
        # --------------------------------------------------
        # 1. Get or create conversation
        # --------------------------------------------------

        conversation = None

        if data.conversation_id:
            conversation = (
                db.query(ChatConversation)
                .filter(
                    ChatConversation.conversation_id
                    == data.conversation_id,
                    ChatConversation.user_id
                    == current_user.user_id
                )
                .first()
            )

            if not conversation:
                raise HTTPException(
                    status_code=404,
                    detail="Conversation not found."
                )

        if not conversation:
            conversation_id = "CHAT-" + str(uuid.uuid4())[:8].upper()

            conversation = ChatConversation(
                conversation_id=conversation_id,
                user_id=current_user.user_id,
                title=data.message[:60]
            )

            db.add(conversation)
            db.commit()
            db.refresh(conversation)

        # --------------------------------------------------
        # 2. Load previous conversation messages
        # --------------------------------------------------

        previous_messages = (
            db.query(ChatMessage)
            .filter(
                ChatMessage.conversation_id
                == conversation.conversation_id,
                ChatMessage.user_id
                == current_user.user_id
            )
            .order_by(ChatMessage.created_at.asc())
            .all()
        )

        # Keep the most recent 20 messages for context.
        previous_messages = previous_messages[-20:]

        conversation_history = [
            {
                "role": message.role,
                "content": message.content
            }
            for message in previous_messages
        ]

        # --------------------------------------------------
        # 3. Nutrition context
        # --------------------------------------------------

        nutrition = calculate_nutrition_profile(profile)

        # --------------------------------------------------
        # 4. Current diet plan
        # --------------------------------------------------

        diet_plan = generate_7_day_plan(
            db=db,
            profile=profile
        )

        # --------------------------------------------------
        # 5. Safety context
        # --------------------------------------------------

        safety_context = {
            "has_diabetes": profile.has_diabetes,
            "has_hypertension": profile.has_hypertension,
            "has_thyroid": profile.has_thyroid,
            "recent_surgery": profile.recent_surgery,
            "surgery_details": profile.surgery_details,
            "allergies": profile.allergies,
            "medical_conditions": profile.medical_conditions,
        }

        # --------------------------------------------------
        # 6. User profile context
        # --------------------------------------------------

        profile_context = {
            "age": profile.age,
            "gender": profile.gender,
            "height_cm": profile.height_cm,
            "weight_kg": profile.weight_kg,
            "target_weight_kg": profile.target_weight_kg,
            "goal": profile.goal,
            "activity_level": profile.activity_level,
            "diet_type": profile.diet_type,
            "food_preferences": profile.food_preferences,
            "allergies": profile.allergies,
            "medical_conditions": profile.medical_conditions,
            "has_diabetes": profile.has_diabetes,
            "has_hypertension": profile.has_hypertension,
            "has_thyroid": profile.has_thyroid,
            "recent_surgery": profile.recent_surgery,
            "surgery_details": profile.surgery_details,
            "exercise_frequency": profile.exercise_frequency,
            "sleep_hours": profile.sleep_hours,
        }

        # --------------------------------------------------
        # 7. Ask local AI
        # --------------------------------------------------

        answer = create_ai_response(
            user_message=data.message,
            profile=profile_context,
            nutrition=nutrition,
            diet_plan=diet_plan,
            safety_context=safety_context,
            conversation_history=conversation_history,
        )

        # --------------------------------------------------
        # 8. Save user message
        # --------------------------------------------------

        user_message = ChatMessage(
            conversation_id=conversation.conversation_id,
            user_id=current_user.user_id,
            role="user",
            content=data.message
        )

        db.add(user_message)

        # --------------------------------------------------
        # 9. Save AI response
        # --------------------------------------------------

        assistant_message = ChatMessage(
            conversation_id=conversation.conversation_id,
            user_id=current_user.user_id,
            role="assistant",
            content=answer
        )

        db.add(assistant_message)

        db.commit()

        # --------------------------------------------------
        # 10. Return response
        # --------------------------------------------------

        return {
            "conversation_id": conversation.conversation_id,
            "message": data.message,
            "response": answer,
            "user": {
                "user_id": current_user.user_id,
                "username": current_user.username,
            }
        }

    except ValueError as error:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )