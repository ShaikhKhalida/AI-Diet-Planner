import { useEffect, useMemo, useState } from "react";
import { motion } from "framer-motion";
import {
  ArrowLeft,
  CalendarDays,
  Flame,
  Wheat,
  Dumbbell,
  Droplets,
  ShieldCheck,
  Utensils,
  ChevronDown,
  LoaderCircle,
} from "lucide-react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";
import "./DietPlan.css";

function formatNumber(value) {
  if (value === null || value === undefined || value === "") {
    return "--";
  }

  const number = Number(value);

  if (Number.isNaN(number)) {
    return value;
  }

  return Number.isInteger(number)
    ? number.toLocaleString()
    : number.toFixed(1);
}

function getMealIcon(mealName) {
  const name = mealName.toLowerCase();

  if (name.includes("breakfast")) return "🌅";
  if (name.includes("morning")) return "🍎";
  if (name.includes("lunch")) return "☀️";
  if (name.includes("evening")) return "🥜";
  if (name.includes("dinner")) return "🌙";

  return "🍽️";
}

function MealCard({ meal }) {
  const [open, setOpen] = useState(true);

  const nutrition = meal?.nutrition || {};
  const foods = meal?.foods || [];

  return (
    <motion.article
      className="diet-meal-card"
      initial={{ opacity: 0, y: 18 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.45 }}
    >
      <button
        className="diet-meal-header"
        onClick={() => setOpen((value) => !value)}
        type="button"
      >
        <div className="diet-meal-title">
          <div className="diet-meal-icon">
            {getMealIcon(meal?.meal || "")}
          </div>

          <div>
            <span>MEAL</span>
            <h3>{meal?.meal || "Meal"}</h3>
          </div>
        </div>

        <div className="diet-meal-summary">
          <div>
            <strong>{formatNumber(nutrition.calories)}</strong>
            <span>kcal</span>
          </div>

          <div>
            <strong>{formatNumber(nutrition.protein_g)}g</strong>
            <span>protein</span>
          </div>

          <ChevronDown
            size={20}
            className={open ? "meal-chevron open" : "meal-chevron"}
          />
        </div>
      </button>

      {open && (
        <div className="diet-meal-body">
          <div className="food-list">
            {foods.length > 0 ? (
              foods.map((food, index) => (
                <div className="food-row" key={`${food.id}-${index}`}>
                  <div className="food-main">
                    <div className="food-dot">
                      <Utensils size={14} />
                    </div>

                    <div>
                      <strong>{food.name}</strong>
                      <span>
                        {formatNumber(food?.serving?.amount_g)} g
                      </span>
                    </div>
                  </div>

                  <div className="food-nutrition">
                    <span>
                      {formatNumber(food?.nutrition?.calories)} kcal
                    </span>

                    <span>
                      P {formatNumber(food?.nutrition?.protein_g)}g
                    </span>
                  </div>
                </div>
              ))
            ) : (
              <p className="empty-meal">No food items available.</p>
            )}
          </div>

          <div className="meal-macros">
            <div>
              <span>Calories</span>
              <strong>{formatNumber(nutrition.calories)} kcal</strong>
            </div>

            <div>
              <span>Protein</span>
              <strong>{formatNumber(nutrition.protein_g)} g</strong>
            </div>

            <div>
              <span>Carbs</span>
              <strong>
                {formatNumber(nutrition.carbohydrates_g)} g
              </strong>
            </div>

            <div>
              <span>Fat</span>
              <strong>{formatNumber(nutrition.fat_g)} g</strong>
            </div>
          </div>
        </div>
      )}
    </motion.article>
  );
}

