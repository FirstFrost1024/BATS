import axios from "axios";
import { ElMessage } from "element-plus";

const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "/api/v1",
  timeout: 10000
});

http.interceptors.request.use((config) => {
  const token = localStorage.getItem("bats_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

http.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const message = error.response?.data?.message || error.message || "请求失败";
    if (error.response?.status === 401) {
      localStorage.removeItem("bats_token");
    }
    ElMessage.error(message);
    return Promise.reject(error);
  }
);

export default http;

