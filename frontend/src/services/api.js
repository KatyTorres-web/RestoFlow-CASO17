import axios from "axios";

const API_URL = import.meta.env.VITE_API_URL || "/api/";

export const api = axios.create({
  baseURL: API_URL,
  timeout: 90000,
});

api.interceptors.request.use((config) => {
  const token = sessionStorage.getItem("access");

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

const authApi = axios.create({
  baseURL: API_URL,
  timeout: 90000,
});

let refreshing;

api.interceptors.response.use(
  (response) => response,

  async (error) => {
    const config = error.config;

    if (
      error.response?.status === 401 &&
      config &&
      !config._retry &&
      !config.url.startsWith("auth/") &&
      sessionStorage.getItem("refresh")
    ) {
      config._retry = true;

      try {
        refreshing ||= authApi
          .post("auth/refresh/", {
            refresh: sessionStorage.getItem("refresh"),
          })
          .finally(() => {
            refreshing = null;
          });

        const { data } = await refreshing;

        sessionStorage.setItem("access", data.access);

        return api(config);
      } catch {
        sessionStorage.removeItem("access");
        sessionStorage.removeItem("refresh");

        window.location.replace("/login");
      }
    }

    throw error;
  },
);

export const errorText = (error) => {
  const data = error.response?.data;

  return typeof data === "string"
    ? data
    : data?.detail ||
        (data ? JSON.stringify(data) : "No se pudo conectar con el servidor.");
};

export const money = (number) => `S/ ${Number(number || 0).toFixed(2)}`;
