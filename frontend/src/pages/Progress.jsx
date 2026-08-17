
import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import {
  Activity,
  ArrowLeft,
  CalendarDays,
  Flame,
  Footprints,
  HeartPulse,
  Moon,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  Target,
  TrendingUp,
  Weight,
  Waves,
} from "lucide-react";
import { useNavigate } from "react-router-dom";

import api from "../services/api";
import { useAuth } from "../context/AuthContext";

import "./Progress.css";

const easeLux = [0.22, 1, 0.36, 1];

const containerReveal = {
  hidden: {},
  show: {
    transition: {
      staggerChildren: 0.08,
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
      duration: 0.65,
      ease: easeLux,
    },
  },
};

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

function getTodayDate() {
  return new Date().toLocaleDateString("en-US", {
    weekday: "long",
    month: "long",
    day: "numeric",
  });
}

function ProgressMetric({
  icon,
  label,
  value,
  unit,
  description,
  accent,
}) {
  return (
    <motion.article
      className={`progress-metric progress-accent-${accent}`}
      variants={itemReveal}
      whileHover={{ y: -5 }}
    >
      <div className="progress-metric-top">
        <div className="progress-metric-icon">
          {icon}
        </div>

        <span>{label}</span>
      </div>

      <div className="progress-metric-value">
        <strong>{value}</strong>

        {unit && <small>{unit}</small>}
      </div>

      <p>{description}</p>
    </motion.article>
  );
}

function ComingSoonCard({
  icon,
  label,
  title,
  description,
  accent,
}) {
  return (
    <motion.article
      className={`progress-coming-card progress-accent-${accent}`}
      variants={itemReveal}
      whileHover={{ y: -4 }}
    >
      <div className="progress-coming-icon">
        {icon}
      </div>

      <div>
        <span>{label}</span>
        <h3>{title}</h3>
        <p>{description}</p>
      </div>

      <div className="progress-coming-badge">
        Coming soon
      </div>
    </motion.article>
  );
}

