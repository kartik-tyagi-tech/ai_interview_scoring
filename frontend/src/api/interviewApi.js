import axios from "axios";

const API = axios.create({
  baseURL: "http://127.0.0.1:8000/api",
});

export const startInterview = (domain = "dsa") => API.get(`/interview/start?domain=${domain}`);
export const submitAnswer = (formData) =>
  API.post("/interview/answer", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });