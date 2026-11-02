import uuid
import json

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.profile import HealthProfile
from app.models.user import User
from app.models.conversation import ChatConversation, ChatMessage
from app.models.diet_plan import DietPlan

from app.routes.auth import get_current_user
from app.routes.diet_plan import create_profile_signature

from app.nutrition.calculator import calculate_nutrition_profile
from app.ai.assistant import create_ai_response


router = APIRouter(
    prefix="/api/ai",
    tags=["AI Assistant"]
)


class AIChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    conversation_id: str | None = None


@router.post("/chat")
def chat_with_ai(
    data: AIChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    message_text = data.message.strip()

    if not message_text:
        raise HTTPException(
            status_code=400,
            detail="Please enter a message."
        )

    # --------------------------------------------------
    # 1. GET USER PROFILE
    # --------------------------------------------------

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
            detail="Please create your health profile first."
        )

    try:

        # --------------------------------------------------
        # 2. GET OR CREATE CONVERSATION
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

            conversation = ChatConversation(
                conversation_id=(
                    "CHAT-" + str(uuid.uuid4())[:8].upper()
                ),
                user_id=current_user.user_id,
                title=message_text[:60]
            )

            db.add(conversation)
            db.commit()
            db.refresh(conversation)

        # --------------------------------------------------
        # 3. LOAD ONLY LATEST 20 MESSAGES
        # --------------------------------------------------

        previous_messages = (
            db.query(ChatMessage)
            .filter(
                ChatMessage.conversation_id
                == conversation.conversation_id,
                ChatMessage.user_id
                == current_user.user_id
            )
            .order_by(
                ChatMessage.created_at.desc()
            )
            .limit(20)
            .all()
        )

        # Reverse to maintain chronological order.
        previous_messages.reverse()

        conversation_history = [
            {
                "role": msg.role,
                "content": msg.content
            }
            for msg in previous_messages
        ]

        # --------------------------------------------------
        # 4. NUTRITION CALCULATION
        # --------------------------------------------------

        nutrition = calculate_nutrition_profile(profile)

        # --------------------------------------------------
        # 5. RETRIEVE SAVED DIET PLAN
        # --------------------------------------------------

        diet_plan = None

        profile_signature = create_profile_signature(
            profile
        )

        saved_plan = (
            db.query(DietPlan)
            .filter(
                DietPlan.user_id == current_user.user_id
            )
            .first()
        )

        if saved_plan:

            # Only use the plan if the profile is unchanged.
            if (
                saved_plan.profile_signature
                == profile_signature
            ):

                try:

                    diet_plan = json.loads(
                        saved_plan.plan_data
                    )

                except (
                    json.JSONDecodeError,
                    TypeError
                ):

                    diet_plan = None

        # Important:
        # Never regenerate the 7-day plan inside chatbot.
        # If no valid saved plan exists, AI works without it.

        # --------------------------------------------------
        # 6. SAFETY CONTEXT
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
        # 7. USER PROFILE CONTEXT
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
        # 8. GENERATE AI RESPONSE
        # --------------------------------------------------

        answer = create_ai_response(
            user_message=message_text,
            profile=profile_context,
            nutrition=nutrition,
            diet_plan=diet_plan,
            safety_context=safety_context,
            conversation_history=conversation_history,
        )

        if not answer or not answer.strip():
            raise RuntimeError(
                "AI returned an empty response."
            )

        # --------------------------------------------------
        # 9. SAVE CONVERSATION
        # --------------------------------------------------

        user_message = ChatMessage(
            conversation_id=conversation.conversation_id,
            user_id=current_user.user_id,
            role="user",
            content=message_text
        )

        assistant_message = ChatMessage(
            conversation_id=conversation.conversation_id,
            user_id=current_user.user_id,
            role="assistant",
            content=answer
        )

        db.add(user_message)
        db.add(assistant_message)

        db.commit()

        # --------------------------------------------------
        # 10. RESPONSE
        # --------------------------------------------------

        return {
            "conversation_id": conversation.conversation_id,
            "message": message_text,
            "response": answer,
            "user": {
                "user_id": current_user.user_id,
                "username": current_user.username,
            }
        }

    except HTTPException:
        db.rollback()
        raise

    except ValueError as error:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError as error:
        db.rollback()

        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Something went wrong. Please try again."
        )