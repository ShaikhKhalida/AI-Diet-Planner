import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import {
  Activity,
  ArrowUpRight,
  Bot,
  CalendarDays,
  ChevronRight,
  LogOut,
  UserRound,
  LayoutDashboard,
  CalendarRange,
  Flame,
  HeartPulse,
  ShieldCheck,
  Sparkles,
  Target,
  TrendingUp,
  Utensils,
  Waves,
  Weight,
} from "lucide-react";

import api from "../services/api";
import "./Dashboard.css";
import { useAuth } from "../context/AuthContext";



function formatNumber(value) {
  if (value === null || value === undefined || value === "") {
    return "—";
  }

  const number = Number(value);

  if (Number.isNaN(number)) {
    return "—";
  }

  return Number.isInteger(number)
    ? number.toLocaleString()
    : number.toFixed(1);
}

function getTodayName() {
  return new Date().toLocaleDateString("en-US", {
    weekday: "long",
  });
}

function getTodayDate() {
  return new Date().toLocaleDateString("en-US", {
    month: "long",
    day: "numeric",
  });
}

function getMealIcon(mealName = "") {
  const name = mealName.toLowerCase();

  if (name.includes("breakfast")) return "🌅";
  if (name.includes("morning")) return "🍃";
  if (name.includes("lunch")) return "☀️";
  if (name.includes("evening")) return "🌰";
  if (name.includes("dinner")) return "🌙";

  return "✦";
}

const easeLux = [0.22, 1, 0.36, 1];

const containerReveal = {
  hidden: {},
  show: {
    transition: {
      staggerChildren: 0.09,
      delayChildren: 0.05,
    },
  },
};

const itemReveal = {
  hidden: {
    opacity: 0,
    y: 22,
  },
  show: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.7,
      ease: easeLux,
    },
  },
};

function ProgressBar({ value, delay = 0 }) {
  return (
    <div className="progress-track">
      <motion.div
        className="progress-fill"
        initial={{ width: 0 }}
        animate={{
          width: `${Math.min(Math.max(value, 0), 100)}%`,
        }}
        transition={{
          duration: 1.1,
          ease: easeLux,
          delay,
        }}
      >
        <span className="progress-shimmer" />
      </motion.div>
    </div>
  );
}

/*
  Fallback food selector.

  The 7-day planner remains the primary source.
  If a generated meal has no foods, we use the
  existing /api/foods data so the Dashboard can
  still show an actual food name.
*/
function getFallbackFood(mealName, foods, usedFoodIds = []) {
  if (!Array.isArray(foods) || foods.length === 0) {
    return null;
  }

  const name = String(mealName || "").toLowerCase();

  let keywords = [];

  if (name.includes("breakfast")) {
    keywords = ["breakfast"];
  } else if (
    name.includes("morning") ||
    name.includes("evening") ||
    name.includes("snack")
  ) {
    keywords = ["snack"];
  } else if (name.includes("lunch")) {
    keywords = ["lunch"];
  } else if (name.includes("dinner")) {
    keywords = ["dinner"];
  }

  const unusedFoods = foods.filter(
    (food) => !usedFoodIds.includes(food?.id)
  );

  const pool =
    unusedFoods.length > 0 ? unusedFoods : foods;

  const matchingFoods = pool.filter((food) => {
    const category = String(
      food?.category || ""
    ).toLowerCase();

    const tags = String(
      food?.tags || ""
    ).toLowerCase();

    return keywords.some(
      (keyword) =>
        category.includes(keyword) ||
        tags.includes(keyword)
    );
  });

  if (matchingFoods.length > 0) {
    return matchingFoods[0];
  }

  return pool[0] || null;
}

function getFoodCalories(food) {
  if (!food) return null;

  return (
    food?.nutrition?.calories ??
    food?.calories ??
    null
  );
}

function getFoodName(food) {
  if (!food) return null;

  return (
    food?.name ||
    food?.food_name ||
    food?.title ||
    null
  );
}

