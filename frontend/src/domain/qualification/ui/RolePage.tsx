import type { JSX } from "solid-js";
import { For, Show, createResource, createSignal } from "solid-js";
import { createStore, unwrap } from "solid-js/store";

import { loadRoleCatalog, saveRoleCatalog } from "@/domain/qualification/api/role.api";
import type { RoleEntry } from "@/domain/qualification/model/role";
import {
  actionRow,
  entry,
  fieldLabel,
  form,
  group,
  problemBox,
  roleRow,
  roleTextArea,
} from "@/domain/qualification/ui/qualification.css";
import { heading, note } from "@/app/shell.css";
import { Button } from "@/shared/ui/button/Button";
import { Card } from "@/shared/ui/card/Card";
import { Input } from "@/shared/ui/input/Input";

const EMPTY_ROLE: RoleEntry = {
  role_id: null,
  company_name: "",
  period_start: "",
  period_end: null,
  description_text: "",
};

/** Katalog ról: firmy i okresy użytkownika, do których agent dopisuje treść pod ofertę. */
export function RolePage(): JSX.Element {
  const [loaded] = createResource(loadRoleCatalog);
  const [roleList, setRoleList] = createStore<RoleEntry[]>([]);
  const [problemText, setProblemText] = createSignal("");
  const [savedText, setSavedText] = createSignal("");
  let hydrated = false;

  const currentRoleList = () => {
    const result = loaded();
    if (!hydrated && result?.ok === true) {
      hydrated = true;
      setRoleList(result.data.role_list);
    }
    return roleList;
  };

  const save = async () => {
    setProblemText("");
    setSavedText("");
    const result = await saveRoleCatalog(unwrap(currentRoleList()));
    if (!result.ok) {
      setProblemText(`${result.problem.detail} ${result.problem.errors}`.trim());
      return;
    }
    setRoleList(result.data.role_list);
    setSavedText("Zapisane. Agent dostanie ten katalog przy następnym CV.");
  };

  return (
    <Card>
      <h1 class={heading}>Doświadczenie</h1>
      <p class={note}>
        Firmy i okresy są stałe. Agent dopisuje do każdej roli tytuł i punkty pod konkretną ofertę, więc
        doświadczenie nigdy nie wypada z CV — zmienia się tylko treść.
      </p>

      <Show when={!loaded.loading} fallback={<p class={note}>Wczytywanie…</p>}>
        <div class={form}>
          <section class={group}>
            <For each={currentRoleList()}>
              {(role, index) => (
                <div class={entry}>
                  <div class={roleRow}>
                    <label class={fieldLabel}>
                      Firma
                      <Input
                        value={role.company_name}
                        placeholder="Wayne Enterprises"
                        onInput={(event) =>
                          setRoleList(index(), "company_name", event.currentTarget.value)
                        }
                      />
                    </label>
                    <label class={fieldLabel}>
                      Okres od
                      <Input
                        value={role.period_start}
                        placeholder="2019-03"
                        onInput={(event) =>
                          setRoleList(index(), "period_start", event.currentTarget.value)
                        }
                      />
                    </label>
                    <label class={fieldLabel}>
                      Okres do
                      <Input
                        value={role.period_end ?? ""}
                        placeholder="puste = obecnie"
                        onInput={(event) => setRoleList(index(), "period_end", event.currentTarget.value)}
                      />
                    </label>
                  </div>
                  <label class={fieldLabel}>
                    Opis roli — z tego agent pisze punkty pod ofertę
                    <textarea
                      class={roleTextArea}
                      value={role.description_text}
                      onInput={(event) =>
                        setRoleList(index(), "description_text", event.currentTarget.value)
                      }
                    />
                  </label>
                  <div class={actionRow}>
                    <Button
                      intent="danger"
                      size="sm"
                      onClick={() => setRoleList(currentRoleList().filter((_, position) => position !== index()))}
                    >
                      Usuń rolę
                    </Button>
                  </div>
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
            <Button intent="secondary" onClick={() => setRoleList([...currentRoleList(), { ...EMPTY_ROLE }])}>
              Dodaj rolę
            </Button>
            <Button onClick={save}>Zapisz doświadczenie</Button>
          </div>
        </div>
      </Show>
    </Card>
  );
}
