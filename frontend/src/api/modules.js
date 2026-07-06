import http from "./http";

export const api = {
  login: (payload) => http.post("/auth/login", payload),
  me: () => http.get("/auth/me"),
  menus: () => http.get("/auth/menus"),
  get: (url, params = {}) => http.get(url, { params }),
  post: (url, payload = {}) => http.post(url, payload),
  put: (url, payload = {}) => http.put(url, payload),
  delete: (url) => http.delete(url),
  upload: (url, formData) =>
    http.post(url, formData, {
      headers: { "Content-Type": "multipart/form-data" }
    }),
  downloadUrl: (path) => `${import.meta.env.VITE_API_BASE_URL || "/api/v1"}${path}`
};

