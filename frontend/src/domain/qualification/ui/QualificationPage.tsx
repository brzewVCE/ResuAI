import type { JSX } from "solid-js";
import { For, Show, createResource, createSignal } from "solid-js";
import { createStore, produce, unwrap } from "solid-js/store";

import { loadQualificationCatalog, saveQualificationCatalog } from "@/domain/qualification/api/qualification.api";
import {
  emptyQualification,
  emptyRole,
  editorProblemText,
  levelFromInput,
  tagListFromInput,
} from "@/domain/qualification/model/editor";
import type { QualificationCatalog } from "@/domain/qualification/model/qualification";
import { actionRow, entry, factRow, form, group, problemBox, row } from "@/domain/qualification/ui/qualification.css";
import { heading, note } from "@/app/shell.css";
import { Button } from "@/shared/ui/button/Button";
import { Card } from "@/shared/ui/card/Card";
import { Input } from "@/shared/ui/input/Input";

const EMPTY_CATALOG: QualificationCatalog = {
  role_list: [],
  skill_list: [],
  project_list: [],
};

export function QualificationPage(): JSX.Element {
  const [loaded] = createResource(loadQualificationCatalog);
  const [catalog, setCatalog] = createStore<QualificationCatalog>(EMPTY_CATALOG);
  const [problemText, setProblemText] = createSignal("");
  const [savedText, setSavedText] = createSignal("");
  let hydrated = false;

  const currentCatalog = () => {
    const result = loaded();
    if (!hydrated && result?.ok === true) {
      hydrated = true;
      setCatalog(result.data);
    }
    return catalog;
  };

  const save = async () => {
    setProblemText("");
    setSavedText("");
    const result = await saveQualificationCatalog(unwrap(currentCatalog()));
    if (!result.ok) {
      setProblemText(editorProblemText(result));
      return;
    }
    setCatalog(result.data);
    setSavedText("Kwalifikacje zapisane. Agent czyta je bez restartu.");
  };

  const addRole = () => setCatalog(produce((draft) => void draft.role_list.push(emptyRole())));

  const removeRole = (roleIndex: number) =>
    setCatalog(
      produce((draft) => {
        draft.role_list.splice(roleIndex, 1);
      }),
    );

  const addQualification = (roleIndex: number) =>
    setCatalog(
      produce((draft) => {
        draft.role_list[roleIndex]?.qualification_list.push(emptyQualification());
      }),
    );

  const removeQualification = (roleIndex: number, factIndex: number) =>
    setCatalog(
      produce((draft) => {
        draft.role_list[roleIndex]?.qualification_list.splice(factIndex, 1);
      }),
    );

  return (
    <Card>
      <h1 class={heading}>Kwalifikacje</h1>
      <p class={note}>
        To jedyne dane, które widzi agent: role, fakty, umiejętności i projekty. Bez firm, dat i kontaktu.
        Identyfikatory nadaje serwer — nie wpisujesz ich nigdzie.
      </p>

      <Show when={!loaded.loading} fallback={<p class={note}>Wczytywanie…</p>}>
        <div class={form}>
          <section class={group}>
            <strong>Role i fakty</strong>
            <For each={catalog.role_list}>
              {(role, roleIndex) => (
                <div class={entry}>
                  <div class={row}>
                    <Input
                      value={role.title_official}
                      placeholder="tytuł oficjalny"
                      onInput={(event) =>
                        setCatalog("role_list", roleIndex(), "title_official", event.currentTarget.value)
                      }
                    />
                    <Input
                      type="number"
                      min="1"
                      max="5"
                      value={role.seniority_level}
                      placeholder="szczebel 1-5"
                      onInput={(event) =>
                        setCatalog(
                          "role_list",
                          roleIndex(),
                          "seniority_level",
                          levelFromInput(event.currentTarget.value, role.seniority_level),
                        )
                      }
                    />
                    <Button intent="secondary" size="sm" onClick={() => removeRole(roleIndex())}>
                      Usuń rolę
                    </Button>
                  </div>

                  <For each={role.qualification_list}>
                    {(fact, factIndex) => (
                      <div class={factRow}>
                        <Input
                          value={fact.text}
                          placeholder="fakt PL: co zrobiłeś i jaki dało efekt"
                          onInput={(event) =>
                            setCatalog(
                              "role_list",
                              roleIndex(),
                              "qualification_list",
                              factIndex(),
                              "text",
                              event.currentTarget.value,
                            )
                          }
                        />
                        <Input
                          value={fact.text_en ?? ""}
                          placeholder="fakt EN (wymagany dla CV EN)"
                          onInput={(event) =>
                            setCatalog(
                              "role_list",
                              roleIndex(),
                              "qualification_list",
                              factIndex(),
                              "text_en",
                              event.currentTarget.value,
                            )
                          }
                        />
                        <Input
                          value={fact.tag_list.join(", ")}
                          placeholder="tagi po przecinku"
                          onInput={(event) =>
                            setCatalog(
                              "role_list",
                              roleIndex(),
                              "qualification_list",
                              factIndex(),
                              "tag_list",
                              tagListFromInput(event.currentTarget.value),
                            )
                          }
                        />
                        <Input
                          type="number"
                          min="1"
                          max="5"
                          value={fact.level}
                          onInput={(event) =>
                            setCatalog(
                              "role_list",
                              roleIndex(),
                              "qualification_list",
                              factIndex(),
                              "level",
                              levelFromInput(event.currentTarget.value, fact.level),
                            )
                          }
                        />
                        <Button
                          intent="secondary"
                          size="sm"
                          onClick={() => removeQualification(roleIndex(), factIndex())}
                        >
                          Usuń
                        </Button>
                      </div>
                    )}
                  </For>

                  <Button intent="secondary" size="sm" onClick={() => addQualification(roleIndex())}>
                    Dodaj fakt
                  </Button>
                </div>
              )}
            </For>
            <Button intent="secondary" size="sm" onClick={addRole}>
              Dodaj rolę
            </Button>
          </section>

          <section class={group}>
            <strong>Umiejętności</strong>
            <For each={catalog.skill_list}>
              {(skill, skillIndex) => (
                <div class={factRow}>
                  <Input
                    value={skill.name}
                    placeholder="nazwa umiejętności"
                    onInput={(event) => setCatalog("skill_list", skillIndex(), "name", event.currentTarget.value)}
                  />
                  <Input
                    value={skill.tag_list.join(", ")}
                    placeholder="tagi po przecinku"
                    onInput={(event) =>
                      setCatalog("skill_list", skillIndex(), "tag_list", tagListFromInput(event.currentTarget.value))
                    }
                  />
                  <span />
                  <Button
                    intent="secondary"
                    size="sm"
                    onClick={() =>
                      setCatalog(
                        produce((draft) => {
                          draft.skill_list.splice(skillIndex(), 1);
                        }),
                      )
                    }
                  >
                    Usuń
                  </Button>
                </div>
              )}
            </For>
            <Button
              intent="secondary"
              size="sm"
              onClick={() =>
                setCatalog(
                  produce((draft) => {
                    draft.skill_list.push({ skill_id: "", name: "", tag_list: [] });
                  }),
                )
              }
            >
              Dodaj umiejętność
            </Button>
          </section>

          <section class={group}>
            <strong>Projekty</strong>
            <For each={catalog.project_list}>
              {(project, projectIndex) => (
                <div class={entry}>
                  <div class={row}>
                    <Input
                      value={project.title}
                      placeholder="nazwa projektu"
                      onInput={(event) =>
                        setCatalog("project_list", projectIndex(), "title", event.currentTarget.value)
                      }
                    />
                    <Input
                      value={project.technologies.join(", ")}
                      placeholder="technologie po przecinku"
                      onInput={(event) =>
                        setCatalog(
                          "project_list",
                          projectIndex(),
                          "technologies",
                          tagListFromInput(event.currentTarget.value),
                        )
                      }
                    />
                  </div>
                  <div class={row}>
                    <Input
                      value={project.title_en ?? ""}
                      placeholder="nazwa EN (wymagana dla CV EN)"
                      onInput={(event) =>
                        setCatalog("project_list", projectIndex(), "title_en", event.currentTarget.value)
                      }
                    />
                  </div>
                  <div class={factRow}>
                    <Input
                      value={project.text}
                      placeholder="projekt PL: czym jest i jaki ma efekt"
                      onInput={(event) =>
                        setCatalog("project_list", projectIndex(), "text", event.currentTarget.value)
                      }
                    />
                    <Input
                      value={project.text_en ?? ""}
                      placeholder="projekt EN (wymagany dla CV EN)"
                      onInput={(event) =>
                        setCatalog("project_list", projectIndex(), "text_en", event.currentTarget.value)
                      }
                    />
                  </div>
                  <div class={factRow}>
                    <Input
                      value={project.tag_list.join(", ")}
                      placeholder="tagi po przecinku"
                      onInput={(event) =>
                        setCatalog(
                          "project_list",
                          projectIndex(),
                          "tag_list",
                          tagListFromInput(event.currentTarget.value),
                        )
                      }
                    />
                    <span />
                    <Button
                      intent="secondary"
                      size="sm"
                      onClick={() =>
                        setCatalog(
                          produce((draft) => {
                            draft.project_list.splice(projectIndex(), 1);
                          }),
                        )
                      }
                    >
                      Usuń
                    </Button>
                  </div>
                </div>
              )}
            </For>
            <Button
              intent="secondary"
              size="sm"
              onClick={() =>
                setCatalog(
                  produce((draft) => {
                    draft.project_list.push({
                      project_id: "",
                      title: "",
                      text: "",
                      title_en: "",
                      text_en: "",
                      technologies: [],
                      tag_list: [],
                    });
                  }),
                )
              }
            >
              Dodaj projekt
            </Button>
          </section>

          <Show when={problemText()}>
            <p class={problemBox}>{problemText()}</p>
          </Show>
          <Show when={savedText()}>
            <p class={note}>{savedText()}</p>
          </Show>

          <div class={actionRow}>
            <Button onClick={save}>Zapisz kwalifikacje</Button>
          </div>
        </div>
      </Show>
    </Card>
  );
}
