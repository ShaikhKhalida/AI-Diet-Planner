import { createContext, useContext, useState, useEffect } from "react";
import api from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem("token");
    if (!token) {
      setLoading(false);
      return;
    }
    api
  .get("/api/auth/me")
  .then((res) => {
    console.log("🔥 AUTH ME SUCCESS:", res.data);
    setUser(res.data);
    console.log("🔥 USER SET TO:", res.data);
  })
  .catch((err) => {
    console.log("🔥 AUTH ME ERROR:", err);
    localStorage.removeItem("token");
  })
  .finally(() => {
    console.log("🔥 AUTH LOADING FINISHED");
    setLoading(false);
  });
  }, []);

  const login = async (username, password) => {
    const res = await api.post("/api/auth/login", { username, password });
    localStorage.setItem("token", res.data.access_token);
    const me = await api.get("/api/auth/me");

console.log("🔥 LOGIN ME SUCCESS:", me.data);

setUser(me.data);

console.log("🔥 LOGIN USER SET:", me.data);

return me.data;
  };

  const register = async (payload) => {
    // payload: { username, email, password }
    await api.post("/api/auth/register", payload);
    return login(payload.username, payload.password);
  };

  const logout = () => {
    localStorage.removeItem("token");
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);