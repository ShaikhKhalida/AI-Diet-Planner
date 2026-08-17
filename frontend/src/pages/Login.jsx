import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import {
  ArrowRight,
  Check,
  Eye,
  EyeOff,
  LockKeyhole,
  Sparkles,
  UserRound,
  Zap,
} from "lucide-react";

import { useAuth } from "../context/AuthContext";
import "./Auth.css";

const features = [
  "Personalized nutrition plans",
  "Medical safety-aware recommendations",
  "AI-powered nutrition guidance",
];

export default function Login() {
  const navigate = useNavigate();

  const { login } = useAuth();

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();

    setError("");

    if (!username.trim()) {
      setError("Please enter your username.");
      return;
    }

    if (!password) {
      setError("Please enter your password.");
      return;
    }

    try {
      setIsSubmitting(true);

      await login(username.trim(), password);

      window.location.href = "/dashboard";
    } catch (err) {
      console.error("Login error:", err);

      const detail = err?.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : "Invalid username or password."
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <main className="auth-page">
      {/* Animated background */}
      <div className="auth-bg">
        <motion.div
          className="auth-orb auth-orb-blue"
          animate={{
            x: [0, 60, 0],
            y: [0, -35, 0],
            scale: [1, 1.12, 1],
          }}
          transition={{
            duration: 9,
            repeat: Infinity,
            ease: "easeInOut",
          }}
        />

        <motion.div
          className="auth-orb auth-orb-purple"
          animate={{
            x: [0, -50, 0],
            y: [0, 40, 0],
            scale: [1, 1.08, 1],
          }}
          transition={{
            duration: 10,
            repeat: Infinity,
            ease: "easeInOut",
          }}
        />

        <div className="auth-grid" />
      </div>

      <div className="auth-shell">

        {/* LEFT SIDE */}
        <motion.section
          className="auth-showcase"
          initial={{ opacity: 0, x: -35 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.7 }}
        >
          <div className="brand">
            <motion.div
              className="brand-mark"
              animate={{
                rotate: [0, 5, -5, 0],
              }}
              transition={{
                duration: 5,
                repeat: Infinity,
              }}
            >
              <Sparkles size={23} />
            </motion.div>

            <div>
              <strong>AI Diet Planner</strong>
              <span>Nutrition intelligence</span>
            </div>
          </div>

          <div className="showcase-content">
            <div className="showcase-badge">
              <span className="live-dot" />
              AI WELLNESS PLATFORM
            </div>

            <h1>
              Nutrition that
              <br />
              <span>understands you.</span>
            </h1>

            <p className="showcase-description">
              Your personalized nutrition and wellness companion,
              designed around your goals, preferences and lifestyle.
            </p>

            <div className="feature-list">
              {features.map((feature, index) => (
                <motion.div
                  key={feature}
                  className="feature-item"
                  initial={{ opacity: 0, x: -15 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{
                    delay: 0.35 + index * 0.1,
                  }}
                >
                  <div className="feature-check">
                    <Check size={13} />
                  </div>

                  <span>{feature}</span>
                </motion.div>
              ))}
            </div>
          </div>

          {/* Floating AI card */}
          <motion.div
            className="floating-ai-card"
            animate={{
              y: [0, -8, 0],
            }}
            transition={{
              duration: 4,
              repeat: Infinity,
              ease: "easeInOut",
            }}
          >
            <div className="floating-ai-icon">
              <Zap size={18} />
            </div>

            <div>
              <span>SMART RECOMMENDATIONS</span>
              <strong>Built around your goals</strong>
            </div>

            <div className="ai-pulse" />
          </motion.div>
        </motion.section>

        {/* RIGHT SIDE */}
        <motion.section
          className="login-section"
          initial={{ opacity: 0, x: 35 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{
            duration: 0.7,
            delay: 0.1,
          }}
        >
          <div className="login-card">

            <div className="login-header">
              <span className="login-kicker">
                WELCOME BACK
              </span>

              <h2>Sign in to your journey.</h2>

              <p>
                Continue where you left off and stay on track
                with your personalized wellness plan.
              </p>
            </div>

            <form
              className="login-form"
              onSubmit={handleSubmit}
            >
              {/* Username */}
              <div className="field">
                <label htmlFor="username">
                  Username
                </label>

                <div className="input-container">
                  <UserRound size={18} />

                  <input
                    id="username"
                    type="text"
                    placeholder="Enter your username"
                    value={username}
                    onChange={(event) =>
                      setUsername(event.target.value)
                    }
                    autoComplete="username"
                  />
                </div>
              </div>

              {/* Password */}
              <div className="field">
                <div className="password-label-row">
                  <label htmlFor="password">
                    Password
                  </label>
                </div>

                <div className="input-container">
                  <LockKeyhole size={18} />

                  <input
                    id="password"
                    type={showPassword ? "text" : "password"}
                    placeholder="Enter your password"
                    value={password}
                    onChange={(event) =>
                      setPassword(event.target.value)
                    }
                    autoComplete="current-password"
                  />

                  <button
                    type="button"
                    className="eye-button"
                    onClick={() =>
                      setShowPassword((value) => !value)
                    }
                    aria-label={
                      showPassword
                        ? "Hide password"
                        : "Show password"
                    }
                  >
                    {showPassword ? (
                      <EyeOff size={17} />
                    ) : (
                      <Eye size={17} />
                    )}
                  </button>
                </div>
              </div>

              {/* Error */}
              {error && (
                <motion.div
                  className="login-error"
                  initial={{
                    opacity: 0,
                    height: 0,
                  }}
                  animate={{
                    opacity: 1,
                    height: "auto",
                  }}
                >
                  {error}
                </motion.div>
              )}

              {/* Submit */}
              <motion.button
                type="submit"
                className="login-button"
                disabled={isSubmitting}
                whileHover={
                  !isSubmitting
                    ? {
                        y: -2,
                        scale: 1.01,
                      }
                    : {}
                }
                whileTap={
                  !isSubmitting
                    ? {
                        scale: 0.98,
                      }
                    : {}
                }
              >
                {isSubmitting ? (
                  <>
                    <span className="button-spinner" />
                    Signing in...
                  </>
                ) : (
                  <>
                    Sign in
                    <ArrowRight size={18} />
                  </>
                )}
              </motion.button>
            </form>

            <div className="login-divider">
              <span>OR</span>
            </div>

            <div className="register-prompt">
              <span>Don't have an account?</span>

              <Link to="/register">
                Create account
                <ArrowRight size={15} />
              </Link>
            </div>

            <div className="secure-note">
              <LockKeyhole size={13} />
              <span>Your account is securely protected</span>
            </div>
          </div>
        </motion.section>
      </div>
    </main>
  );
}