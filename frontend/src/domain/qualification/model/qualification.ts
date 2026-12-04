/** Katalog kwalifikacji: dokładnie to, co czyta agent, w kształcie edytowalnym. */

export type Qualification = {
  qualification_id: string;
  text: string;
  text_en: string | null;
  tag_list: string[];
  level: number;
};

export type Role = {
  role_id: string;
  title_official: string;
  seniority_level: number;
  qualification_list: Qualification[];
};

export type Skill = {
  skill_id: string;
  name: string;
  tag_list: string[];
};

export type Project = {
  project_id: string;
  title: string;
  text: string;
  title_en: string | null;
  text_en: string | null;
  technologies: string[];
  tag_list: string[];
};

export type QualificationCatalog = {
  role_list: Role[];
  skill_list: Skill[];
  project_list: Project[];
};
