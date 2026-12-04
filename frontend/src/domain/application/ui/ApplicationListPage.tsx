import type { JSX } from "solid-js";
import { A } from "@solidjs/router";
import { For, Show, createResource } from "solid-js";

import { loadApplicationList, loadCvToken } from "@/domain/application/api/application.api";
import { cell, headCell, loadRecentTable } from "@/domain/application/ui/list.css";
import { heading, note } from "@/app/shell.css";
import { Card } from "@/shared/ui/card/Card";

export function ApplicationListPage(): JSX.Element {
  const [listResult] = createResource(loadApplicationList);
  const [tokenResult] = createResource(loadCvToken);

  const entryList = () => {
    const result = listResult();
    return result?.ok === true ? result.data.application_list : [];
  };
  const token = () => {
    const result = tokenResult();
    return result?.ok === true ? result.data.token : "";
  };

  return (
    <Card>
      <h1 class={heading}>Aplikacje</h1>
      <p class={note}>Każdy wiersz to CV, które poszło do pracodawcy. Rekord jest niezmienny.</p>

      <Show when={entryList().length > 0} fallback={<p class={note}>Brak aplikacji. Pierwszą utworzy agent.</p>}>
        <table class={loadRecentTable}>
          <thead>
            <tr>
              <th class={headCell}>Firma</th>
              <th class={headCell}>Tytuł prezentowany</th>
              <th class={headCell}>Data</th>
              <th class={headCell}>Język</th>
              <th class={headCell}>Rewizja</th>
              <th class={headCell}>CV</th>
            </tr>
          </thead>
          <tbody>
            <For each={entryList()}>
              {(entry) => (
                <tr>
                  <td class={cell}>{entry.company_name}</td>
                  <td class={cell}>{entry.title_presented}</td>
                  <td class={cell}>{entry.saved_at.slice(0, 10)}</td>
                  <td class={cell}>{entry.language_code}</td>
                  <td class={cell}>{entry.revision}</td>
                  <td class={cell}>
                    <A href={`/cv/${entry.application_id}?t=${token()}`}>Podgląd</A>
                  </td>
                </tr>
              )}
            </For>
          </tbody>
        </table>
      </Show>
    </Card>
  );
}
