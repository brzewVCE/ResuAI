/** Kształt błędu HTTP z backendu: RFC 7807, `application/problem+json`. */
export type Problem = {
  type: string;
  title: string;
  status: number;
  detail: string;
  errors?: string;
};

export type ProblemState = {
  status: number;
  title: string;
  detail: string;
  errors: string;
};

const FALLBACK_DETAIL = "An unexpected server error has occurred";

/** Jedyne miejsce, w którym `problem+json` staje się stanem do pokazania. */
export function toProblemState(status: number, body: unknown): ProblemState {
  if (isProblem(body)) {
    return {
      status,
      title: body.title,
      detail: body.detail || FALLBACK_DETAIL,
      errors: body.errors ?? "",
    };
  }

  return {
    status,
    title: status >= 500 ? "Server error" : "Request failed",
    detail: status >= 500 ? FALLBACK_DETAIL : `HTTP ${status}`,
    errors: "",
  };
}

function isProblem(value: unknown): value is Problem {
  if (typeof value !== "object" || value === null) {
    return false;
  }
  const candidate = value as Record<string, unknown>;
  return typeof candidate["title"] === "string" && typeof candidate["status"] === "number";
}

/** Odpowiedź 5xx nigdy nie pokazuje treści wyjątku, tylko stałe zdanie. */
export async function readProblem(response: Response): Promise<ProblemState> {
  const body: unknown = await response.json().catch(() => null);
  return toProblemState(response.status, body);
}
