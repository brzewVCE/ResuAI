/** Wpis listy aplikacji w konsoli: z nazwą firmy, której agent nie widzi. */
export type ApplicationEntry = {
  application_id: string;
  company_name: string;
  title_presented: string;
  saved_at: string;
  language_code: string;
  revision: number;
  pdf_path: string | null;
  posting_url: string;
};
