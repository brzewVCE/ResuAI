import type { JSX } from "solid-js";
import { For, Show, createResource, createSignal } from "solid-js";
import { createStore, produce } from "solid-js/store";

import {
  createRole,
  deleteRole,
  loadPersonalProfile,
  savePersonalProfile,
  uploadPhoto,
} from "@/domain/personal/api/personal.api";
import type { PersonalProfile } from "@/domain/personal/model/profile";
import {
  actionRow,
  entry,
  form,
  group,
  label,
  langRow,
  langTag,
  photoBox,
  photoPreview,
  problemBox,
  row,
} from "@/domain/personal/ui/profile.css";
import { heading, note } from "@/app/shell.css";
import { loadPreviewToken } from "@/shared/api/preview-token";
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

type NewRole = {
  title_official: string;
  company_name: string;
  period_start: string;
  period_end: string;
  location: string;
};

const EMPTY_NEW_ROLE: NewRole = {
  title_official: "",
  company_name: "",
  period_start: "",
  period_end: "",
  location: "",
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
      pairedTextProblem(rowName, "uczelnię", education.university_pl, education.university_en, true) ||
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
  const [photoNonce, setPhotoNonce] = createSignal(0);
  const [previewToken] = createResource(loadPreviewToken);
  const [newRole, setNewRole] = createStore<NewRole>(EMPTY_NEW_ROLE);
  let hydrated = false;

  const photoSrc = () => {
    const token = previewToken();
    const picturePath = profile.profile_picture_path;
    if (token?.ok !== true || !picturePath) {
      return "";
    }
    return `/api/photo?t=${token.data.token}&n=${photoNonce()}`;
  };

  const uploadProfilePhoto = async (file: File) => {
    setProblemText("");
    setSavedText("");
    const result = await uploadPhoto(file);
    if (!result.ok) {
      setProblemText(`${result.problem.detail} ${result.problem.errors}`.trim());
      return;
    }
    setProfile("profile_picture_path", result.data.profile_picture_path);
    setPhotoNonce(photoNonce() + 1);
    setSavedText("Zdjęcie zapisane.");
  };

  const submitNewRole = async () => {
    setProblemText("");
    setSavedText("");
    const result = await createRole({
      title_official: newRole.title_official,
      company_name: newRole.company_name,
      period_start: newRole.period_start,
      period_end: newRole.period_end.trim() === "" ? null : newRole.period_end,
      location: newRole.location.trim() === "" ? null : newRole.location,
    });
    if (!result.ok) {
      setProblemText(`${result.problem.detail} ${result.problem.errors}`.trim());
      return;
    }
    const knownIdSet = new Set(profile.role_private_list.map((role) => role.role_id));
    const addedList = result.data.role_private_list.filter((role) => !knownIdSet.has(role.role_id));
    setProfile(
      produce((draft) => {
        draft.role_private_list.push(...addedList);
      }),
    );
    setNewRole(EMPTY_NEW_ROLE);
    setSavedText("Firma dodana. Fakty dla tej roli dopisz w edytorze kwalifikacji.");
  };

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
          university_pl: "",
          university_en: "",
          degree_pl: "",
          degree_en: "",
          location: null,
          date: "",
          description_pl: "",
          description_en: "",
        });
      }),
    );

  const removeEducation = (index: number) =>
    setProfile(
      produce((draft) => {
        draft.education_list.splice(index, 1);
      }),
    );

  const removeRolePrivate = async (index: number) => {
    setProblemText("");
    setSavedText("");
    const roleId = profile.role_private_list[index]?.role_id;
    if (roleId === undefined) {
      return;
    }
    const result = await deleteRole(roleId);
    if (!result.ok) {
      setProblemText(`${result.problem.detail} ${result.problem.errors}`.trim());
      return;
    }
    setProfile(
      produce((draft) => {
        draft.role_private_list.splice(index, 1);
      }),
    );
    setSavedText("Rola usunięta razem z firmą i faktami.");
  };

  const removeCertification = (index: number) =>
    setProfile(
      produce((draft) => {
        draft.certification_list.splice(index, 1);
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
          <div class={photoBox}>
            <Show when={photoSrc()} fallback={<p class={note}>Brak zdjęcia.</p>}>
              <img class={photoPreview} src={photoSrc()} alt="Zdjęcie profilowe" />
            </Show>
            <label class={label}>
              Zdjęcie do CV (png, jpg, webp)
              <input
                type="file"
                accept="image/png,image/jpeg,image/webp"
                onChange={async (event) => {
                  const file = event.currentTarget.files?.[0];
                  if (file !== undefined) {
                    await uploadProfilePhoto(file);
                  }
                }}
              />
            </label>
          </div>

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
                <div class={entry}>
                  <div class={langRow}>
                    <span class={langTag}>PL</span>
                    <Input
                      value={education.university_pl}
                      placeholder="uczelnia (wymagane)"
                      onInput={(event) =>
                        setProfile("education_list", index(), "university_pl", event.currentTarget.value)
                      }
                    />
                    <Input
                      value={education.degree_pl}
                      placeholder="tytuł (wymagane)"
                      onInput={(event) => setProfile("education_list", index(), "degree_pl", event.currentTarget.value)}
                    />
                    <Input
                      value={education.description_pl ?? ""}
                      placeholder="opis (opcjonalny)"
                      onInput={(event) =>
                        setProfile("education_list", index(), "description_pl", event.currentTarget.value)
                      }
                    />
                  </div>
                  <div class={langRow}>
                    <span class={langTag}>EN</span>
                    <Input
                      value={education.university_en ?? ""}
                      placeholder="university (wymagane)"
                      onInput={(event) =>
                        setProfile("education_list", index(), "university_en", event.currentTarget.value)
                      }
                    />
                    <Input
                      value={education.degree_en ?? ""}
                      placeholder="degree (wymagane)"
                      onInput={(event) => setProfile("education_list", index(), "degree_en", event.currentTarget.value)}
                    />
                    <Input
                      value={education.description_en ?? ""}
                      placeholder="description (opcjonalny)"
                      onInput={(event) =>
                        setProfile("education_list", index(), "description_en", event.currentTarget.value)
                      }
                    />
                  </div>
                  <div class={row}>
                    <Input
                      value={education.location ?? ""}
                      placeholder="miasto"
                      onInput={(event) => setProfile("education_list", index(), "location", event.currentTarget.value)}
                    />
                    <Input
                      value={education.date}
                      placeholder="data (np. 2014-06)"
                      onInput={(event) => setProfile("education_list", index(), "date", event.currentTarget.value)}
                    />
                    <Button intent="secondary" size="sm" onClick={() => removeEducation(index())}>
                      Usuń
                    </Button>
                  </div>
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
                <div class={entry}>
                  <div class={langRow}>
                    <span class={langTag}>PL</span>
                    <Input
                      value={certification.name_pl}
                      placeholder="nazwa (wymagane)"
                      onInput={(event) =>
                        setProfile("certification_list", index(), "name_pl", event.currentTarget.value)
                      }
                    />
                  </div>
                  <div class={langRow}>
                    <span class={langTag}>EN</span>
                    <Input
                      value={certification.name_en ?? ""}
                      placeholder="name (wymagane)"
                      onInput={(event) =>
                        setProfile("certification_list", index(), "name_en", event.currentTarget.value)
                      }
                    />
                  </div>
                  <div class={row}>
                    <Input
                      value={certification.issuer ?? ""}
                      placeholder="wystawca"
                      onInput={(event) => setProfile("certification_list", index(), "issuer", event.currentTarget.value)}
                    />
                    <Input
                      value={certification.cert_id ?? ""}
                      placeholder="numer"
                      onInput={(event) => setProfile("certification_list", index(), "cert_id", event.currentTarget.value)}
                    />
                    <Input
                      value={certification.date ?? ""}
                      placeholder="data (np. 2022-05)"
                      onInput={(event) => setProfile("certification_list", index(), "date", event.currentTarget.value)}
                    />
                    <Button intent="secondary" size="sm" onClick={() => removeCertification(index())}>
                      Usuń
                    </Button>
                  </div>
                </div>
              )}
            </For>
            <Button intent="secondary" size="sm" onClick={addCertification}>
              Dodaj certyfikat
            </Button>
          </section>

          <section class={group}>
            <strong>Firmy i okresy</strong>
            <p class={note}>
              Firma i okres to prywatna połowa roli. Usunięcie kasuje też rolę i jej fakty po stronie agenta —
              nie da się tego cofnąć, a rola użyta w zapisanej aplikacji zostanie odrzucona.
            </p>
            <For each={profile.role_private_list}>
              {(role, index) => (
                <div class={entry}>
                  <div class={row}>
                    <Input
                      value={role.company_name}
                      placeholder="firma"
                      onInput={(event) =>
                        setProfile("role_private_list", index(), "company_name", event.currentTarget.value)
                      }
                    />
                    <Input
                      value={role.period_start}
                      placeholder="od (np. 2019-03)"
                      onInput={(event) =>
                        setProfile("role_private_list", index(), "period_start", event.currentTarget.value)
                      }
                    />
                    <Input
                      value={role.period_end ?? ""}
                      placeholder="do (puste = obecnie)"
                      onInput={(event) =>
                        setProfile("role_private_list", index(), "period_end", event.currentTarget.value)
                      }
                    />
                    <Input
                      value={role.location ?? ""}
                      placeholder="miasto"
                      onInput={(event) => setProfile("role_private_list", index(), "location", event.currentTarget.value)}
                    />
                    <Button intent="secondary" size="sm" onClick={() => removeRolePrivate(index())}>
                      Usuń
                    </Button>
                  </div>
                </div>
              )}
            </For>

            <div class={entry}>
              <strong>Dodaj firmę</strong>
              <div class={row}>
                <Input
                  value={newRole.title_official}
                  placeholder="tytuł oficjalny (wymagane)"
                  onInput={(event) => setNewRole("title_official", event.currentTarget.value)}
                />
                <Input
                  value={newRole.company_name}
                  placeholder="firma (wymagane)"
                  onInput={(event) => setNewRole("company_name", event.currentTarget.value)}
                />
                <Input
                  value={newRole.period_start}
                  placeholder="od (wymagane)"
                  onInput={(event) => setNewRole("period_start", event.currentTarget.value)}
                />
              </div>
              <div class={row}>
                <Input
                  value={newRole.period_end}
                  placeholder="do (puste = obecnie)"
                  onInput={(event) => setNewRole("period_end", event.currentTarget.value)}
                />
                <Input
                  value={newRole.location}
                  placeholder="miasto"
                  onInput={(event) => setNewRole("location", event.currentTarget.value)}
                />
                <Button intent="secondary" size="sm" onClick={submitNewRole}>
                  Dodaj firmę
                </Button>
              </div>
            </div>
          </section>

          <Show when={problemText()}>
            <p class={problemBox}>{problemText()}</p>
          </Show>
          <Show when={savedText()}>
            <p class={note}>{savedText()}</p>
          </Show>

          <div class={actionRow}>
            <Button onClick={save}>Zapisz profil</Button>
          </div>
        </div>
      </Show>
    </Card>
  );
}
