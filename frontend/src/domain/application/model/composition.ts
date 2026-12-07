/** Kompozycja z backendu: draft agenta scalony z profilem osobowym. */

export type ContactItem = {
  contact_item_id: string;
  type: string;
  label: string;
  value: string;
  link: string | null;
};

export type Education = {
  education_id: string;
  university_pl: string;
  university_en: string | null;
  degree_pl: string;
  degree_en: string | null;
  location: string | null;
  date: string;
  description_pl: string | null;
  description_en: string | null;
};

export type Certification = {
  certification_id: string;
  name_pl: string;
  name_en: string | null;
  issuer: string | null;
  cert_id: string | null;
  date: string | null;
};

export type Experience = {
  title_presented: string;
  company_name: string;
  period_start: string;
  period_end: string | null;
  bullet_list: string[];
};

export type SkillCategory = {
  category_name: string;
  skill_list: string[];
};

export type Project = {
  title: string;
  text: string;
  technologies: string[];
};

export type Composition = {
  application_id: string;
  revision: number;
  language_code: string;
  full_name: string;
  profile_picture_path: string | null;
  contact_item_list: ContactItem[];
  education_list: Education[];
  certification_list: Certification[];
  experience_list: Experience[];
  skill_category_list: SkillCategory[];
  project_list: Project[];
};

/** To, co rysuje dokument: bez metadanych aplikacji, bo podgląd nie ma zapisu w bazie. */
export type CompositionBody = Omit<Composition, "application_id" | "revision">;