export default function DietPlan() {
  const navigate = useNavigate();

  const [plan, setPlan] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [selectedDay, setSelectedDay] = useState(0);

  useEffect(() => {
  let mounted = true;

  async function loadPlan() {
    try {
      setLoading(true);
      setError("");

      // Use the already generated plan when navigating
      // between Dashboard and the 7-Day Plan.
      const cachedPlan = sessionStorage.getItem(
        "ai_diet_plan_cache"
      );

      if (cachedPlan) {
        try {
          const parsedPlan = JSON.parse(cachedPlan);

          if (parsedPlan) {
            if (mounted) {
              setPlan(parsedPlan);
              setLoading(false);
            }

            return;
          }
        } catch (cacheError) {
          console.warn(
            "Invalid cached diet plan. Loading a fresh plan."
          );

          sessionStorage.removeItem(
            "ai_diet_plan_cache"
          );
        }
      }

      // No cached plan — generate/load it from backend.
      const response = await api.get(
        "/api/diet-plan/7-day"
      );

      if (!mounted) return;

      const generatedPlan =
        response.data?.plan || null;

      setPlan(generatedPlan);

      // Save it for fast navigation.
      if (generatedPlan) {
        sessionStorage.setItem(
          "ai_diet_plan_cache",
          JSON.stringify(generatedPlan)
        );
      }
    } catch (err) {
      console.error(
        "Diet plan loading error:",
        err
      );

      if (mounted) {
        setError(
          err?.response?.data?.detail ||
            "Unable to load your personalized diet plan."
        );
      }
    } finally {
      if (mounted) {
        setLoading(false);
      }
    }
  }

  loadPlan();

  return () => {
    mounted = false;
  };
}, []);

  const days = plan?.days || [];

  const currentDay = days[selectedDay];

  const targets = useMemo(
    () => plan?.targets || {},
    [plan]
  );

  if (loading) {
    return (
      <div className="diet-plan-page diet-plan-loading-page">
        <div className="diet-loading-orb">
          <LoaderCircle size={34} className="loading-spin" />
        </div>

        <h2>Creating your personalized meal plan</h2>

        <p>
          Our nutrition engine is selecting meals based on your
          profile, goals and safety requirements.
        </p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="diet-plan-page diet-error-page">
        <div className="diet-error-card">
          <ShieldCheck size={30} />

          <h2>Unable to load your plan</h2>

          <p>{error}</p>

          <button
            className="diet-primary-button"
            onClick={() => navigate("/dashboard")}
          >
            Back to Dashboard
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="diet-plan-page">
      <div className="diet-page-glow glow-one" />
      <div className="diet-page-glow glow-two" />

      <main className="diet-plan-content">
        <motion.header
          className="diet-plan-header"
          initial={{ opacity: 0, y: 18 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <button
            className="back-button"
            onClick={() => navigate("/dashboard")}
            type="button"
          >
            <ArrowLeft size={18} />
            Dashboard
          </button>

          <div className="diet-eyebrow">
            <SparklesIcon />
            PERSONALIZED NUTRITION
          </div>

          <h1>Your 7-Day Diet Plan</h1>

          <p>
            A personalized nutrition plan generated from your
            profile, goals, dietary preferences and safety settings.
          </p>
        </motion.header>

        <section className="target-grid">
          <div className="target-card">
            <div className="target-icon">
              <Flame size={21} />
            </div>

            <span>CALORIES</span>
            <strong>
              {formatNumber(targets.calories_per_day)}
            </strong>
            <small>kcal / day</small>
          </div>

          <div className="target-card">
            <div className="target-icon">
              <Dumbbell size={21} />
            </div>

            <span>PROTEIN</span>
            <strong>
              {formatNumber(targets.protein_g_per_day)}
            </strong>
            <small>g / day</small>
          </div>

          <div className="target-card">
            <div className="target-icon">
              <Wheat size={21} />
            </div>

            <span>CARBS</span>
            <strong>
              {formatNumber(targets.carbohydrates_g_per_day)}
            </strong>
            <small>g / day</small>
          </div>

          <div className="target-card">
            <div className="target-icon">
              <Droplets size={21} />
            </div>

            <span>FAT</span>
            <strong>
              {formatNumber(targets.fat_g_per_day)}
            </strong>
            <small>g / day</small>
          </div>
        </section>

        {days.length > 0 && (
          <section className="days-section">
            <div className="section-title-row">
              <div>
                <span className="section-kicker">
                  YOUR WEEK
                </span>
                <h2>Choose a day</h2>
              </div>

              <CalendarDays size={22} />
            </div>

            <div className="day-selector">
              {days.map((day, index) => (
                <button
                  key={day.day}
                  type="button"
                  className={
                    selectedDay === index
                      ? "day-button active"
                      : "day-button"
                  }
                  onClick={() => setSelectedDay(index)}
                >
                  <span>DAY {index + 1}</span>
                  <strong>{day.day}</strong>
                </button>
              ))}
            </div>
          </section>
        )}

        {currentDay && (
          <motion.section
            className="selected-day-section"
            key={currentDay.day}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
          >
            <div className="selected-day-heading">
              <div>
                <span className="section-kicker">
                  PERSONALIZED MEALS
                </span>

                <h2>{currentDay.day}</h2>
              </div>

              <div className="day-total">
                <Flame size={17} />

                <strong>
                  {formatNumber(
                    currentDay?.daily_totals?.calories
                  )}
                </strong>

                <span>kcal</span>
              </div>
            </div>

            <div className="meal-stack">
              {(currentDay.meals || []).map((meal, index) => (
                <MealCard
                  key={`${meal.meal}-${index}`}
                  meal={meal}
                />
              ))}
            </div>

            <div className="daily-total-card">
              <div>
                <span>DAILY TOTAL</span>
                <strong>
                  {formatNumber(
                    currentDay?.daily_totals?.calories
                  )}{" "}
                  kcal
                </strong>
              </div>

              <div>
                <span>PROTEIN</span>
                <strong>
                  {formatNumber(
                    currentDay?.daily_totals?.protein_g
                  )}{" "}
                  g
                </strong>
              </div>

              <div>
                <span>CARBS</span>
                <strong>
                  {formatNumber(
                    currentDay?.daily_totals?.carbohydrates_g
                  )}{" "}
                  g
                </strong>
              </div>

              <div>
                <span>FAT</span>
                <strong>
                  {formatNumber(
                    currentDay?.daily_totals?.fat_g
                  )}{" "}
                  g
                </strong>
              </div>
            </div>
          </motion.section>
        )}

        {plan?.safety?.flags?.length > 0 && (
          <section className="diet-safety-card">
            <ShieldCheck size={23} />

            <div>
              <span>SAFETY NOTICE</span>

              {plan.safety.flags.map((flag, index) => (
                <p key={index}>{flag}</p>
              ))}
            </div>
          </section>
        )}

        {plan?.disclaimer && (
          <p className="diet-disclaimer">
            {plan.disclaimer}
          </p>
        )}
      </main>
    </div>
  );
}

function SparklesIcon() {
  return (
    <span className="sparkles-icon">
      ✦
    </span>
  );
}