import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
export const API = `${BACKEND_URL}/api`;

export const api = axios.create({
  baseURL: API,
  timeout: 60000,
});

export async function fetchOptions() {
  const { data } = await api.get("/options");
  return data;
}

export async function generatePattern(payload) {
  const { data } = await api.post("/generate", payload);
  return data;
}

export async function fetchHistory(limit = 30) {
  const { data } = await api.get(`/history?limit=${limit}`);
  return data;
}

export async function fetchPattern(id) {
  const { data } = await api.get(`/history/${id}`);
  return data;
}

export async function deletePattern(id) {
  const { data } = await api.delete(`/history/${id}`);
  return data;
}

export async function remixLayer(id, layer) {
  const { data } = await api.post(`/remix/${id}`, { layer });
  return data;
}

export function midiDownloadUrl(id) {
  return `${API}/midi/${id}`;
}

export function midiZipDownloadUrl(id) {
  return `${API}/midi-zip/${id}`;
}
