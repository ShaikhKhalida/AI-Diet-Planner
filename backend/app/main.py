from dotenv import load_dotenv

load_dotenv()


from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.models.user import User
from app.models.profile import HealthProfile
from app.models.food import Food
from app.models.diet_plan import DietPlan
from app.routes.auth import router as auth_router
from app.routes.profile import router as profile_router
from app.routes.safety import router as safety_router
from app.routes.nutrition import router as nutrition_router
from app.routes.foods import router as foods_router
from app.routes.diet_plan import router as diet_plan_router
from app.routes.meal_replacement import router as meal_replacement_router
from app.routes.food_stats import router as food_stats_router
from app.routes.ai import router as ai_router
from app.models.conversation import ChatConversation, ChatMessage
from app.models.activity import ActivityRecord
from app.routes.activity import router as activity_router

Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="AI Diet Planner API",
    description="Personalized AI Diet & Wellness Platform",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173","http://localhost:5173","https://ai-diet-planner-six-olive.vercel.app","http://192.168.0.104:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(safety_router)
app.include_router(nutrition_router)
app.include_router(foods_router)
app.include_router(diet_plan_router)
app.include_router(meal_replacement_router)
app.include_router(food_stats_router)
app.include_router(ai_router)
app.include_router(activity_router)
def root():
    return {
        "message": "AI Diet Planner API is running",
        "status": "success"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "AI Diet Planner"
    }