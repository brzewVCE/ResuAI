import type { JSX } from "solid-js";
import { For, Show, createResource, createSignal } from "solid-js";
import { createStore, produce } from "solid-js/store";

import {
  loadPersonalProfile,
  savePersonalProfile,
  uploadPhoto,
} from "@/domain/personal/api/personal.api";
import type { PersonalProfile } from "@/domain/personal/model/profile";
import { actionRow, form, group, label, problemBox, row } from "@/domain/personal/ui/profile.css";
import { heading, note } from "@/app/shell.css";
import { Button } from "@/shared/ui/button/Button";
import { Card } from "@/shared/ui/card/Card";
import { Input } from "@/shared/ui/input/Input";

const EMPTY_PROFILE: PersonalProfile = {
  full_name: "",
  profile_picture_path: null,
  contact_item_list: [],
  education_list: [],
  certification_list: [],
  role_private_list: [],
};

const pairedTextProblem = (
  rowName: string,
  fieldName: string,
  valuePl: string | null,
  valueEn: string | null,
  isRequired: boolean,
): string => {
  const pl = (valuePl ?? "").trim();
  const en = (valueEn ?? "").trim();
  if (isRequired || pl !== "" || en !== "") {
    if (pl === "") return `${rowName}: uzupełnij ${fieldName} po polsku.`;
    if (en === "") return `${rowName}: uzupełnij ${fieldName} po angielsku.`;
  }
  return "";
};

const languagePairProblem = (profile: PersonalProfile): string => {
  for (const [index, education] of profile.education_list.entries()) {
    const rowName = `Edukacja ${index + 1}`;
    const problem =
      pairedTextProblem(rowName, "tytuł", education.degree_pl, education.degree_en, true) ||
      pairedTextProblem(rowName, "opis", education.description_pl, education.description_en, false);
    if (problem !== "") {
      return problem;
    }
  }
  for (const [index, certification] of profile.certification_list.entries()) {
    const problem = pairedTextProblem(
      `Certyfikat ${index + 1}`,
      "nazwę",
      certification.name_pl,
      certification.name_en,
      true,
    );
    if (problem !== "") {
      return problem;
    }
  }
  return "";
};

