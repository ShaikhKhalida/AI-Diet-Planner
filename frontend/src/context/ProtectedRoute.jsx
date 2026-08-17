import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function ProtectedRoute({ children }) {
  const { user, loading } = useAuth();
  const location = useLocation();

  console.log("PROTECTED ROUTE CURRENT VERSION", {
    user,
    loading,
    path: location.pathname,
  });

  if (loading) {
    return (
      <div
        style={{
          minHeight: "100vh",
          display: "grid",
          placeItems: "center",
          background: "#070a12",
          color: "#ffffff",
          fontFamily: "Inter, sans-serif",
          fontSize: "18px",
        }}
      >
        Loading...
      </div>
    );
  }

  if (!user) {
    console.log("PROTECTED ROUTE: NO USER → LOGIN");
    return <Navigate to="/login" replace state={{ from: location }} />;
  }

  console.log("PROTECTED ROUTE: USER FOUND → DASHBOARD");

  return children;
}