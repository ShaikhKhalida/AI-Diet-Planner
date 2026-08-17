import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import {
  Activity,
  ArrowRight,
  Check,
  ChevronLeft,
  Dumbbell,
  HeartPulse,
  Moon,
  Ruler,
  Scale,
  ShieldCheck,
  Sparkles,
  Target,
  Utensils,
} from "lucide-react";
import api from "../services/api";
import "./HealthProfile.css";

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

export default function HealthProfile() {
  const navigate = useNavigate();

  const [form, setForm] = useState(initialForm);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const updateField = (name, value) => {
    setForm((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    if (!form.age || !form.gender || !form.height_cm || !form.weight_kg) {
      setError("Please complete your age, gender, height and weight.");
      return;
    }

    if (!form.goal || !form.activity_level || !form.diet_type) {
      setError("Please complete your goal, activity level and diet type.");
      return;
    }

    setLoading(true);

    try {
      const payload = {
        age: Number(form.age),
        gender: form.gender,
        height_cm: Number(form.height_cm),
        weight_kg: Number(form.weight_kg),
        target_weight_kg: Number(form.target_weight_kg || form.weight_kg),
        goal: form.goal,
        activity_level: form.activity_level,
        diet_type: form.diet_type,
        food_preferences: form.food_preferences || "none",
        allergies: form.allergies || "none",
        medical_conditions: form.medical_conditions || "none",
        has_diabetes: form.has_diabetes,
        has_hypertension: form.has_hypertension,
        has_thyroid: form.has_thyroid,
        recent_surgery: form.recent_surgery,
        surgery_details: form.surgery_details || "none",
        exercise_frequency: form.exercise_frequency || "none",
        sleep_hours: Number(form.sleep_hours || 7),
      };

      await api.post("/api/profile", payload);

      navigate("/dashboard", { replace: true });
    } catch (err) {
      console.error("PROFILE SAVE ERROR:", err);

      const detail = err.response?.data?.detail;

      if (Array.isArray(detail)) {
        setError(
          detail
            .map((item) => item.msg || "Invalid profile information")
            .join(", ")
        );
      } else {
        setError(
          detail ||
            "We couldn't save your health profile. Please check your information and try again."
        );
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="health-profile-page">
      <div className="health-profile-glow glow-one" />
      <div className="health-profile-glow glow-two" />

      <motion.div
        className="health-profile-container"
        initial={{ opacity: 0, y: 24 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <div className="health-profile-header">
          <div className="profile-brand">
            <div className="profile-brand-icon">
              <Sparkles size={22} />
            </div>

            <span>AI Diet Planner</span>
          </div>

          <div className="profile-progress">
            <span>Profile setup</span>
            <div className="progress-track">
              <div className="progress-fill" />
            </div>
            <span>Almost there</span>
          </div>
        </div>

        <div className="health-profile-hero">
          <div>
            <div className="hero-badge">
              <HeartPulse size={15} />
              Personalized wellness
            </div>

            <h1>
              Let’s build your
              <span> nutrition profile.</span>
            </h1>

            <p>
              Tell us about yourself so the AI can calculate your nutrition
              targets and create a personalized meal plan.
            </p>
          </div>

          <div className="hero-icon">
            <Activity size={42} />
          </div>
        </div>

        <form onSubmit={handleSubmit}>
          <section className="profile-section">
            <div className="section-heading">
              <div className="section-icon">
                <Ruler size={20} />
              </div>

              <div>
                <h2>Basic information</h2>
                <p>Your body measurements help us calculate your needs.</p>
              </div>
            </div>

            <div className="profile-grid">
              <Field label="Age" suffix="years">
                <input
                  type="number"
                  min="1"
                  max="120"
                  value={form.age}
                  onChange={(e) => updateField("age", e.target.value)}
                  placeholder="e.g. 25"
                />
              </Field>

              <Field label="Gender">
                <select
                  value={form.gender}
                  onChange={(e) => updateField("gender", e.target.value)}
                >
                  <option value="">Select gender</option>
                  <option value="male">Male</option>
                  <option value="female">Female</option>
                  <option value="other">Other</option>
                </select>
              </Field>

              <Field label="Height" suffix="cm">
                <input
                  type="number"
                  min="50"
                  max="250"
                  value={form.height_cm}
                  onChange={(e) => updateField("height_cm", e.target.value)}
                  placeholder="e.g. 175"
                />
              </Field>

              <Field label="Current weight" suffix="kg">
                <input
                  type="number"
                  min="10"
                  max="400"
                  step="0.1"
                  value={form.weight_kg}
                  onChange={(e) => updateField("weight_kg", e.target.value)}
                  placeholder="e.g. 70"
                />
              </Field>

              <Field label="Target weight" suffix="kg">
                <input
                  type="number"
                  min="10"
                  max="400"
                  step="0.1"
                  value={form.target_weight_kg}
                  onChange={(e) =>
                    updateField("target_weight_kg", e.target.value)
                  }
                  placeholder="e.g. 75"
                />
              </Field>
            </div>
          </section>

          <section className="profile-section">
            <div className="section-heading">
              <div className="section-icon">
                <Target size={20} />
              </div>

              <div>
                <h2>Your goal</h2>
                <p>What would you like your personalized plan to achieve?</p>
              </div>
            </div>

            <div className="choice-grid">
              <Choice
                icon={<Scale size={20} />}
                title="Weight loss"
                description="Reduce body weight gradually"
                selected={form.goal === "weight_loss"}
                onClick={() => updateField("goal", "weight_loss")}
              />

              <Choice
                icon={<Dumbbell size={20} />}
                title="Weight gain"
                description="Gain weight with better nutrition"
                selected={form.goal === "weight_gain"}
                onClick={() => updateField("goal", "weight_gain")}
              />

              <Choice
                icon={<Activity size={20} />}
                title="Maintenance"
                description="Maintain your current weight"
                selected={form.goal === "maintenance"}
                onClick={() => updateField("goal", "maintenance")}
              />
            </div>
          </section>

          <section className="profile-section">
            <div className="section-heading">
              <div className="section-icon">
                <Activity size={20} />
              </div>

              <div>
                <h2>Activity & lifestyle</h2>
                <p>Help us understand your daily routine.</p>
              </div>
            </div>

            <div className="profile-grid">
              <Field label="Activity level">
                <select
                  value={form.activity_level}
                  onChange={(e) =>
                    updateField("activity_level", e.target.value)
                  }
                >
                  <option value="">Select activity</option>
                  <option value="sedentary">Sedentary</option>
                  <option value="light">Lightly active</option>
                  <option value="moderate">Moderately active</option>
                  <option value="active">Very active</option>
                  <option value="very_active">Extremely active</option>
                </select>
              </Field>

              <Field label="Exercise frequency">
                <select
                  value={form.exercise_frequency}
                  onChange={(e) =>
                    updateField("exercise_frequency", e.target.value)
                  }
                >
                  <option value="">Select frequency</option>
                  <option value="none">None</option>
                  <option value="1-2 times per week">
                    1-2 times per week
                  </option>
                  <option value="3-4 times per week">
                    3-4 times per week
                  </option>
                  <option value="5-6 times per week">
                    5-6 times per week
                  </option>
                  <option value="daily">Daily</option>
                </select>
              </Field>

              <Field label="Sleep" suffix="hours">
                <input
                  type="number"
                  min="1"
                  max="24"
                  step="0.5"
                  value={form.sleep_hours}
                  onChange={(e) => updateField("sleep_hours", e.target.value)}
                  placeholder="e.g. 7"
                />
              </Field>

              <Field label="Diet type">
                <select
                  value={form.diet_type}
                  onChange={(e) => updateField("diet_type", e.target.value)}
                >
                  <option value="">Select diet</option>
                  <option value="vegetarian">Vegetarian</option>
                  <option value="non-vegetarian">Non-vegetarian</option>
                  <option value="vegan">Vegan</option>
                </select>
              </Field>
            </div>

            <div className="profile-grid profile-grid-single">
              <Field label="Food preferences">
                <input
                  type="text"
                  value={form.food_preferences}
                  onChange={(e) =>
                    updateField("food_preferences", e.target.value)
                  }
                  placeholder="e.g. Indian food, high protein, no preference"
                />
              </Field>

              <Field label="Allergies">
                <input
                  type="text"
                  value={form.allergies}
                  onChange={(e) => updateField("allergies", e.target.value)}
                  placeholder="e.g. peanuts, milk, none"
                />
              </Field>
            </div>
          </section>

          <section className="profile-section">
            <div className="section-heading">
              <div className="section-icon">
                <ShieldCheck size={20} />
              </div>

              <div>
                <h2>Health & safety</h2>
                <p>
                  These details help the planner avoid unsuitable
                  recommendations.
                </p>
              </div>
            </div>

            <div className="health-toggle-grid">
              <HealthToggle
                title="Diabetes"
                description="I have diabetes"
                checked={form.has_diabetes}
                onChange={(value) => updateField("has_diabetes", value)}
              />

              <HealthToggle
                title="Hypertension"
                description="I have high blood pressure"
                checked={form.has_hypertension}
                onChange={(value) => updateField("has_hypertension", value)}
              />

              <HealthToggle
                title="Thyroid"
                description="I have a thyroid condition"
                checked={form.has_thyroid}
                onChange={(value) => updateField("has_thyroid", value)}
              />

              <HealthToggle
                title="Recent surgery"
                description="I recently had surgery"
                checked={form.recent_surgery}
                onChange={(value) => updateField("recent_surgery", value)}
              />
            </div>

            <div className="profile-grid profile-grid-single">
              <Field label="Other medical conditions">
                <textarea
                  value={form.medical_conditions}
                  onChange={(e) =>
                    updateField("medical_conditions", e.target.value)
                  }
                  placeholder="Tell us about any other conditions, or write 'none'."
                  rows="3"
                />
              </Field>

              {form.recent_surgery && (
                <Field label="Surgery details">
                  <textarea
                    value={form.surgery_details}
                    onChange={(e) =>
                      updateField("surgery_details", e.target.value)
                    }
                    placeholder="Briefly describe the surgery and when it happened."
                    rows="3"
                  />
                </Field>
              )}
            </div>
          </section>

          {error && (
            <motion.div
              className="profile-error"
              initial={{ opacity: 0, y: -5 }}
              animate={{ opacity: 1, y: 0 }}
            >
              {error}
            </motion.div>
          )}

          <div className="profile-submit-area">
            <div className="privacy-note">
              <ShieldCheck size={18} />
              <span>Your information is used to personalize your plan.</span>
            </div>

            <button
              type="submit"
              className="profile-submit"
              disabled={loading}
            >
              {loading ? (
                "Creating your plan..."
              ) : (
                <>
                  Continue to Dashboard
                  <ArrowRight size={19} />
                </>
              )}
            </button>
          </div>
        </form>
      </motion.div>
    </div>
  );
}

function Field({ label, suffix, children }) {
  return (
    <label className="profile-field">
      <span>{label}</span>

      <div className="input-wrapper">
        {children}
        {suffix && <small>{suffix}</small>}
      </div>
    </label>
  );
}

function Choice({ icon, title, description, selected, onClick }) {
  return (
    <button
      type="button"
      className={`goal-choice ${selected ? "selected" : ""}`}
      onClick={onClick}
    >
      <div className="choice-icon">{icon}</div>

      <div className="choice-content">
        <strong>{title}</strong>
        <span>{description}</span>
      </div>

      {selected && (
        <div className="choice-check">
          <Check size={15} />
        </div>
      )}
    </button>
  );
}

function HealthToggle({ title, description, checked, onChange }) {
  return (
    <button
      type="button"
      className={`health-toggle ${checked ? "checked" : ""}`}
      onClick={() => onChange(!checked)}
    >
      <div>
        <strong>{title}</strong>
        <span>{description}</span>
      </div>

      <div className="toggle-switch">
        <div className="toggle-dot" />
      </div>
    </button>
  );
}