import type { JSX } from "solid-js";
import { For, Show } from "solid-js";

import type { CompositionBody } from "@/domain/application/model/composition";
import {
  bulletList,
  contactLine,
  headerRow,
  headerText,
  name,
  photo,
  roleHeader,
  roleMeta,
  roleTitle,
  sectionTitle,
  sheet,
} from "@/domain/application/ui/cv.css";

type CvDocumentProps = {
  composition: CompositionBody;
  photoUrl: string;
};

function periodLabel(periodStart: string, periodEnd: string | null): string {
  return `${periodStart} – ${periodEnd ?? "obecnie"}`;
}

/** Wersja językowa pola. Brak tłumaczenia to błąd w backendzie (ticket 08), nie fallback. */
function pickLanguage(polishText: string, englishText: string | null, languageCode: string): string {
  if (languageCode === "en") {
    return englishText ?? "";
  }
  return polishText;
}

/** Dokument CV. Znacznik `data-cv-ready` pojawia się dopiero z danymi — czeka na niego PDF. */
export function CvDocument(props: CvDocumentProps): JSX.Element {
  return (
    <article class={sheet} data-cv-ready>
      <header class={headerRow}>
        <div class={headerText}>
          <h1 class={name}>{props.composition.full_name}</h1>
          <p class={contactLine}>
            {props.composition.contact_item_list
              .map((item) => `${item.label}: ${item.value}`)
              .join(" · ")}
          </p>
        </div>
        <Show when={props.photoUrl}>
          {(photoUrl) => (
            <img class={photo} src={photoUrl()} alt={props.composition.full_name} />
          )}
        </Show>
      </header>

      <Show when={props.composition.experience_list.length > 0}>
        <h2 class={sectionTitle}>Doświadczenie</h2>
        <For each={props.composition.experience_list}>
          {(role) => (
            <section>
              <div class={roleHeader}>
                <h3 class={roleTitle}>{role.title_presented}</h3>
                <span class={roleMeta}>{periodLabel(role.period_start, role.period_end)}</span>
              </div>
              <p class={roleMeta}>{role.company_name}</p>
              <ul class={bulletList}>
                <For each={role.bullet_list}>{(bullet) => <li>{bullet}</li>}</For>
              </ul>
            </section>
          )}
        </For>
      </Show>

      <Show when={props.composition.education_list.length > 0}>
        <h2 class={sectionTitle}>Wykształcenie</h2>
        <For each={props.composition.education_list}>
          {(education) => (
            <p class={roleMeta}>
              {pickLanguage(education.degree_pl, education.degree_en, props.composition.language_code)},{" "}
              {pickLanguage(education.university_pl, education.university_en, props.composition.language_code)} (
              {education.date})
            </p>
          )}
        </For>
      </Show>

      <Show when={props.composition.skill_category_list.length > 0}>
        <h2 class={sectionTitle}>Umiejętności</h2>
        <For each={props.composition.skill_category_list}>
          {(category) => (
            <p class={roleMeta}>
              {category.category_name}: {category.skill_list.join(", ")}
            </p>
          )}
        </For>
      </Show>

      <Show when={props.composition.project_list.length > 0}>
        <h2 class={sectionTitle}>Projekty</h2>
        <For each={props.composition.project_list}>
          {(project) => (
            <section>
              <h3 class={roleTitle}>{project.title}</h3>
              <p class={roleMeta}>{project.technologies.join(", ")}</p>
              <p>{project.text}</p>
            </section>
          )}
        </For>
      </Show>

      <Show when={props.composition.certification_list.length > 0}>
        <h2 class={sectionTitle}>Certyfikaty</h2>
        <For each={props.composition.certification_list}>
          {(certification) => (
            <p class={roleMeta}>
              {pickLanguage(certification.name_pl, certification.name_en, props.composition.language_code)}
              {certification.issuer === null ? "" : ` — ${certification.issuer}`}
            </p>
          )}
        </For>
      </Show>
    </article>
  );
}