export function ProfilePage(): JSX.Element {
  const [loaded] = createResource(loadPersonalProfile);
  const [profile, setProfile] = createStore<PersonalProfile>(EMPTY_PROFILE);
  const [problemText, setProblemText] = createSignal("");
  const [savedText, setSavedText] = createSignal("");
  let hydrated = false;

  const currentProfile = () => {
    const result = loaded();
    if (!hydrated && result?.ok === true) {
      hydrated = true;
      setProfile(result.data);
    }
    return profile;
  };

  const save = async () => {
    setProblemText("");
    setSavedText("");
    const problem = languagePairProblem(currentProfile());
    if (problem !== "") {
      setProblemText(`${problem} Wpis musi istnieć w obu językach.`);
      return;
    }
    const result = await savePersonalProfile(currentProfile());
    if (result.ok) {
      setSavedText("Zapisane.");
      return;
    }
    setProblemText(`${result.problem.detail} ${result.problem.errors}`.trim());
  };

  const addContact = () =>
    setProfile(
      produce((draft) => {
        draft.contact_item_list.push({
          contact_item_id: `c_${Date.now()}`,
          type: "email",
          label: "E-mail",
          value: "",
          link: null,
        });
      }),
    );

  const addEducation = () =>
    setProfile(
      produce((draft) => {
        draft.education_list.push({
          education_id: `e_${Date.now()}`,
          university: "",
          degree_pl: "",
          degree_en: "",
          location: null,
          date: "",
          description_pl: "",
          description_en: "",
        });
      }),
    );

  const addCertification = () =>
    setProfile(
      produce((draft) => {
        draft.certification_list.push({
          certification_id: `cert_${Date.now()}`,
          name_pl: "",
          name_en: "",
          issuer: null,
          cert_id: null,
          date: null,
        });
      }),
    );

  return (
    <Card>
      <h1 class={heading}>Profil osobowy</h1>
      <p class={note}>Te dane nie opuszczają wolumenu profilu. Agent ich nie widzi.</p>

      <Show when={!loaded.loading} fallback={<p class={note}>Wczytywanie…</p>}>
        <div class={form}>
          <label class={label}>
            Imię i nazwisko
            <Input
              value={currentProfile().full_name}
              onInput={(event) => setProfile("full_name", event.currentTarget.value)}
            />
          </label>

          <section class={group}>
            <strong>Kontakt</strong>
            <For each={profile.contact_item_list}>
              {(contact, index) => (
                <div class={row}>
                  <Input
                    value={contact.label}
                    onInput={(event) => setProfile("contact_item_list", index(), "label", event.currentTarget.value)}
                  />
                  <Input
                    value={contact.value}
                    onInput={(event) => setProfile("contact_item_list", index(), "value", event.currentTarget.value)}
                  />
                  <Button
                    intent="secondary"
                    size="sm"
                    onClick={() =>
                      setProfile(
                        produce((draft) => {
                          draft.contact_item_list.splice(index(), 1);
                        }),
                      )
                    }
                  >
                    Usuń
                  </Button>
                </div>
              )}
            </For>
            <Button intent="secondary" size="sm" onClick={addContact}>
              Dodaj kontakt
            </Button>
          </section>

          <section class={group}>
            <strong>Edukacja</strong>
            <For each={profile.education_list}>
              {(education, index) => (
                <div class={row}>
                  <Input
                    value={education.university}
                    placeholder="uczelnia"
                    onInput={(event) => setProfile("education_list", index(), "university", event.currentTarget.value)}
                  />
                  <Input
                    value={education.degree_pl}
                    placeholder="tytuł PL (wymagane)"
                    onInput={(event) => setProfile("education_list", index(), "degree_pl", event.currentTarget.value)}
                  />
                  <Input
                    value={education.degree_en ?? ""}
                    placeholder="tytuł EN (wymagane)"
                    onInput={(event) => setProfile("education_list", index(), "degree_en", event.currentTarget.value)}
                  />
                  <Input
                    value={education.date}
                    onInput={(event) => setProfile("education_list", index(), "date", event.currentTarget.value)}
                  />
                </div>
              )}
            </For>
            <Button intent="secondary" size="sm" onClick={addEducation}>
              Dodaj edukację
            </Button>
          </section>

          <section class={group}>
            <strong>Certyfikaty</strong>
            <For each={profile.certification_list}>
              {(certification, index) => (
                <div class={row}>
                  <Input
                    value={certification.name_pl}
                    placeholder="nazwa PL (wymagane)"
                    onInput={(event) =>
                      setProfile("certification_list", index(), "name_pl", event.currentTarget.value)
                    }
                  />
                  <Input
                    value={certification.name_en ?? ""}
                    placeholder="nazwa EN (wymagane)"
                    onInput={(event) =>
                      setProfile("certification_list", index(), "name_en", event.currentTarget.value)
                    }
                  />
                  <Input
                    value={certification.issuer ?? ""}
                    placeholder="wystawca"
                    onInput={(event) => setProfile("certification_list", index(), "issuer", event.currentTarget.value)}
                  />
                </div>
              )}
            </For>
            <Button intent="secondary" size="sm" onClick={addCertification}>
              Dodaj certyfikat
            </Button>
          </section>

          <section class={group}>
            <strong>Firmy i okresy</strong>
            <p class={note}>role_id łączy te dane z faktami agenta. Kolejność w CV wynika z dat.</p>
            <For each={profile.role_private_list}>
              {(role, index) => (
                <div class={row}>
                  <Input value={role.role_id} readOnly />
                  <Input
                    value={role.company_name}
                    onInput={(event) => setProfile("role_private_list", index(), "company_name", event.currentTarget.value)}
                  />
                  <Input
                    value={role.period_start}
                    onInput={(event) => setProfile("role_private_list", index(), "period_start", event.currentTarget.value)}
                  />
                  <Input
                    value={role.period_end ?? ""}
                    placeholder="do (puste = obecnie)"
                    onInput={(event) => setProfile("role_private_list", index(), "period_end", event.currentTarget.value)}
                  />
                </div>
              )}
            </For>
          </section>

          <Show when={problemText()}>
            <p class={problemBox}>{problemText()}</p>
          </Show>
          <Show when={savedText()}>
            <p class={note}>{savedText()}</p>
          </Show>

          <div class={actionRow}>
            <Button onClick={save}>Zapisz profil</Button>
            <input
              type="file"
              accept="image/png,image/jpeg,image/webp"
              onChange={async (event) => {
                const file = event.currentTarget.files?.[0];
                if (file === undefined) {
                  return;
                }
                const result = await uploadPhoto(file);
                setSavedText(result.ok ? "Zdjęcie zapisane." : `${result.problem.detail} ${result.problem.errors}`);
              }}
            />
          </div>
        </div>
      </Show>
    </Card>
  );
}
