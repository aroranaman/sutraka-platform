import { userApi } from "./api.js";

export const authService = {
  // Register new user
  async register(userData) {
    try {
      const response = await userApi.post("/auth/register", userData);
      if (response.data.success && response.data.data.token) {
        localStorage.setItem("authToken", response.data.data.token);
        localStorage.setItem("user", JSON.stringify(response.data.data.user));
      }
      return response.data;
    } catch (error) {
      throw error.response?.data || { message: "Registration failed" };
    }
  },

  // Login user
  async login(credentials) {
    try {
      const response = await userApi.post("/auth/login", credentials);
      if (response.data.success && response.data.data.token) {
        localStorage.setItem("authToken", response.data.data.token);
        localStorage.setItem("user", JSON.stringify(response.data.data.user));
      }
      return response.data;
    } catch (error) {
      throw error.response?.data || { message: "Login failed" };
    }
  },

  // Logout user
  logout() {
    localStorage.removeItem("authToken");
    localStorage.removeItem("user");
    window.location.href = "/login";
  },

  // Get current user from localStorage
  getCurrentUser() {
    try {
      const user = localStorage.getItem("user");
      return user ? JSON.parse(user) : null;
    } catch {
      return null;
    }
  },

  // Check if user is authenticated
  isAuthenticated() {
    return !!localStorage.getItem("authToken");
  },

  // Get user token
  getToken() {
    return localStorage.getItem("authToken");
  },

  // Get user profile from API
  async getProfile() {
    try {
      const response = await userApi.get("/profile");
      return response.data;
    } catch (error) {
      throw error.response?.data || { message: "Failed to fetch profile" };
    }
  },

  // Get user stats
  async getStats() {
    try {
      const response = await userApi.get("/stats");
      return response.data;
    } catch (error) {
      throw error.response?.data || { message: "Failed to fetch stats" };
    }
  },
};
