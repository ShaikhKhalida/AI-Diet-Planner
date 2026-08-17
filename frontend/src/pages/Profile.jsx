import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import {
  Activity,
  ArrowLeft,
  Check,
  Edit3,
  HeartPulse,
  Moon,
  Target,
  Save,
  ShieldCheck,
  UserRound,
  Utensils,
  Weight,
} from "lucide-react";
import { useNavigate } from "react-router-dom";

import api from "../services/api";
import { useAuth } from "../context/AuthContext";

import "./Profile.css";

const initialForm = {
  age: "",
  gender: "",
  height_cm: "",
  weight_kg: "",
  target_weight_kg: "",
  goal: "",
  activity_level: "",
  diet_type: "",
  food_preferences: "",
  allergies: "",
  medical_conditions: "",
  has_diabetes: false,
  has_hypertension: false,
  has_thyroid: false,
  recent_surgery: false,
  surgery_details: "",
  exercise_frequency: "",
  sleep_hours: "",
};

const sectionVariants = {
  hidden: {
    opacity: 0,
    y: 20,
  },
  visible: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.45,
      ease: [0.22, 1, 0.36, 1],
    },
  },
};

export default function Profile() {
  const navigate = useNavigate();
  const { user } = useAuth();

  const [form, setForm] = useState(initialForm);
  const [nutrition, setNutrition] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [editing, setEditing] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  useEffect(() => {
    let mounted = true;

    async function loadProfile() {
      try {
        setLoading(true);
        setError("");

        const [profileResponse, nutritionResponse] =
          await Promise.all([
            api.get("/api/profile"),
            api.get("/api/nutrition/profile"),
          ]);

         if (!mounted) return;

         const data =
           profileResponse.data?.profile ||
           profileResponse.data;

         const nutritionData =
           nutritionResponse.data?.nutrition ||
           nutritionResponse.data;

         setNutrition(nutritionData);

        if (!mounted) return;

        

        if (data) {
          setForm({
            age: data.age ?? "",
            gender: data.gender ?? "",
            height_cm: data.height_cm ?? "",
            weight_kg: data.weight_kg ?? "",
            target_weight_kg: data.target_weight_kg ?? "",
            goal: data.goal ?? "",
            activity_level: data.activity_level ?? "",
            diet_type: data.diet_type ?? "",
            food_preferences: data.food_preferences ?? "",
            allergies: data.allergies ?? "",
            medical_conditions: data.medical_conditions ?? "",
            has_diabetes: Boolean(data.has_diabetes),
            has_hypertension: Boolean(data.has_hypertension),
            has_thyroid: Boolean(data.has_thyroid),
            recent_surgery: Boolean(data.recent_surgery),
            surgery_details: data.surgery_details ?? "",
            exercise_frequency: data.exercise_frequency ?? "",
            sleep_hours: data.sleep_hours ?? "",
          });
        }
      } catch (err) {
        console.error("Profile loading error:", err);

        if (mounted) {
          setError(
            err?.response?.data?.detail ||
              "Unable to load your profile."
          );
        }
      } finally {
        if (mounted) {
          setLoading(false);
        }
      }
    }

    loadProfile();

    return () => {
      mounted = false;
    };
  }, []);

  function handleChange(event) {
    const { name, value, type, checked } = event.target;

    setForm((current) => ({
      ...current,
      [name]: type === "checkbox" ? checked : value,
    }));

    setSuccess("");
    setError("");
  }

  async function handleSave(event) {
    event.preventDefault();

    try {
      setSaving(true);
      setError("");
      setSuccess("");

      const payload = {
        age: Number(form.age),
        gender: form.gender,
        height_cm: Number(form.height_cm),
        weight_kg: Number(form.weight_kg),
        target_weight_kg: Number(form.target_weight_kg),
        goal: form.goal,
        activity_level: form.activity_level,
        diet_type: form.diet_type,
        food_preferences: form.food_preferences,
        allergies: form.allergies,
        medical_conditions: form.medical_conditions,
        has_diabetes: Boolean(form.has_diabetes),
        has_hypertension: Boolean(form.has_hypertension),
        has_thyroid: Boolean(form.has_thyroid),
        recent_surgery: Boolean(form.recent_surgery),
        surgery_details: form.surgery_details,
        exercise_frequency: form.exercise_frequency,
        sleep_hours: Number(form.sleep_hours),
      };

      await api.put("/api/profile", payload);

      // Recalculate nutrition immediately after the profile changes.
      const nutritionResponse =
        await api.get("/api/nutrition/profile");

      setNutrition(
        nutritionResponse.data?.nutrition ||
        nutritionResponse.data ||
        null
       );

      setSuccess("Profile updated successfully.");
      setEditing(false);

      window.scrollTo({
        top: 0,
        behavior: "smooth",
      });
    } catch (err) {
      console.error("Profile update error:", err);

      setError(
        err?.response?.data?.detail ||
          "Unable to save your profile."
      );
    } finally {
      setSaving(false);
    }
  }

  function handleCancel() {
    setEditing(false);
    setError("");
    setSuccess("");
  }
    const bmi = Number(nutrition?.bmi || 0);

    const bmiCategory =
      nutrition?.bmi_category ||
      (bmi > 0
        ? bmi < 18.5
          ? "Underweight"
          : bmi < 25
            ? "Healthy range"
            : bmi < 30
              ? "Overweight"
              : "High BMI"
        : "Not available");

    const bmr = Number(nutrition?.bmr || 0);
    const tdee = Number(nutrition?.tdee || 0);

    const calorieTarget = Number(
      nutrition?.calorie_target ||
      nutrition?.calories_per_day ||
      0
    );

    const proteinTarget = Number(
      nutrition?.macros?.protein_g || 0
    );

    const carbsTarget = Number(
      nutrition?.macros?.carbohydrates_g || 0
    );

    const fatTarget = Number(
      nutrition?.macros?.fat_g || 0
    );

    const fiberTarget = Number(
      nutrition?.macros?.fiber_g || 0
    );

    const currentWeight = Number(form.weight_kg || 0);
    const targetWeight = Number(form.target_weight_kg || 0);

    const weightProgress =
      currentWeight > 0 && targetWeight > 0
        ? Math.min(
            100,
            Math.max(
              0,
              (currentWeight / targetWeight) * 100
            )
          )
        : 0;
  if (loading) {
    return (
      <div className="profile-page profile-loading">
        <div className="profile-loading-orb">
          <UserRound size={32} />
        </div>

        <h2>Loading your profile</h2>
        <p>Preparing your personalized wellness information...</p>
      </div>
    );
  }

  return (
    <div className="profile-page">
      <div className="profile-background-glow glow-one" />
      <div className="profile-background-glow glow-two" />

      <main className="profile-content">
        {/* HEADER */}
        <motion.header
          className="profile-header"
          initial={{ opacity: 0, y: -15 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.45 }}
        >
          <div className="profile-header-left">
            <button
              type="button"
              className="profile-back-button"
              onClick={() => navigate("/dashboard")}
            >
              <ArrowLeft size={17} />
              Dashboard
            </button>

            <div className="profile-title-row">
              <div className="profile-avatar">
                <UserRound size={28} />
              </div>

              <div>
                <span className="profile-kicker">
                  PERSONAL WELLNESS PROFILE
                </span>

                <h1>My Profile</h1>

                <p>
                  Manage your health, nutrition and lifestyle information.
                </p>
              </div>
            </div>
          </div>

          <div className="profile-header-right">
            <div className="profile-user-pill">
              <div className="profile-mini-avatar">
                <UserRound size={15} />
              </div>

              <span>{user?.username || "User"}</span>
            </div>

            {!editing ? (
              <button
                type="button"
                className="profile-edit-button"
                onClick={() => {
                  setEditing(true);
                  setSuccess("");
                  setError("");
                }}
              >
                <Edit3 size={17} />
                Edit Profile
              </button>
            ) : (
              <div className="profile-edit-actions">
                <button
                  type="button"
                  className="profile-cancel-button"
                  onClick={handleCancel}
                  disabled={saving}
                >
                  Cancel
                </button>

                <button
                  type="submit"
                  form="profile-form"
                  className="profile-save-button"
                  disabled={saving}
                >
                  <Save size={17} />

                  {saving ? "Saving..." : "Save Changes"}
                </button>
              </div>
            )}
          </div>
        </motion.header>

        {/* STATUS */}
        {(success || error) && (
          <motion.div
            className={`profile-status ${
              error ? "profile-status-error" : "profile-status-success"
            }`}
            initial={{ opacity: 0, y: -8 }}
            animate={{ opacity: 1, y: 0 }}
          >
            {error ? (
              <ShieldCheck size={18} />
            ) : (
              <Check size={18} />
            )}

            <span>{error || success}</span>
          </motion.div>
        )}

        <form id="profile-form" onSubmit={handleSave}>
          {/* ACCOUNT */}
          <motion.section
            className="profile-section"
            variants={sectionVariants}
            initial="hidden"
            animate="visible"
          >
            <div className="profile-section-heading">
              <div className="section-icon account-icon">
                <UserRound size={20} />
              </div>

              <div>
                <span>ACCOUNT</span>
                <h2>Personal Information</h2>
              </div>
            </div>

            <div className="profile-grid">
              <ProfileField
                label="Username"
                value={user?.username || "—"}
                readOnly
                disabled
              />

              <ProfileField
                label="User ID"
                value={user?.user_id || "—"}
                readOnly
                disabled
              />

              <ProfileField
                label="Email"
                value={user?.email || "—"}
                readOnly
                disabled
              />

              <ProfileInput
                label="Age"
                name="age"
                type="number"
                value={form.age}
                onChange={handleChange}
                disabled={!editing}
              />

              <ProfileSelect
                label="Gender"
                name="gender"
                value={form.gender}
                onChange={handleChange}
                disabled={!editing}
                options={[
                  ["male", "Male"],
                  ["female", "Female"],
                  ["other", "Other"],
                ]}
              />
            </div>
          </motion.section>

          {/* BODY */}
          <motion.section
            className="profile-section"
            variants={sectionVariants}
            initial="hidden"
            animate="visible"
          >
            <div className="profile-section-heading">
              <div className="section-icon body-icon">
                <Weight size={20} />
              </div>

              <div>
                <span>BODY METRICS</span>
                <h2>Your Measurements</h2>
              </div>
            </div>

            <div className="profile-grid">
              <ProfileInput
                label="Height"
                name="height_cm"
                type="number"
                suffix="cm"
                value={form.height_cm}
                onChange={handleChange}
                disabled={!editing}
              />

              <ProfileInput
                label="Current Weight"
                name="weight_kg"
                type="number"
                suffix="kg"
                step="0.1"
                value={form.weight_kg}
                onChange={handleChange}
                disabled={!editing}
              />

              <ProfileInput
                label="Target Weight"
                name="target_weight_kg"
                type="number"
                suffix="kg"
                step="0.1"
                value={form.target_weight_kg}
                onChange={handleChange}
                disabled={!editing}
              />

              <ProfileSelect
                label="Primary Goal"
                name="goal"
                value={form.goal}
                onChange={handleChange}
                disabled={!editing}
                options={[
                  ["weight loss", "Weight Loss"],
                  ["weight gain", "Weight Gain"],
                  ["maintenance", "Maintenance"],
                  ["muscle gain", "Muscle Gain"],
                ]}
              />
            </div>
          </motion.section>
          {/* NUTRITION INTELLIGENCE */}
<motion.section
  className="profile-section nutrition-intelligence-section"
  variants={sectionVariants}
  initial="hidden"
  animate="visible"
>
  <div className="profile-section-heading">
    <div className="section-icon nutrition-icon">
      <Activity size={20} />
    </div>

    <div>
      <span>NUTRITION INTELLIGENCE</span>
      <h2>Your Calculated Health Metrics</h2>
    </div>
  </div>

  <div className="nutrition-intelligence-grid">

    <NutritionMetric
      label="BMI"
      value={bmi ? bmi.toFixed(1) : "—"}
      detail={bmiCategory}
      accent="violet"
    />

    <NutritionMetric
      label="BMR"
      value={bmr ? `${Math.round(bmr)}` : "—"}
      detail="kcal / day"
      accent="blue"
    />

    <NutritionMetric
      label="TDEE"
      value={tdee ? `${Math.round(tdee)}` : "—"}
      detail="kcal / day"
      accent="cyan"
    />

    <NutritionMetric
      label="Daily Calories"
      value={
        calorieTarget
          ? `${Math.round(calorieTarget)}`
          : "—"
      }
      detail="personalized target"
      accent="green"
    />

  </div>

  <div className="macro-intelligence">

    <div className="macro-intelligence-header">
      <div>
        <span>DAILY MACRO TARGETS</span>
        <h3>Your nutrition balance</h3>
      </div>

      <ShieldCheck size={19} />
    </div>

    <div className="macro-intelligence-grid">

      <MacroMetric
        label="Protein"
        value={proteinTarget}
        unit="g"
        accent="violet"
      />

      <MacroMetric
        label="Carbohydrates"
        value={carbsTarget}
        unit="g"
        accent="blue"
      />

      <MacroMetric
        label="Fat"
        value={fatTarget}
        unit="g"
        accent="pink"
      />

      <MacroMetric
        label="Fiber"
        value={fiberTarget}
        unit="g"
        accent="green"
      />

    </div>
  </div>
</motion.section>
{/* GOAL PROGRESS */}
<motion.section
  className="profile-section goal-progress-section"
  variants={sectionVariants}
  initial="hidden"
  animate="visible"
>
  <div className="profile-section-heading">
    <div className="section-icon goal-icon">
      <Target size={20} />
    </div>

    <div>
      <span>GOAL PROGRESS</span>
      <h2>Your Weight Journey</h2>
    </div>
  </div>

  <div className="goal-progress-top">
    <div>
      <span>Current weight</span>
      <strong>{currentWeight || "—"} kg</strong>
    </div>

    <div className="goal-arrow">
      →
    </div>

    <div>
      <span>Target weight</span>
      <strong>{targetWeight || "—"} kg</strong>
    </div>
  </div>

  <div className="goal-progress-track">
    <motion.div
      className="goal-progress-fill"
      initial={{ width: 0 }}
      animate={{
        width: `${weightProgress}%`,
      }}
      transition={{
        duration: 1.1,
        ease: [0.22, 1, 0.36, 1],
      }}
    />
  </div>

  <div className="goal-progress-footer">
    <span>{Math.round(weightProgress)}% of target</span>

    <strong>
      Goal: {form.goal || "Not set"}
    </strong>
  </div>
</motion.section>
          {/* DIET */}
          <motion.section
            className="profile-section"
            variants={sectionVariants}
            initial="hidden"
            animate="visible"
          >
            <div className="profile-section-heading">
              <div className="section-icon diet-icon">
                <Utensils size={20} />
              </div>

              <div>
                <span>NUTRITION</span>
                <h2>Diet & Food Preferences</h2>
              </div>
            </div>

            <div className="profile-grid">
              <ProfileSelect
                label="Diet Type"
                name="diet_type"
                value={form.diet_type}
                onChange={handleChange}
                disabled={!editing}
                options={[
                  ["vegetarian", "Vegetarian"],
                  ["non-vegetarian", "Non-Vegetarian"],
                  ["vegan", "Vegan"],
                ]}
              />

              <ProfileInput
                label="Food Preferences"
                name="food_preferences"
                value={form.food_preferences}
                onChange={handleChange}
                disabled={!editing}
                placeholder="e.g. High protein, Indian food"
              />

              <ProfileInput
                label="Allergies"
                name="allergies"
                value={form.allergies}
                onChange={handleChange}
                disabled={!editing}
                placeholder="e.g. Peanut, lactose"
              />

              <ProfileInput
                label="Medical Conditions"
                name="medical_conditions"
                value={form.medical_conditions}
                onChange={handleChange}
                disabled={!editing}
                placeholder="None if not applicable"
              />
            </div>
          </motion.section>

          {/* HEALTH */}
          <motion.section
            className="profile-section"
            variants={sectionVariants}
            initial="hidden"
            animate="visible"
          >
            <div className="profile-section-heading">
              <div className="section-icon health-icon">
                <HeartPulse size={20} />
              </div>

              <div>
                <span>HEALTH & SAFETY</span>
                <h2>Health Conditions</h2>
              </div>
            </div>

            <div className="health-toggle-grid">
              <HealthToggle
                label="Diabetes"
                name="has_diabetes"
                checked={form.has_diabetes}
                onChange={handleChange}
                disabled={!editing}
              />

              <HealthToggle
                label="Hypertension"
                name="has_hypertension"
                checked={form.has_hypertension}
                onChange={handleChange}
                disabled={!editing}
              />

              <HealthToggle
                label="Thyroid"
                name="has_thyroid"
                checked={form.has_thyroid}
                onChange={handleChange}
                disabled={!editing}
              />

              <HealthToggle
                label="Recent Surgery"
                name="recent_surgery"
                checked={form.recent_surgery}
                onChange={handleChange}
                disabled={!editing}
              />
            </div>

            {form.recent_surgery && (
              <div className="profile-full-field">
                <ProfileInput
                  label="Surgery Details"
                  name="surgery_details"
                  value={form.surgery_details}
                  onChange={handleChange}
                  disabled={!editing}
                  placeholder="Describe recent surgery"
                />
              </div>
            )}
          </motion.section>

          {/* LIFESTYLE */}
          <motion.section
            className="profile-section"
            variants={sectionVariants}
            initial="hidden"
            animate="visible"
          >
            <div className="profile-section-heading">
              <div className="section-icon lifestyle-icon">
                <Activity size={20} />
              </div>

              <div>
                <span>LIFESTYLE</span>
                <h2>Daily Activity & Recovery</h2>
              </div>
            </div>

            <div className="profile-grid">
              <ProfileSelect
                label="Activity Level"
                name="activity_level"
                value={form.activity_level}
                onChange={handleChange}
                disabled={!editing}
                options={[
                  ["sedentary", "Sedentary"],
                  ["light", "Light"],
                  ["moderate", "Moderate"],
                  ["active", "Active"],
                  ["very_active", "Very Active"],
                ]}
              />

              <ProfileInput
                label="Exercise Frequency"
                name="exercise_frequency"
                value={form.exercise_frequency}
                onChange={handleChange}
                disabled={!editing}
                placeholder="e.g. 3-4 times per week"
              />

              <ProfileInput
                label="Sleep Hours"
                name="sleep_hours"
                type="number"
                suffix="hours"
                step="0.5"
                value={form.sleep_hours}
                onChange={handleChange}
                disabled={!editing}
              />

              <div className="profile-info-card">
                <Moon size={18} />
                <div>
                  <strong>Recovery matters</strong>
                  <span>
                    Your sleep information helps personalize nutrition
                    recommendations.
                  </span>
                </div>
              </div>
            </div>
          </motion.section>

          {/* SAVE BAR */}
          {editing && (
            <motion.div
              className="profile-bottom-save"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
            >
              <div>
                <strong>Changes ready?</strong>
                <span>
                  Save your updated wellness information.
                </span>
              </div>

              <button
                type="submit"
                className="profile-save-button profile-save-large"
                disabled={saving}
              >
                <Save size={18} />
                {saving ? "Saving Profile..." : "Save Profile"}
              </button>
            </motion.div>
          )}
        </form>
      </main>
    </div>
  );
}


