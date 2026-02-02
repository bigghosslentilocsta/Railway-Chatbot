import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",
});

export const syncNow = async (sourceUrl) => {
  const res = await api.post("/api/sync", { source_url: sourceUrl });
  return res.data;
};

export const sendChat = async (question) => {
  const res = await api.post("/api/chat", { question });
  return res.data;
};
