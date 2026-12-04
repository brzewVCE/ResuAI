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
  style_text: "",
  context_text: "",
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
    setSavedText("Wytyczne zapisane. Agent czyta je przy następnym CV.");
  };

  return (
    <Card>
      <h1 class={heading}>Wytyczne stylu</h1>
      <p class={note}>
        Tekst czytany przez agenta przed układaniem CV. Jeden dla obu języków — język wynika z draftu.
        Styl jest wymagany; notatki są opcjonalnym kontekstem, z którego agent nie może czerpać treści.
      </p>

      <Show when={!loaded.loading} fallback={<p class={note}>Wczytywanie…</p>}>
        <div class={form}>
          <section class={group}>
            <label class={fieldLabel}>
              Reguły stylu (wymagane)
              <textarea
                class={textArea}
                value={currentGuidelines().style_text}
                onInput={(event) => setGuidelines("style_text", event.currentTarget.value)}
              />
            </label>
            <label class={fieldLabel}>
              Notatki i kontekst (opcjonalne)
              <textarea
                class={textArea}
                value={currentGuidelines().context_text}
                onInput={(event) => setGuidelines("context_text", event.currentTarget.value)}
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
