import { readProblem, type ProblemState } from "@/shared/error/problem";

export type ApiResult<T> = { ok: true; data: T } | { ok: false; problem: ProblemState };

/** Jedno miejsce, w którym SPA rozmawia z backendem. */
export async function fetchJson<T>(path: string, init?: RequestInit): Promise<ApiResult<T>> {
  const response = await fetch(path, {
    headers: { Accept: "application/json", ...(init?.headers ?? {}) },
    ...init,
  });

  if (!response.ok) {
    return { ok: false, problem: await readProblem(response) };
  }

  return { ok: true, data: (await response.json()) as T };
}

export async function postJson<T>(path: string, body: unknown): Promise<ApiResult<T>> {
  return fetchJson<T>(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}
