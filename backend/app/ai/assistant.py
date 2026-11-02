import os
import json
from groq import Groq

GROQ_MODEL = "openai/gpt-oss-120b"


def compact_context(data, max_chars=1500):
    """Keep context small to avoid token limits."""

    try:
        if data is None:
            return "Not available"

        text = json.dumps(
            data,
            ensure_ascii=False,
            default=str
        )

        if len(text) > max_chars:
            text = text[:max_chars] + "... (trimmed)"

        return text

    except Exception:
        return str(data)[:max_chars]


def create_ai_response(
    user_message: str,
    profile: dict,
    nutrition: dict,
    diet_plan: dict,
    safety_context: dict,
    conversation_history: list | None = None,
):
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError("Groq API key is missing.")

    client = Groq(api_key=api_key)

    system_prompt = f"""
You are the AI Diet Assistant inside AI Diet Planner.

PERSONALITY:
- Friendly, intelligent and conversational.
- Give natural, helpful answers.
- Use simple English or Hindi based on the user's language.
- Understand follow-up questions.
- Avoid unnecessary lengthy responses.

USER PROFILE:
{compact_context(profile, 1000)}

NUTRITION INFORMATION:
{compact_context(nutrition, 1000)}

DIET PLAN SUMMARY:
{compact_context(diet_plan, 1500)}

SAFETY INFORMATION:
{compact_context(safety_context, 1000)}

RULES:
1. Consider allergies and medical conditions.
2. Never recommend starvation or extreme dieting.
3. Never prescribe medicines or diagnose diseases.
4. Never invent health information.
5. Give practical nutrition suggestions.
6. Do not claim to modify saved diet plans.
7. Recommend professional medical advice for medical diet decisions.
8. Answer general questions naturally.
9. If information is unavailable, say so clearly.
"""

    messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]

    # Limit conversation history
    if conversation_history:
        for item in conversation_history[-6:]:
            role = item.get("role", "user")
            content = item.get("content", "")

            if role in ("user", "assistant") and content:
                messages.append({
                    "role": role,
                    "content": str(content)[:700]
                })

    messages.append({
        "role": "user",
        "content": str(user_message)[:1500]
    })

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            max_completion_tokens=800
        )

        answer = response.choices[0].message.content

        if not answer:
            raise RuntimeError("AI returned an empty response.")

        return answer.strip()

    except Exception as error:
        if isinstance(error, RuntimeError):
            raise

        raise RuntimeError(f"AI Assistant error: {str(error)}")