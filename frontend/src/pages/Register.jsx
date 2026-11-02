import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { motion } from "framer-motion";

import {
  Lock,
  User,
  Mail,
  Loader2,
  ArrowRight,
  Sparkles,
  ShieldCheck,
  Phone,
  KeyRound,
} from "lucide-react";

import api from "../services/api";
import { useAuth } from "../context/AuthContext";
import "./Auth.css";

export default function Register() {
  const [form, setForm] = useState({
    username: "",
    email: "",
    phone_number: "",
    password: "",
    confirmPassword: "",
  });

  const [otp, setOtp] = useState("");
  const [otpSent, setOtpSent] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [loading, setLoading] = useState(false);
  const [verified, setVerified] = useState(false);

  const { login } = useAuth();
  const navigate = useNavigate();

  // Handle form input changes
  const handleChange = (e) => {
    const { name, value } = e.target;

    setForm((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  // Request OTP from backend
  const handleSendOTP = async () => {
    setError("");
    setSuccess("");

    if (!form.username.trim() || !form.email.trim()) {
      setError("Please enter your username and email.");
      return;
    }

    if (form.username.trim().length < 3) {
      setError("Username must contain at least 3 characters.");
      return;
    }

    const phone = form.phone_number.replace(/\D/g, "");

    if (!/^\d{10,15}$/.test(phone)) {
      setError("Please enter a valid mobile number.");
      return;
    }

    if (form.password.length < 8) {
      setError("Password must contain at least 8 characters.");
      return;
    }

    if (form.password.length > 128) {
      setError("Password cannot exceed 128 characters.");
      return;
    }

    if (form.password !== form.confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    setLoading(true);

    try {
      const response = await api.post(
        "/api/auth/demo-otp/send",
        {
          username: form.username.trim(),
          email: form.email.trim(),
          phone_number: phone,
          password: form.password,
        }
      );

      setOtpSent(true);
      setOtp("");
      setVerified(false);

      if (response.data.demo_otp) {
        setSuccess(
          `Demo OTP: ${response.data.demo_otp} — valid for 5 minutes.`
        );
      } else {
        setSuccess(
          response.data.message ||
            "Verification code sent to your email."
        );
      }
    } catch (err) {
      console.error("SEND OTP ERROR:", err);

      const detail = err.response?.data?.detail;

      setError(
        Array.isArray(detail)
          ? detail
              .map((item) => item.msg || "Invalid input")
              .join(", ")
          : detail ||
              "Unable to send OTP. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  // Verify OTP and create account
  const handleVerifyOTP = async (e) => {
    e.preventDefault();

    setError("");
    setSuccess("");

    if (!otpSent) {
      setError("Please request an OTP first.");
      return;
    }

    if (!/^\d{6}$/.test(otp)) {
      setError("Please enter the six-digit OTP.");
      return;
    }

    setLoading(true);

    try {
      // Backend verifies OTP and creates the account.
      await api.post(
        "/api/auth/demo-otp/verify",
        {
          email: form.email.trim(),
          otp: otp.trim(),
        }
      );

      setVerified(true);

      setSuccess(
        "Account created successfully. Logging you in..."
      );

      // Use existing login and JWT authentication.
      await login(
        form.username.trim(),
        form.password
      );

      // Preserve existing registration destination.
      navigate("/profile-setup", {
        replace: true,
      });
    } catch (err) {
      console.error("OTP VERIFICATION ERROR:", err);

      const detail = err.response?.data?.detail;

      setError(
        Array.isArray(detail)
          ? detail
              .map((item) => item.msg || "Invalid input")
              .join(", ")
          : detail ||
              err.message ||
              "OTP verification failed. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  // Return to registration details
  const handleEditDetails = () => {
    setOtpSent(false);
    setOtp("");
    setError("");
    setSuccess("");
    setVerified(false);
  };

  return (
    <div className="auth-page">
      <motion.div
        className="auth-card"
        initial={{ opacity: 0, y: 18 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.45 }}
      >
        {/* Existing animated icon */}
        <div
          style={{
            width: 48,
            height: 48,
            display: "grid",
            placeItems: "center",
            borderRadius: 15,
            margin: "0 auto 16px",
            background:
              "linear-gradient(135deg, #6366f1, #8b5cf6)",
            color: "white",
            boxShadow:
              "0 12px 25px rgba(99, 102, 241, 0.22)",
          }}
        >
          <Sparkles size={23} />
        </div>

        <h1 className="auth-title">
          Create your account
        </h1>

        <p className="auth-subtitle">
          Start your personalized nutrition journey
        </p>

        <form
          onSubmit={handleVerifyOTP}
          className="auth-form"
        >
          {/* Username */}
          <div className="auth-field">
            <User
              size={18}
              className="auth-icon"
            />

            <input
              type="text"
              name="username"
              placeholder="Username"
              value={form.username}
              onChange={handleChange}
              minLength={3}
              maxLength={50}
              autoComplete="username"
              disabled={otpSent || loading}
              required
            />
          </div>

          {/* Email */}
          <div className="auth-field">
            <Mail
              size={18}
              className="auth-icon"
            />

            <input
              type="email"
              name="email"
              placeholder="Email address"
              value={form.email}
              onChange={handleChange}
              autoComplete="email"
              disabled={otpSent || loading}
              required
            />
          </div>

          {/* Mobile number */}
          <div className="auth-field">
            <Phone
              size={18}
              className="auth-icon"
            />

            <input
              type="tel"
              name="phone_number"
              placeholder="Mobile number"
              value={form.phone_number}
              onChange={handleChange}
              autoComplete="tel"
              disabled={otpSent || loading}
              required
            />
          </div>

          {/* Password */}
          <div className="auth-field">
            <Lock
              size={18}
              className="auth-icon"
            />

            <input
              type="password"
              name="password"
              placeholder="Password (minimum 8 characters)"
              value={form.password}
              onChange={handleChange}
              minLength={8}
              maxLength={128}
              autoComplete="new-password"
              disabled={otpSent || loading}
              required
            />
          </div>

          {/* Confirm password */}
          <div className="auth-field">
            <Lock
              size={18}
              className="auth-icon"
            />

            <input
              type="password"
              name="confirmPassword"
              placeholder="Confirm password"
              value={form.confirmPassword}
              onChange={handleChange}
              autoComplete="new-password"
              disabled={otpSent || loading}
              required
            />
          </div>

          {/* OTP input */}
          {otpSent && (
            <div className="auth-field">
              <KeyRound
                size={18}
                className="auth-icon"
              />

              <input
                type="text"
                name="otp"
                placeholder="Enter 6-digit OTP"
                value={otp}
                onChange={(e) => {
                  const value = e.target.value
                    .replace(/\D/g, "")
                    .slice(0, 6);

                  setOtp(value);
                }}
                inputMode="numeric"
                pattern="[0-9]{6}"
                maxLength={6}
                autoComplete="one-time-code"
                disabled={loading || verified}
                required
              />
            </div>
          )}

          {/* Error message */}
          {error && (
            <p
              className="auth-error"
              role="alert"
            >
              {error}
            </p>
          )}

          {/* Success message */}
          {success && (
            <p
              role="status"
              style={{
                color: "#15803d",
                fontSize: 13,
                textAlign: "center",
                overflowWrap: "anywhere",
              }}
            >
              {success}
            </p>
          )}

          {/* Send OTP button */}
          {!otpSent ? (
            <button
              type="button"
              className="auth-button"
              onClick={handleSendOTP}
              disabled={loading}
            >
              {loading ? (
                <>
                  <Loader2
                    size={18}
                    className="spin"
                  />
                  Sending OTP...
                </>
              ) : (
                <>
                  Send Demo OTP
                  <ArrowRight size={18} />
                </>
              )}
            </button>
          ) : (
            <>
              {/* Verify OTP button */}
              <button
                type="submit"
                className="auth-button"
                disabled={loading || verified}
              >
                {loading ? (
                  <>
                    <Loader2
                      size={18}
                      className="spin"
                    />
                    Verifying...
                  </>
                ) : (
                  <>
                    Verify OTP & Create Account
                    <ShieldCheck size={18} />
                  </>
                )}
              </button>

              {/* Edit registration details */}
              <button
                type="button"
                onClick={handleEditDetails}
                disabled={loading}
                style={{
                  background: "transparent",
                  border: "none",
                  color: "#6366f1",
                  cursor: "pointer",
                  padding: 10,
                  fontSize: 13,
                }}
              >
                Edit registration details
              </button>
            </>
          )}
        </form>

        {/* Security message */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 7,
            justifyContent: "center",
            color: "#64748b",
            fontSize: 12,
            marginTop: 17,
          }}
        >
          <ShieldCheck size={15} />
          Your account information is protected.
        </div>

        {/* Login link */}
        <p className="auth-footer">
          Already have an account?{" "}
          <Link to="/login">
            Log In
          </Link>
        </p>
      </motion.div>
    </div>
  );
}