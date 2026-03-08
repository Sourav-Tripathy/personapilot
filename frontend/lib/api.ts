import type { EventItem, Report, SimulationDetail, SimulationListItem, TranscriptTurn } from "./types";

const baseUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function http<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${baseUrl}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
  });
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`${res.status} ${res.statusText} ${text}`);
  }
  return (await res.json()) as T;
}

export const api = {
  listSimulations: (limit = 50) => http<SimulationListItem[]>(`/api/v1/simulations?limit=${limit}`),
  createSimulation: (body: any) =>
    http<{ simulation_id: string }>(`/api/v1/simulations`, { method: "POST", body: JSON.stringify(body) }),
  getSimulation: (id: string) => http<SimulationDetail>(`/api/v1/simulations/${id}`),
  getEvents: (id: string) => http<EventItem[]>(`/api/v1/simulations/${id}/events`),
  getTranscript: (id: string) => http<TranscriptTurn[]>(`/api/v1/simulations/${id}/transcript`),
  getReport: (id: string) => http<Report>(`/api/v1/simulations/${id}/report`),
};