export default function Dashboard() {
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const [profile, setProfile] = useState(null);
  const [nutrition, setNutrition] = useState(null);
  const [dietPlan, setDietPlan] = useState(null);
  const [availableFoods, setAvailableFoods] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

    useEffect(() => {
    let mounted = true;

    async function loadDashboard() {
      try {
        setLoading(true);
        setError("");

        // First check whether the logged-in user has completed
        // their health profile.
        let profileResponse;

        try {
          profileResponse = await api.get("/api/profile");
        } catch (profileError) {
          console.error("Profile loading error:", profileError);

          // A new account does not have a health profile yet.
          // Send the user to profile setup instead of showing
          // a dashboard error.
          if (profileError?.response?.status === 404) {
            navigate("/profile-setup", { replace: true });
            return;
          }

          throw profileError;
        }

        if (!mounted) return;

        // Profile exists, so now load the personalized data.
        const cachedPlan =
  sessionStorage.getItem("ai_diet_plan_cache");

let cachedDietPlan = null;

if (cachedPlan) {
  try {
    cachedDietPlan = JSON.parse(cachedPlan);
  } catch (cacheError) {
    console.warn(
      "Invalid cached diet plan."
    );

    sessionStorage.removeItem(
      "ai_diet_plan_cache"
    );
  }
}

const nutritionPromise =
  api.get("/api/nutrition/profile");

const dietPlanPromise = cachedDietPlan
  ? Promise.resolve({
      data: {
        plan: cachedDietPlan,
      },
    })
  : api.get("/api/diet-plan/7-day");

const [
  nutritionResponse,
  dietPlanResponse,
] = await Promise.all([
  nutritionPromise,
  dietPlanPromise,
]);

        if (!mounted) return;

        setProfile(profileResponse.data);

        setNutrition(
          nutritionResponse.data?.nutrition || null
        );

        const loadedDietPlan =
  dietPlanResponse.data?.plan || null;

setDietPlan(loadedDietPlan);

if (loadedDietPlan && !cachedDietPlan) {
  sessionStorage.setItem(
    "ai_diet_plan_cache",
    JSON.stringify(loadedDietPlan)
  );
}

        // The diet planner is now the real source of generated meals.
        // We no longer need the temporary /api/foods fallback.
        setAvailableFoods([]);
      } catch (err) {
        console.error("Dashboard loading error:", err);

        if (mounted) {
          setError(
            err?.response?.data?.detail ||
              "Unable to load dashboard data."
          );
        }
      } finally {
        if (mounted) {
          setLoading(false);
        }
      }
    }

    loadDashboard();

    return () => {
      mounted = false;
    };
  }, [navigate]);
  const username =
  user?.username ||
  profile?.username ||
  profile?.user?.username ||
  "there";

  const todayName = getTodayName();
  const todayDate = getTodayDate();

  const todayPlan = useMemo(() => {
    const days = dietPlan?.days || [];

    return (
      days.find(
        (day) =>
          String(day?.day).toLowerCase() ===
          todayName.toLowerCase()
      ) ||
      days[0] ||
      null
    );
  }, [dietPlan, todayName]);

  const todayMeals = todayPlan?.meals || [];

  const caloriesTarget =
    nutrition?.calorie_target ??
    nutrition?.calories_per_day ??
    nutrition?.tdee ??
    dietPlan?.targets?.calories_per_day ??
    0;

  const proteinTarget =
    nutrition?.macros?.protein_g ??
    dietPlan?.targets?.protein_g_per_day ??
    0;

  const carbsTarget =
    nutrition?.macros?.carbohydrates_g ??
    dietPlan?.targets?.carbohydrates_g_per_day ??
    0;

  const fatTarget =
    nutrition?.macros?.fat_g ??
    dietPlan?.targets?.fat_g_per_day ??
    0;

  const fiberTarget =
    nutrition?.macros?.fiber_g ??
    dietPlan?.targets?.fiber_g_per_day ??
    0;

  const bmi = nutrition?.bmi ?? 0;

  const bmiStatus = useMemo(() => {
    if (!bmi) return "Not available";
    if (bmi < 18.5) return "Underweight";
    if (bmi < 25) return "Healthy range";
    if (bmi < 30) return "Overweight";
    return "High";
  }, [bmi]);

  const bmiDialValue = useMemo(() => {
    if (!bmi) return 0;

    return Math.min(
      Math.max(
        ((bmi - 14) / (38 - 14)) * 100,
        3
      ),
      100
    );
  }, [bmi]);

  if (loading) {
    return (
      <div className="dashboard-loading">
        <div className="loading-orb">
          <motion.span
            className="loading-ring"
            animate={{ rotate: 360 }}
            transition={{
              repeat: Infinity,
              duration: 1.6,
              ease: "linear",
            }}
          />

          <Sparkles size={22} />
        </div>

        <h2>Preparing your table</h2>

        <p>
          Curating today&rsquo;s nutrition, one
          detail at a time.
        </p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="dashboard-error">
        <ShieldCheck size={30} />

        <h2>
          We couldn&rsquo;t open your dashboard
        </h2>

        <p>{error}</p>

        <button
          type="button"
          onClick={() => window.location.reload()}
        >
          Try again
        </button>
      </div>
    );
  }

  return (
    <div className="dashboard-page">
      <div
        className="ambient-orb ambient-orb-a"
        aria-hidden="true"
      />

      <div
        className="ambient-orb ambient-orb-b"
        aria-hidden="true"
      />

      <div
        className="ambient-grain"
        aria-hidden="true"
      />

      <motion.main
        className="dashboard-content"
        variants={containerReveal}
        initial="hidden"
        animate="show"
      >
        {/* HEADER */}
        <motion.header
          className="dashboard-header"
          variants={itemReveal}
        >
          <div className="dashboard-header-main">
          <span className="dashboard-kicker">
            <span className="kicker-dot" />
            Personalized Nutrition
           </span>

           <h1>
             Welcome back,{" "}
            <span className="username-name">
              {username}
            </span>
             <span className="username-bolt">⚡</span>
           </h1>

           <p>
             Your personalized nutrition command center is ready.
          </p>
</div>

<div className="dashboard-header-actions">

  <button
    type="button"
    className="header-nav-button"
    onClick={() => navigate("/dashboard")}
  >
    <LayoutDashboard size={16} />
    Dashboard
  </button>

  <button
    type="button"
    className="header-nav-button"
    onClick={() => navigate("/diet-plan")}
  >
    <CalendarRange size={16} />
    Diet Plan
  </button>
  <button
    type="button"
    className="header-nav-button"
    onClick={() => navigate("/nutrition")}
  >
    <Utensils size={16} />
     Nutrition
  </button>

  <button
    type="button"
    className="header-nav-button profile-nav-button"
    onClick={() => navigate("/profile")}
  >
    <UserRound size={16} />
    Profile
  </button>

  <button
    type="button"
    className="logout-button"
    onClick={() => {
      logout();
      navigate("/login", { replace: true });
    }}
  >
    <LogOut size={16} />
    Logout
  </button>

  <div className="header-date">
    <CalendarDays size={16} />

    <div>
      <strong>{todayName}</strong>
      <small>{todayDate}</small>
    </div>
  </div>

      </div>
        </motion.header>

        {/* TOP STATS */}
        <section className="dashboard-stats">
          {[
            {
              icon: <Flame size={18} />,
              label: "Daily Calorie Target",
              value: formatNumber(caloriesTarget),
              unit: "kcal / day",
            },
            {
              icon: <Activity size={18} />,
              label: "Protein Target",
              value: formatNumber(proteinTarget),
              unit: "g / day",
            },
            {
              icon: <TrendingUp size={18} />,
              label: "Carbs Target",
              value: formatNumber(carbsTarget),
              unit: "g / day",
            },
            {
              icon: <Weight size={18} />,
              label: "Current Weight",
              value: formatNumber(
                profile?.weight_kg
              ),
              unit: "kg",
            },
          ].map((stat) => (
            <motion.div
              className="stat-card"
              variants={itemReveal}
              whileHover={{ y: -4 }}
              key={stat.label}
            >
              <div className="stat-icon">
                {stat.icon}
              </div>

              <span className="stat-label">
                {stat.label}
              </span>

              <strong className="stat-value">
                {stat.value}
              </strong>

              <small className="stat-unit">
                {stat.unit}
              </small>

              <span className="stat-rule" />
            </motion.div>
          ))}
        </section>

        {/* MAIN GRID */}
        <section className="dashboard-grid">

          {/* TODAY'S MEALS */}
          <motion.div
            className="dashboard-card meals-card"
            variants={itemReveal}
          >
            <div className="card-header">
              <div>
                <span className="card-kicker">
                  The Menu
                </span>

                <h2>
                  Today&rsquo;s meals
                </h2>
              </div>

              <button
                type="button"
                className="view-button"
                onClick={() =>
                  navigate("/diet-plan")
                }
              >
                View 7-day plan
                <ChevronRight size={15} />
              </button>
            </div>

            <div className="meal-timeline">
              {todayMeals.length > 0 ? (
                todayMeals.map((meal, index) => {
                  const mealName =
                    meal?.meal ||
                    `Course ${index + 1}`;

                  const foods = Array.isArray(
                    meal?.foods
                  )
                    ? meal.foods
                    : [];

                  const foodNames = foods
                    .map((food) => food?.name)
                    .filter(Boolean)
                    .join(", ");

                  const generatedCalories =
                    meal?.nutrition?.calories;

                  /*
                    IMPORTANT:
                    This logic is outside JSX.
                    It fixes the previous syntax problem.
                  */

                  const fallbackFood =
                    foods.length > 0
                      ? foods[0]
                      : getFallbackFood(
                          mealName,
                          availableFoods
                        );

                  const displayFoodName =
                    foods.length > 0
                      ? foodNames
                      : getFoodName(
                          fallbackFood
                        ) ||
                        "Food not available";

                  const displayCalories =
  Number(generatedCalories) > 0
    ? generatedCalories
    : getFoodCalories(fallbackFood);

                  return (
                    <div
                      className="meal-wrapper"
                      key={`${mealName}-${index}`}
                    >
                      <div className="meal-item">

                        <div className="meal-dot">
                          <span className="meal-dot-glyph">
                            {getMealIcon(
                              mealName
                            )}
                          </span>
                        </div>

                        <div className="meal-details">

                          {/* MEAL TYPE */}
                          <span className="meal-name">
                            {mealName.toUpperCase()}
                          </span>

                          {/* ACTUAL FOOD NAME */}
                          <strong className="meal-food-name">
                            {displayFoodName}
                          </strong>

                          {/* CALORIES */}
                          <small className="meal-calories">
                            {displayCalories !==
                            null &&
                            displayCalories !==
                            undefined
                              ? `${formatNumber(
                                  displayCalories
                                )} kcal`
                              : "Calories unavailable"}
                          </small>

                        </div>

                        <span className="meal-status">
                          {index === 0
                            ? "Planned"
                            : "Upcoming"}
                        </span>
                      </div>

                      {index <
                        todayMeals.length - 1 && (
                        <div className="meal-line" />
                      )}
                    </div>
                  );
                })
              ) : (
                <div className="empty-meals">
                  <Utensils size={22} />

                  <div>
                    <strong>
                      No meals available for today
                    </strong>

                    <p>
                      Your personalized plan could
                      not provide meals for this day.
                    </p>
                  </div>
                </div>
              )}
            </div>
          </motion.div>

          {/* BMI */}
          <motion.div
            className="dashboard-card bmi-card"
            variants={itemReveal}
          >
            <div className="card-header">
              <div>
                <span className="card-kicker">
                  Body Metrics
                </span>

                <h2>BMI</h2>
              </div>

              <HeartPulse size={19} />
            </div>

            <div className="bmi-value">
              <strong>
                {formatNumber(bmi)}
              </strong>

              <span>{bmiStatus}</span>
            </div>

            <div className="bmi-dial-track">
              <motion.div
                className="bmi-dial-fill"
                initial={{ width: 0 }}
                animate={{
                  width: `${bmiDialValue}%`,
                }}
                transition={{
                  duration: 1.2,
                  ease: easeLux,
                  delay: 0.2,
                }}
              />

              <span
                className="bmi-dial-marker"
                style={{
                  left: `${bmiDialValue}%`,
                }}
              />
            </div>

            <div className="bmi-info">
              <div>
                <span>Height</span>
                <strong>
                  {formatNumber(
                    profile?.height_cm
                  )}{" "}
                  cm
                </strong>
              </div>

              <div>
                <span>Weight</span>
                <strong>
                  {formatNumber(
                    profile?.weight_kg
                  )}{" "}
                  kg
                </strong>
              </div>

              <div>
                <span>Target</span>
                <strong>
                  {formatNumber(
                    profile?.target_weight_kg
                  )}{" "}
                  kg
                </strong>
              </div>
            </div>
          </motion.div>

          {/* NUTRITION TARGETS */}
          <motion.div
            className="dashboard-card progress-card"
            variants={itemReveal}
          >
            <div className="card-header">
              <div>
                <span className="card-kicker">
                  Daily Targets
                </span>

                <h2>Nutrition goals</h2>
              </div>

              <Target size={19} />
            </div>

            <div className="progress-list">
              {[
                {
                  label: "Protein",
                  value: proteinTarget,
                  delay: 0,
                },
                {
                  label: "Carbohydrates",
                  value: carbsTarget,
                  delay: 0.08,
                },
                {
                  label: "Fat",
                  value: fatTarget,
                  delay: 0.16,
                },
                {
                  label: "Fiber",
                  value: fiberTarget,
                  delay: 0.24,
                },
              ].map((row) => (
                <div
                  className="progress-row"
                  key={row.label}
                >
                  <div>
                    <span>{row.label}</span>

                    <strong>
                      {formatNumber(
                        row.value
                      )}{" "}
                      g
                    </strong>
                  </div>

                  <ProgressBar
                    value={100}
                    delay={row.delay}
                  />
                </div>
              ))}
            </div>
          </motion.div>

          {/* AI COACH */}
          <motion.div
            className="dashboard-card ai-card"
            variants={itemReveal}
            whileHover={{ y: -4 }}
          >
            <div className="ai-icon">
              <Bot size={24} />
            </div>

            <span className="card-kicker">
              AI Nutrition Coach
            </span>

            <h2>
              Your nutrition assistant
            </h2>

            <p>
              Get personalized guidance based on
              your nutrition profile and goals.
            </p>

            <button
              type="button"
              className="ai-button"
              onClick={() =>
                navigate("/ai-assistant")
              }
            >
              Open AI Coach
              <ArrowUpRight size={15} />
            </button>
          </motion.div>
        </section>

        {/* PROFILE SUMMARY */}
        <motion.section
          className="dashboard-card profile-summary"
          variants={itemReveal}
        >
          <div className="card-header">
            <div>
              <span className="card-kicker">
                Personal Profile
              </span>

              <h2>
                Your nutrition profile
              </h2>
            </div>

            <Sparkles size={19} />
          </div>

          <div className="profile-grid">
            <div>
              <span>Goal</span>
              <strong>
                {profile?.goal || "—"}
              </strong>
            </div>

            <div>
              <span>Diet</span>
              <strong>
                {profile?.diet_type || "—"}
              </strong>
            </div>

            <div>
              <span>Activity</span>
              <strong>
                {profile?.activity_level || "—"}
              </strong>
            </div>

            <div>
              <span>Sleep</span>

              <strong>
                {profile?.sleep_hours
                  ? `${profile.sleep_hours} hrs`
                  : "—"}
              </strong>
            </div>

            <div>
              <span>Exercise</span>

              <strong>
                {profile?.exercise_frequency ||
                  "—"}
              </strong>
            </div>

            <div>
              <span>Medical flags</span>

              <strong
                className={
                  dietPlan?.safety
                    ?.requires_professional_review
                    ? "flag-warning"
                    : ""
                }
              >
                {dietPlan?.safety
                  ?.requires_professional_review
                  ? "Review required"
                  : "None"}
              </strong>
            </div>
          </div>
        </motion.section>

        {/* HEALTH CONNECTION */}
        <motion.section
          className="dashboard-card health-card"
          variants={itemReveal}
        >
          <div className="health-icon">
            <Waves size={22} />
          </div>

          <div className="health-content">
            <span className="card-kicker">
              Health Connection
            </span>

            <h2>
              Connect your health data
            </h2>

            <p>
              <p>
  Connect your health and activity data
  to track steps, calories, distance,
  workouts, sleep and wellness progress.
</p>
            </p>
          </div>

          <button
  type="button"
  className="view-button"
  onClick={() => navigate("/progress")}
>
  Connect Health
  <ArrowUpRight size={15} />
</button>
        </motion.section>
      </motion.main>
    </div>
  );
}