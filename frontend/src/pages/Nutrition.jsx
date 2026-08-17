import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import {
  Activity,
  Apple,
  Flame,
  HeartPulse,
  ShieldCheck,
  Target,
  TrendingUp,
  Utensils,
} from "lucide-react";
import api from "../services/api";
import "./Nutrition.css";

function Nutrition() {
  const navigate = useNavigate();
  const [nutritionData, setNutritionData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadNutrition = async () => {
      try {
        setLoading(true);
        setError("");

        const response = await api.get("/api/nutrition/profile");
        setNutritionData(response.data);
      } catch (err) {
        console.error("Nutrition loading error:", err);
        setError("Unable to load your nutrition information.");
      } finally {
        setLoading(false);
      }
    };

    loadNutrition();
  }, []);

  if (loading) {
    return (
      <div className="nutrition-page">
        <div className="nutrition-loading">
          <motion.div
            className="loading-orb"
            animate={{
              scale: [1, 1.15, 1],
              rotate: [0, 180, 360],
            }}
            transition={{
              duration: 2,
              repeat: Infinity,
              ease: "easeInOut",
            }}
          >
            <Apple size={28} />
          </motion.div>

          <p>Analyzing your nutrition profile...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="nutrition-page">
        <div className="nutrition-error">
          <HeartPulse size={34} />
          <h2>Nutrition data unavailable</h2>
          <p>{error}</p>
        </div>
      </div>
    );
  }

  if (!nutritionData?.nutrition) {
    return null;
  }

  const data = nutritionData.nutrition;

  const bmi = data.bmi;
  const bmiCategory = data.bmi_category;
  const bmr = data.bmr;
  const tdee = data.tdee;

  const calories = data.calorie_target;

  const protein = data.macros?.protein_g;
  const carbs = data.macros?.carbohydrates_g;
  const fat = data.macros?.fat_g;
  const fiber = data.macros?.fiber_g;

  const goal = data.goal;

  const safetyFlags = data.safety_flags || [];
  const requiresReview = safetyFlags.length > 0;

  const formatNumber = (value, decimals = 0) => {
    if (value === null || value === undefined || value === "") {
      return "--";
    }

    const number = Number(value);

    if (Number.isNaN(number)) {
      return value;
    }

    return number.toFixed(decimals);
  };

  const formatGoal = (value) => {
    if (!value) return "Not specified";

    return String(value)
      .replaceAll("_", " ")
      .replace(/\b\w/g, (letter) => letter.toUpperCase());
  };

  const macros = [
    {
      label: "Protein",
      value: protein,
      unit: "g",
      icon: Activity,
      className: "protein",
    },
    {
      label: "Carbohydrates",
      value: carbs,
      unit: "g",
      icon: Utensils,
      className: "carbs",
    },
    {
      label: "Fat",
      value: fat,
      unit: "g",
      icon: Flame,
      className: "fat",
    },
    {
      label: "Fiber",
      value: fiber,
      unit: "g",
      icon: Apple,
      className: "fiber",
    },
  ];

  return (
    <div className="nutrition-page">
      <div className="nutrition-background-glow glow-one" />
      <div className="nutrition-background-glow glow-two" />

      <main className="nutrition-container">
        <motion.nav
  className="nutrition-nav"
  initial={{ opacity: 0, y: -12 }}
  animate={{ opacity: 1, y: 0 }}
  transition={{ duration: 0.5 }}
>
  <button
    type="button"
    className="nutrition-nav-button"
    onClick={() => navigate("/dashboard")}
  >
    ← Dashboard
  </button>

  <div className="nutrition-nav-links">
    <button
      type="button"
      className="nutrition-nav-button"
      onClick={() => navigate("/diet-plan")}
    >
      Diet Plan
    </button>

    <button
      type="button"
      className="nutrition-nav-button active"
    >
      Nutrition
    </button>
    
    <button
      type="button"
      className="nutrition-nav-button"
      onClick={() => navigate("/profile")}
    >
      Profile
    </button>

    <button
      type="button"
      className="nutrition-nav-button"
      onClick={() => navigate("/ai-assistant")}
    >
      AI Assistant
    </button>
  </div>
</motion.nav>
        {/* HERO */}
        <motion.section
          className="nutrition-hero"
          initial={{ opacity: 0, y: 25 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          <div>
            <div className="nutrition-eyebrow">
              <span className="eyebrow-dot" />
              PERSONALIZED NUTRITION
            </div>

            <h1>
              Your Nutrition
              <span> Intelligence</span>
            </h1>

            <p>
              A personalized overview of your calories, macros, metabolism and
              nutrition targets.
            </p>
          </div>

          <div className="hero-icon">
            <Apple size={34} strokeWidth={1.7} />
          </div>
        </motion.section>

        {/* METABOLIC OVERVIEW */}
        <motion.section
          className="overview-grid"
          initial="hidden"
          animate="visible"
          variants={{
            hidden: {},
            visible: {
              transition: {
                staggerChildren: 0.08,
              },
            },
          }}
        >
          <NutritionMetric
            icon={<Target />}
            label="BMI"
            value={formatNumber(bmi, 2)}
            subtitle={formatGoal(bmiCategory)}
          />

          <NutritionMetric
            icon={<Flame />}
            label="BMR"
            value={formatNumber(bmr)}
            suffix=" kcal"
            subtitle="Basal metabolic rate"
          />

          <NutritionMetric
            icon={<TrendingUp />}
            label="TDEE"
            value={formatNumber(tdee)}
            suffix=" kcal"
            subtitle="Estimated daily expenditure"
          />

          <NutritionMetric
            icon={<Apple />}
            label="Daily Calories"
            value={formatNumber(calories)}
            suffix=" kcal"
            subtitle="Personalized daily target"
            featured
          />
        </motion.section>

        {/* MACRO TARGETS */}
        <motion.section
          className="nutrition-section"
          initial={{ opacity: 0, y: 25 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.65, delay: 0.2 }}
        >
          <div className="section-heading">
            <div>
              <span>DAILY TARGETS</span>
              <h2>Macro Targets</h2>
            </div>

            <div className="section-badge">
              <Activity size={16} />
              Personalized
            </div>
          </div>

          <div className="macro-grid">
            {macros.map((macro, index) => {
              const Icon = macro.icon;

              return (
                <motion.div
                  className={`macro-card ${macro.className}`}
                  key={macro.label}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{
                    duration: 0.5,
                    delay: 0.25 + index * 0.08,
                  }}
                  whileHover={{
                    y: -6,
                    transition: { duration: 0.2 },
                  }}
                >
                  <div className="macro-top">
                    <div className="macro-icon">
                      <Icon size={21} />
                    </div>

                    <span>{macro.label}</span>
                  </div>

                  <div className="macro-value">
                    {formatNumber(macro.value, 1)}
                    <small>{macro.unit}</small>
                  </div>

                  <div className="macro-line">
                    <motion.div
                      initial={{ width: 0 }}
                      animate={{ width: "72%" }}
                      transition={{
                        duration: 0.9,
                        delay: 0.45 + index * 0.08,
                      }}
                    />
                  </div>

                  <p>Daily recommended target</p>
                </motion.div>
              );
            })}
          </div>
        </motion.section>

        {/* GOAL + SAFETY */}
        <section className="bottom-grid">

          <motion.div
            className="goal-card"
            initial={{ opacity: 0, x: -25 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.6, delay: 0.35 }}
          >
            <div className="card-icon">
              <Target size={23} />
            </div>

            <div>
              <span className="card-label">PRIMARY GOAL</span>

              <h3>{formatGoal(goal)}</h3>

              <p>
                Your nutrition targets are calculated according to your current
                profile and selected goal.
              </p>
            </div>
          </motion.div>

          <motion.div
            className={`safety-card ${
              requiresReview ? "review-required" : "safe"
            }`}
            initial={{ opacity: 0, x: 25 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.6, delay: 0.45 }}
          >
            <div className="card-icon">
              <ShieldCheck size={23} />
            </div>

            <div>
              <span className="card-label">SAFETY STATUS</span>

              <h3>
                {requiresReview
                  ? "Professional Review Recommended"
                  : "No Professional Review Required"}
              </h3>

              <p>
                {requiresReview
                  ? "Your profile contains safety considerations that should be reviewed by a qualified professional."
                  : "No current safety flags were returned by the nutrition safety engine."}
              </p>

              {safetyFlags.length > 0 && (
                <div className="safety-flags">
                  {safetyFlags.map((flag, index) => (
                    <span key={index}>{String(flag)}</span>
                  ))}
                </div>
              )}
            </div>
          </motion.div>

        </section>
      </main>
    </div>
  );
}

function NutritionMetric({
  icon,
  label,
  value,
  suffix = "",
  subtitle,
  featured = false,
}) {
  return (
    <motion.div
      className={`nutrition-metric ${featured ? "featured" : ""}`}
      variants={{
        hidden: {
          opacity: 0,
          y: 20,
        },
        visible: {
          opacity: 1,
          y: 0,
          transition: {
            duration: 0.5,
          },
        },
      }}
      whileHover={{
        y: -5,
        transition: { duration: 0.2 },
      }}
    >
      <div className="metric-top">
        <div className="metric-icon">
          {icon}
        </div>

        <span>{label}</span>
      </div>

      <div className="metric-value">
        {value}
        <small>{suffix}</small>
      </div>

      <p>{subtitle}</p>
    </motion.div>
  );
}

export default Nutrition;