export default function Progress() {
  const navigate = useNavigate();
  const { user } = useAuth();

  const [profile, setProfile] = useState(null);
  const [nutrition, setNutrition] = useState(null);
  const [activity, setActivity] = useState(null);
  const [activityHistory, setActivityHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState("");

  const STEP_GOAL = 10000;

  async function loadProgress(isRefresh = false) {
    try {
      if (isRefresh) {
        setRefreshing(true);
      } else {
        setLoading(true);
      }

      setError("");

      const [
        profileResponse,
        nutritionResponse,
        activityResponse,
        activityHistoryResponse,
      ] = await Promise.all([
        api.get("/api/profile"),
        api.get("/api/nutrition/profile"),
        api.get("/api/activity/today"),
        api.get("/api/activity/history")
       ]);

      setProfile(
        profileResponse.data?.profile ||
          profileResponse.data ||
          null
      );

      setNutrition(
        nutritionResponse.data?.nutrition ||
          nutritionResponse.data ||
          null
      );

      setActivity(
        activityResponse.data || null
      );
      setActivity(
        activityResponse.data || null
      );

      setActivityHistory(
        activityHistoryResponse.data?.activity || []
      );
    } catch (err) {
      console.error("Progress loading error:", err);

      setError(
        err?.response?.data?.detail ||
          "Unable to load your progress information."
      );
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }

  useEffect(() => {
    loadProgress();
  }, []);

  const currentWeight = Number(
    profile?.weight_kg || 0
  );

  const targetWeight = Number(
    profile?.target_weight_kg || 0
  );

  const bmi = Number(
    nutrition?.bmi || 0
  );

  const tdee = Number(
    nutrition?.tdee || 0
  );

  const calorieTarget = Number(
    nutrition?.calorie_target ??
      nutrition?.calories_per_day ??
      0
  );

  const goal = profile?.goal || "Not set";

  const steps = Number(
    activity?.steps || 0
  );

  const stepProgress = Math.min(
    100,
    Math.round((steps / STEP_GOAL) * 100)
  );

  const weightDifference =
    currentWeight > 0 && targetWeight > 0
      ? Math.abs(currentWeight - targetWeight)
      : 0;

  const weightDirection =
    currentWeight > 0 && targetWeight > 0
      ? currentWeight > targetWeight
        ? "Lose"
        : currentWeight < targetWeight
          ? "Gain"
          : "Maintain"
      : "Set your target";

  const targetPosition =
    currentWeight > 0 && targetWeight > 0
      ? Math.min(
          100,
          Math.max(
            0,
            (targetWeight / currentWeight) * 100
          )
        )
      : 0;
   const today = new Date();

const weeklyActivity = Array.from(
  { length: 7 },
  (_, index) => {
    const date = new Date(today);
    date.setDate(today.getDate() - (6 - index));

    const dateKey = [
      date.getFullYear(),
      String(date.getMonth() + 1).padStart(2, "0"),
      String(date.getDate()).padStart(2, "0"),
    ].join("-");

    const record = activityHistory.find(
      (item) => item.date === dateKey
    );

    return {
      date: dateKey,
      label: date.toLocaleDateString("en-US", {
        weekday: "short",
      }),
      shortDate: date.toLocaleDateString("en-US", {
        month: "short",
        day: "numeric",
      }),
      steps: Number(record?.steps || 0),
      isToday: index === 6,
    };
  }
);

const weeklyTotal = weeklyActivity.reduce(
  (total, day) => total + day.steps,
  0
);

const weeklyAverage =
  weeklyTotal / weeklyActivity.length;

const bestDay = weeklyActivity.reduce(
  (best, day) =>
    day.steps > best.steps ? day : best,
  {
    steps: 0,
    label: "—",
    shortDate: "",
  }
);

const weeklyMax = Math.max(
  STEP_GOAL,
  ...weeklyActivity.map((day) => day.steps)
);
  const syncedAt = activity?.synced_at
    ? new Date(activity.synced_at).toLocaleTimeString(
        "en-IN",
        {
          hour: "2-digit",
          minute: "2-digit",
        }
      )
    : null;

  if (loading) {
    return (
      <div className="progress-page progress-loading">
        <div className="progress-loading-orb">
          <motion.span
            animate={{ rotate: 360 }}
            transition={{
              repeat: Infinity,
              duration: 1.5,
              ease: "linear",
            }}
          >
            <Activity size={28} />
          </motion.span>
        </div>

        <h2>Preparing your progress center</h2>

        <p>
          Loading your personalized wellness data...
        </p>
      </div>
    );
  }

  return (
    <div className="progress-page">
      <div className="progress-background-glow progress-glow-one" />
      <div className="progress-background-glow progress-glow-two" />

      <main className="progress-content">
        {/* HEADER */}
        <motion.header
          className="progress-header"
          initial={{
            opacity: 0,
            y: -15,
          }}
          animate={{
            opacity: 1,
            y: 0,
          }}
          transition={{
            duration: 0.5,
          }}
        >
          <div className="progress-header-left">
            <button
              type="button"
              className="progress-back-button"
              onClick={() => navigate("/dashboard")}
            >
              <ArrowLeft size={17} />
              Dashboard
            </button>

            <div className="progress-title-row">
              <div className="progress-avatar">
                <TrendingUp size={28} />
              </div>

              <div>
                <span className="progress-kicker">
                  WELLNESS PROGRESS
                </span>

                <h1>Progress Center</h1>

                <p>
                  Track your body, activity and
                  wellness journey in one place.
                </p>
              </div>
            </div>
          </div>

          <div className="progress-header-right">
            <div className="progress-date-pill">
              <CalendarDays size={16} />

              <div>
                <strong>{getTodayDate()}</strong>
                <span>
                  {user?.username || "Your account"}
                </span>
              </div>
            </div>

            <button
              type="button"
              className="progress-refresh-button"
              onClick={() => loadProgress(true)}
              disabled={refreshing}
            >
              <RefreshCw
                size={16}
                className={
                  refreshing
                    ? "progress-spin"
                    : ""
                }
              />

              {refreshing
                ? "Refreshing..."
                : "Refresh"}
            </button>
          </div>
        </motion.header>

        {/* ERROR */}
        {error && (
          <motion.div
            className="progress-error"
            initial={{
              opacity: 0,
              y: -8,
            }}
            animate={{
              opacity: 1,
              y: 0,
            }}
          >
            <ShieldCheck size={18} />
            <span>{error}</span>
          </motion.div>
        )}

        <motion.div
          variants={containerReveal}
          initial="hidden"
          animate="show"
        >
          {/* HERO */}
          <motion.section
            className="progress-hero"
            variants={itemReveal}
          >
            <div className="progress-hero-content">
              <div className="progress-hero-badge">
                <Sparkles size={14} />
                PERSONALIZED WELLNESS
              </div>

              <h2>
                Your journey is
                <span> moving forward.</span>
              </h2>

              <p>
                Your profile, nutrition engine and
                Health Connect activity are now
                connected to your progress center.
              </p>

              <div className="progress-hero-status">
                <div className="status-dot" />

                <span>
                  Health Connect data connected
                </span>

                <ShieldCheck size={15} />
              </div>
            </div>

            <div className="progress-hero-orbit">
              <motion.div
                className="orbit-ring orbit-ring-one"
                animate={{
                  rotate: 360,
                }}
                transition={{
                  repeat: Infinity,
                  duration: 18,
                  ease: "linear",
                }}
              />

              <motion.div
                className="orbit-ring orbit-ring-two"
                animate={{
                  rotate: -360,
                }}
                transition={{
                  repeat: Infinity,
                  duration: 12,
                  ease: "linear",
                }}
              />

              <div className="orbit-core">
                <TrendingUp size={34} />
              </div>
            </div>
          </motion.section>

          {/* REAL ACTIVITY */}
          <motion.section
            className="progress-section"
            variants={itemReveal}
          >
            <div className="progress-section-heading">
              <div className="progress-section-icon">
                <Footprints size={20} />
              </div>

              <div>
                <span>REAL ACTIVITY</span>
                <h2>Today's movement</h2>
              </div>
            </div>

            <div className="activity-step-card">
              <div className="activity-step-top">
                <div className="activity-step-icon">
                  <Footprints size={28} />
                </div>

                <div>
                  <span>STEPS TODAY</span>

                  <strong>
                    {formatNumber(steps)}
                  </strong>
                </div>

                <div className="activity-step-percent">
                  <strong>{stepProgress}%</strong>
                  <span>of goal</span>
                </div>
              </div>

              <div className="activity-step-track">
                <motion.div
                  className="activity-step-fill"
                  initial={{ width: 0 }}
                  animate={{
                    width: `${stepProgress}%`,
                  }}
                  transition={{
                    duration: 1.1,
                    ease: easeLux,
                  }}
                />
              </div>

              <div className="activity-step-footer">
                <span>
                  Goal:{" "}
                  <strong>
                    {formatNumber(STEP_GOAL)}
                  </strong>{" "}
                  steps
                </span>

                <span>
                  {steps >= STEP_GOAL
                    ? "Goal achieved 🎉"
                    : `${formatNumber(
                        STEP_GOAL - steps
                      )} steps remaining`}
                </span>
              </div>

              <div className="activity-step-source">
                <ShieldCheck size={14} />

                <span>
                  Synced from{" "}
                  <strong>
                    {activity?.source ||
                      "Health Connect"}
                  </strong>
                </span>

                {syncedAt && (
                  <span>
                    • Last synced {syncedAt}
                  </span>
                )}
              </div>
            </div>
          </motion.section>
          {/* WEEKLY ACTIVITY */}
<motion.section
  className="progress-section weekly-activity-section"
  variants={itemReveal}
>
  <div className="progress-section-heading">
    <div className="progress-section-icon weekly-icon">
      <TrendingUp size={20} />
    </div>

    <div>
      <span>ACTIVITY HISTORY</span>
      <h2>Weekly activity</h2>
    </div>
  </div>

  <div className="weekly-summary-grid">
    <div className="weekly-summary-card">
      <span>WEEKLY TOTAL</span>
      <strong>
        {formatNumber(weeklyTotal)}
      </strong>
      <small>steps</small>
    </div>

    <div className="weekly-summary-card">
      <span>DAILY AVERAGE</span>
      <strong>
        {formatNumber(weeklyAverage)}
      </strong>
      <small>steps / day</small>
    </div>

    <div className="weekly-summary-card">
      <span>BEST DAY</span>
      <strong>
        {bestDay.steps > 0
          ? formatNumber(bestDay.steps)
          : "—"}
      </strong>
      <small>
        {bestDay.steps > 0
          ? `${bestDay.label}, ${bestDay.shortDate}`
          : "No activity yet"}
      </small>
    </div>
  </div>

  <div className="weekly-chart-card">
    <div className="weekly-chart-header">
      <div>
        <span>LAST 7 DAYS</span>
        <strong>
          {formatNumber(weeklyTotal)} total steps
        </strong>
      </div>

      <div className="weekly-goal-label">
        <Target size={14} />
        <span>10K daily goal</span>
      </div>
    </div>

    <div className="weekly-chart">
      {weeklyActivity.map((day) => {
        const height =
          day.steps === 0
            ? 3
            : Math.max(
                5,
                Math.min(
                  100,
                  (day.steps / weeklyMax) * 100
                )
              );

        return (
          <div
            className={`weekly-day ${
              day.isToday
                ? "weekly-day-today"
                : ""
            }`}
            key={day.date}
          >
            <div className="weekly-day-value">
              {day.steps > 0
                ? formatNumber(day.steps)
                : "0"}
            </div>

            <div className="weekly-bar-area">
              <motion.div
                className="weekly-bar"
                initial={{
                  height: 0,
                }}
                animate={{
                  height: `${height}%`,
                }}
                transition={{
                  duration: 0.8,
                  delay: 0.1,
                  ease: easeLux,
                }}
              >
                {day.isToday && (
                  <div className="weekly-bar-glow" />
                )}
              </motion.div>
            </div>

            <span className="weekly-day-label">
              {day.label}
            </span>

            <small>
              {day.shortDate}
            </small>
          </div>
        );
      })}
    </div>

    <div className="weekly-chart-footer">
      <div>
        <span>Today</span>
        <strong>
          {formatNumber(steps)} steps
        </strong>
      </div>

      <div>
        <span>Goal progress</span>
        <strong>
          {stepProgress}%
        </strong>
      </div>

      <div className="weekly-health-source">
        <ShieldCheck size={14} />
        <span>
          Health Connect
        </span>
      </div>
    </div>
  </div>
</motion.section>
          {/* CURRENT PROFILE METRICS */}
          <section className="progress-section">
            <div className="progress-section-heading">
              <div className="progress-section-icon">
                <Activity size={20} />
              </div>

              <div>
                <span>YOUR CURRENT DATA</span>
                <h2>Wellness snapshot</h2>
              </div>
            </div>

            <div className="progress-metrics-grid">
              <ProgressMetric
                icon={<Weight size={20} />}
                label="Current Weight"
                value={
                  currentWeight
                    ? formatNumber(currentWeight)
                    : "—"
                }
                unit="kg"
                description="Current profile weight"
                accent="violet"
              />

              <ProgressMetric
                icon={<Target size={20} />}
                label="Target Weight"
                value={
                  targetWeight
                    ? formatNumber(targetWeight)
                    : "—"
                }
                unit="kg"
                description="Your target body weight"
                accent="blue"
              />

              <ProgressMetric
                icon={<HeartPulse size={20} />}
                label="BMI"
                value={
                  bmi
                    ? formatNumber(bmi)
                    : "—"
                }
                unit=""
                description={
                  nutrition?.bmi_category ||
                  "Calculated health metric"
                }
                accent="pink"
              />

              <ProgressMetric
                icon={<Flame size={20} />}
                label="Daily Calories"
                value={
                  calorieTarget
                    ? formatNumber(calorieTarget)
                    : "—"
                }
                unit="kcal"
                description="Personalized daily target"
                accent="orange"
              />
            </div>
          </section>

          {/* WEIGHT JOURNEY */}
          <motion.section
            className="progress-section progress-weight-section"
            variants={itemReveal}
          >
            <div className="progress-section-heading">
              <div className="progress-section-icon">
                <TrendingUp size={20} />
              </div>

              <div>
                <span>WEIGHT JOURNEY</span>
                <h2>Your goal direction</h2>
              </div>
            </div>

            <div className="weight-journey">
              <div className="weight-journey-values">
                <div>
                  <span>Current</span>
                  <strong>
                    {currentWeight
                      ? `${formatNumber(
                          currentWeight
                        )} kg`
                      : "—"}
                  </strong>
                </div>

                <div className="weight-journey-arrow">
                  →
                </div>

                <div>
                  <span>Target</span>
                  <strong>
                    {targetWeight
                      ? `${formatNumber(
                          targetWeight
                        )} kg`
                      : "—"}
                  </strong>
                </div>
              </div>

              <div className="weight-track">
                <motion.div
                  className="weight-track-fill"
                  initial={{
                    width: 0,
                  }}
                  animate={{
                    width: `${targetPosition}%`,
                  }}
                  transition={{
                    duration: 1.2,
                    ease: easeLux,
                  }}
                />

                <div className="weight-track-marker marker-current">
                  <span />
                </div>

                <div
                  className="weight-track-marker marker-target"
                  style={{
                    left: `${targetPosition}%`,
                  }}
                >
                  <span />
                </div>
              </div>

              <div className="weight-journey-footer">
                <div>
                  <span>Direction</span>
                  <strong>
                    {weightDirection}
                  </strong>
                </div>

                <div>
                  <span>Remaining</span>
                  <strong>
                    {weightDifference
                      ? `${formatNumber(
                          weightDifference
                        )} kg`
                      : "—"}
                  </strong>
                </div>

                <div>
                  <span>Goal</span>
                  <strong>
                    {goal}
                  </strong>
                </div>
              </div>
            </div>

            <div className="progress-note">
              <ShieldCheck size={16} />

              <span>
                This is a current profile snapshot,
                not historical weight progress.
                Historical charts will appear after
                weight tracking is connected.
              </span>
            </div>
          </motion.section>

          {/* HEALTH CONNECT */}
          <motion.section
            className="progress-section health-connect-section"
            variants={itemReveal}
          >
            <div className="health-connect-copy">
              <div className="progress-section-heading">
                <div className="progress-section-icon health-connect-icon">
                  <Waves size={20} />
                </div>

                <div>
                  <span>HEALTH CONNECTION</span>
                  <h2>Connected to Health Connect</h2>
                </div>
              </div>

              <p>
                Your Android health data is now
                flowing into your AI Diet Planner
                progress dashboard.
              </p>

              <div className="health-connect-points">
                <span>
                  <Footprints size={15} />
                  Steps
                </span>

                <span>
                  <Flame size={15} />
                  Active calories
                </span>

                <span>
                  <Activity size={15} />
                  Exercise
                </span>

                <span>
                  <Moon size={15} />
                  Sleep
                </span>
              </div>
            </div>

            <div className="health-connect-visual">
              <div className="health-connect-circle">
                <Waves size={34} />
              </div>

              <span>
                Android Health Connect
              </span>

              <small>
                Connected
              </small>
            </div>
          </motion.section>

          {/* FUTURE DATA */}
          <section className="progress-section">
            <div className="progress-section-heading">
              <div className="progress-section-icon">
                <Sparkles size={20} />
              </div>

              <div>
                <span>ACTIVITY INTELLIGENCE</span>
                <h2>More data is coming</h2>
              </div>
            </div>

            <div className="progress-coming-grid">
              <ComingSoonCard
                icon={<Flame size={22} />}
                label="ENERGY"
                title="Calories Burned"
                description="Compare activity expenditure with nutrition targets."
                accent="orange"
              />

              <ComingSoonCard
                icon={<Activity size={22} />}
                label="WORKOUTS"
                title="Exercise"
                description="Bring compatible workout sessions into your profile."
                accent="blue"
              />

              <ComingSoonCard
                icon={<Moon size={22} />}
                label="RECOVERY"
                title="Sleep"
                description="Use sleep information to understand your wellness routine."
                accent="violet"
              />
            </div>
          </section>

          {/* NUTRITION CONTEXT */}
          <motion.section
            className="progress-section progress-context-section"
            variants={itemReveal}
          >
            <div className="progress-context-main">
              <div className="progress-section-heading">
                <div className="progress-section-icon">
                  <Target size={20} />
                </div>

                <div>
                  <span>NUTRITION CONTEXT</span>
                  <h2>Your plan is already personalized</h2>
                </div>
              </div>

              <p>
                Activity data can now work together
                with your nutrition targets to give
                you a more complete wellness picture.
              </p>
            </div>

            <div className="progress-context-stats">
              <div>
                <span>TDEE</span>
                <strong>
                  {tdee
                    ? `${formatNumber(tdee)} kcal`
                    : "—"}
                </strong>
              </div>

              <div>
                <span>Goal</span>
                <strong>
                  {goal}
                </strong>
              </div>

              <div>
                <span>Activity</span>
                <strong>
                  {profile?.activity_level ||
                    "—"}
                </strong>
              </div>
            </div>
          </motion.section>
        </motion.div>
      </main>
    </div>
  );
}

