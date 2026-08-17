import axios from "axios";

const apiHost = window.location.hostname;

const api = axios.create({
    baseURL: `http://${apiHost}:8000`,
});

// Attach the JWT to every request automatically
api.interceptors.request.use((config) => {
    const token = localStorage.getItem("token");

    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
});

// If the token is invalid/expired, boot the user back to login
api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response && error.response.status === 401) {
            localStorage.removeItem("token");
            window.location.href = "/login";
        }

        return Promise.reject(error);
    }
);

export default api;