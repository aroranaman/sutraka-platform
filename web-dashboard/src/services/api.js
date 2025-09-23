import axios from "axios";

// API Base URLs - connecting to your backend services!
const API_BASE_URL = "http://localhost:8081"; // Your API Gateway
const USER_SERVICE_URL = "http://localhost:3010"; // Direct to User Service

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    "Content-Type": "application/json",
  },
});

// Create direct user service instance for auth
const userApi = axios.create({
  baseURL: USER_SERVICE_URL,
  timeout: 10000,
  headers: {
    "Content-Type": "application/json",
  },
});

// Request interceptor to add auth token
const addAuthInterceptor = (instance) => {
  instance.interceptors.request.use(
    (config) => {
      const token = localStorage.getItem("authToken");
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    },
    (error) => Promise.reject(error)
  );
};

// Response interceptor for error handling
const addResponseInterceptor = (instance) => {
  instance.interceptors.response.use(
    (response) => response,
    (error) => {
      if (error.response?.status === 401) {
        localStorage.removeItem("authToken");
        localStorage.removeItem("user");
        window.location.href = "/login";
      }
      return Promise.reject(error);
    }
  );
};

// Add interceptors to both instances
addAuthInterceptor(api);
addAuthInterceptor(userApi);
addResponseInterceptor(api);
addResponseInterceptor(userApi);

export { api, userApi };
export default api;
