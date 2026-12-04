import type { JSX } from "solid-js";
import { Show, createResource, createSignal } from "solid-js";
import { createStore, unwrap } from "solid-js/store";

import { loadQualificationNote, saveQualificationNote } from "@/domain/qualification/api/note.api";
import type { QualificationNote } from "@/domain/qualification/model/note";
import { actionRow, fieldLabel, form, group, problemBox, textArea } from "@/domain/qualification/ui/qualification.css";
import { heading, note } from "@/app/shell.css";
import { Button } from "@/shared/ui/button/Button";
import { Card } from "@/shared/ui/card/Card";

const EMPTY_NOTE: QualificationNote = {
  text: "",
  updated_at: null,
};

export function QualificationPage(): JSX.Element {
  const [loaded] = createResource(loadQualificationNote);
  const [note_text, setNote] = createStore<QualificationNote>(EMPTY_NOTE);
  const [problemText, setProblemText] = createSignal("");
  const [savedText, setSavedText] = createSignal("");
  let hydrated = false;

  const currentNote = () => {
    const result = loaded();
    if (!hydrated && result?.ok === true) {
      hydrated = true;
      setNote(result.data);
    }
    return note_text;
  };

  const save = async () => {
    setProblemText("");
    setSavedText("");
    const result = await saveQualificationNote(unwrap(currentNote()));
    if (!result.ok) {
      setProblemText(`${result.problem.detail} ${result.problem.errors}`.trim());
      return;
    }
    setNote(result.data);
    setSavedText("Zapisane. Agent czyta tę notatkę przy następnym CV.");
  };

  return (
    <Card>
      <h1 class={heading}>Kwalifikacje</h1>
      <p class={note}>
        Jedno pole, pisane własnymi słowami: co robiłeś, gdzie, kiedy i z jakim efektem. Agent buduje z tego
        całe CV; imię, kontakt, edukację i certyfikaty dokłada z profilu obok.
      </p>

      <Show when={!loaded.loading} fallback={<p class={note}>Wczytywanie…</p>}>
        <div class={form}>
          <section class={group}>
            <label class={fieldLabel}>
              Wklej tu swoje informacje o doświadczeniu, projektach i umiejętnościach
              <textarea
                class={textArea}
                value={currentNote().text}
                onInput={(event) => setNote("text", event.currentTarget.value)}
              />
            </label>
            <p class={note}>Ostatnia zmiana: {currentNote().updated_at ?? "brak"}</p>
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
