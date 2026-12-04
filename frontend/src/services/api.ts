import type { AskResponse } from "../types/api";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000/api";

export async function askRecon(question: string): Promise<AskResponse> {
  const response = await fetch(`${API_BASE}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_question: question }),
  });
  if (!response.ok) {
    const body = await response.json();
    throw new Error(body?.detail ?? `Recon request failed (${response.status})`);
  }
  return response.json() as Promise<AskResponse>;
}
