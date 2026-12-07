import type { JSX } from "solid-js";
import { Show, createResource, createSignal } from "solid-js";
import { createStore, unwrap } from "solid-js/store";

import { loadGuidelines, saveGuidelines } from "@/domain/qualification/api/guideline.api";
import type { Guidelines } from "@/domain/qualification/model/guideline";
import { actionRow, fieldLabel, form, group, problemBox, textArea } from "@/domain/qualification/ui/qualification.css";
import { heading, note } from "@/app/shell.css";
import { Button } from "@/shared/ui/button/Button";
import { Card } from "@/shared/ui/card/Card";

const EMPTY_GUIDELINES: Guidelines = {
  text: "",
  updated_at: null,
};

export function GuidelinesCard(): JSX.Element {
  const [loaded] = createResource(loadGuidelines);
  const [guidelines, setGuidelines] = createStore<Guidelines>(EMPTY_GUIDELINES);
  const [problemText, setProblemText] = createSignal("");
  const [savedText, setSavedText] = createSignal("");
  let hydrated = false;

  const currentGuidelines = () => {
    const result = loaded();
    if (!hydrated && result?.ok === true) {
      hydrated = true;
      setGuidelines(result.data);
    }
    return guidelines;
  };

  const save = async () => {
    setProblemText("");
    setSavedText("");
    const result = await saveGuidelines(unwrap(currentGuidelines()));
    if (!result.ok) {
      setProblemText(`${result.problem.detail} ${result.problem.errors}`.trim());
      return;
    }
    setGuidelines(result.data);
    setSavedText("Zapisane. Agent czyta ten tekst przy następnym CV.");
  };

  return (
    <Card>
      <h1 class={heading}>Wytyczne stylu</h1>
      <p class={note}>
        Jeden tekst dla obu języków — język CV wynika z draftu. Agent czyta to przed układaniem CV;
        treść bierze z faktów, nie z tego pola.
      </p>

      <Show when={!loaded.loading} fallback={<p class={note}>Wczytywanie…</p>}>
        <div class={form}>
          <section class={group}>
            <label class={fieldLabel}>
              Wklej tu swoje informacje: jak pisać CV, co podkreślać, czego unikać
              <textarea
                class={textArea}
                value={currentGuidelines().text}
                onInput={(event) => setGuidelines("text", event.currentTarget.value)}
              />
            </label>
            <p class={note}>Ostatnia zmiana: {currentGuidelines().updated_at ?? "brak"}</p>
          </section>

          <Show when={problemText()}>
            <p class={problemBox}>{problemText()}</p>
          </Show>
          <Show when={savedText()}>
            <p class={note}>{savedText()}</p>
          </Show>

          <div class={actionRow}>
            <Button onClick={save}>Zapisz wytyczne</Button>
          </div>
        </div>
      </Show>
    </Card>
  );
}