/* ============================================================
   REUSABLE FIELD COMPONENTS
   ============================================================ */

function ProfileInput({
  label,
  name,
  type = "text",
  value,
  onChange,
  disabled,
  placeholder,
  suffix,
  step,
}) {
  return (
    <div className="profile-field">
      <label htmlFor={name}>{label}</label>

      <div className="profile-input-wrapper">
        <input
          id={name}
          name={name}
          type={type}
          value={value}
          onChange={onChange}
          disabled={disabled}
          placeholder={placeholder}
          step={step}
        />

        {suffix && <span className="input-suffix">{suffix}</span>}
      </div>
    </div>
  );
}


function ProfileSelect({
  label,
  name,
  value,
  onChange,
  disabled,
  options,
}) {
  return (
    <div className="profile-field">
      <label htmlFor={name}>{label}</label>

      <select
        id={name}
        name={name}
        value={value}
        onChange={onChange}
        disabled={disabled}
      >
        <option value="">Select {label}</option>

        {options.map(([optionValue, optionLabel]) => (
          <option key={optionValue} value={optionValue}>
            {optionLabel}
          </option>
        ))}
      </select>
    </div>
  );
}


function ProfileField({
  label,
  value,
  disabled,
}) {
  return (
    <div className="profile-field">
      <label>{label}</label>

      <div className="profile-readonly-field">
        {value}

        {disabled && (
          <ShieldCheck size={15} />
        )}
      </div>
    </div>
  );
}


function HealthToggle({
  label,
  name,
  checked,
  onChange,
  disabled,
}) {
  return (
    <label
      className={`health-toggle ${
        checked ? "health-toggle-active" : ""
      } ${disabled ? "health-toggle-disabled" : ""}`}
    >
      <div className="health-toggle-info">
        <div className="health-toggle-icon">
          <HeartPulse size={17} />
        </div>

        <span>{label}</span>
      </div>

      <input
        type="checkbox"
        name={name}
        checked={checked}
        onChange={onChange}
        disabled={disabled}
      />

      <span className="custom-switch">
        <span />
      </span>
    </label>
  );
}
function NutritionMetric({
  label,
  value,
  detail,
  accent,
}) {
  return (
    <div className={`nutrition-metric nutrition-${accent}`}>
      <span>{label}</span>

      <strong>{value}</strong>

      <small>{detail}</small>
    </div>
  );
}


function MacroMetric({
  label,
  value,
  unit,
  accent,
}) {
  return (
    <div className={`macro-intelligence-item macro-${accent}`}>
      <div>
        <span>{label}</span>
        <strong>
          {Number(value || 0).toFixed(1)}
          <small>{unit}</small>
        </strong>
      </div>

      <div className="macro-dot" />
    </div>
  );
}