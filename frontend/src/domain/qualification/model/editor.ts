import type { ApiResult } from "@/shared/api/client";
import type { QualificationCatalog, Role } from "@/domain/qualification/model/qualification";

export function emptyRole(): Role {
  return {
    role_id: "",
    title_official: "",
    seniority_level: 2,
    qualification_list: [],
  };
}

export function emptyQualification() {
  return {
    qualification_id: "",
    text: "",
    text_en: "",
    tag_list: [],
    level: 2,
  };
}

/** Wartość pola liczy się jako liczba z zakresu 1..5, inaczej zostaje poprzednia. */
export function levelFromInput(inputValue: string, currentLevel: number): number {
  const parsed = Number.parseInt(inputValue, 10);
  if (Number.isNaN(parsed) || parsed < 1 || parsed > 5) {
    return currentLevel;
  }
  return parsed;
}

export function tagListFromInput(inputValue: string): string[] {
  return inputValue
    .split(",")
    .map((tag) => tag.trim())
    .filter((tag) => tag !== "");
}

export function editorProblemText(result: ApiResult<QualificationCatalog>): string {
  return result.ok ? "" : `${result.problem.detail} ${result.problem.errors}`.trim();
}
