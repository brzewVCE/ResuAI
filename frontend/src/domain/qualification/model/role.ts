/** Rola z katalogu: firma i okres są stałe, agent dopisuje do nich treść pod ofertę. */

export type RoleEntry = {
  role_id: string | null;
  company_name: string;
  period_start: string;
  period_end: string | null;
  description_text: string;
};
