import type { JSX } from "solid-js";
import { A } from "@solidjs/router";
import { For, Show, createResource, createSignal } from "solid-js";

import { loadApplicationList, loadApplicationPdf, loadCvToken } from "@/domain/application/api/application.api";
import type { ApplicationEntry } from "@/domain/application/model/application";
import { cell, headCell, loadRecentTable } from "@/domain/application/ui/list.css";
import { heading, note } from "@/app/shell.css";
import { Button } from "@/shared/ui/button/Button";
import { Card } from "@/shared/ui/card/Card";

export function ApplicationListPage(): JSX.Element {
  const [listResult] = createResource(loadApplicationList);
  const [tokenResult] = createResource(loadCvToken);
  const [problemText, setProblemText] = createSignal("");
  const [pendingIdList, setPendingIdList] = createSignal<string[]>([]);

  const entryList = () => {
    const result = listResult();
    return result?.ok === true ? result.data.application_list : [];
  };
  const token = () => {
    const result = tokenResult();
    return result?.ok === true ? result.data.token : "";
  };
  const isPending = (applicationId: string) => pendingIdList().includes(applicationId);

  const downloadPdf = async (entry: ApplicationEntry) => {
    setProblemText("");
    setPendingIdList([...pendingIdList(), entry.application_id]);
    const result = await loadApplicationPdf(entry.application_id);
    setPendingIdList(pendingIdList().filter((pendingId) => pendingId !== entry.application_id));

    if (!result.ok) {
      setProblemText(`${result.problem.detail} ${result.problem.errors}`.trim());
      return;
    }

    const pdfUrl = URL.createObjectURL(result.data);
    const anchor = document.createElement("a");
    anchor.href = pdfUrl;
    anchor.download = `${entry.company_name}-${entry.saved_at.slice(0, 10)}.pdf`;
    anchor.click();
    URL.revokeObjectURL(pdfUrl);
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
              <th class={headCell}>PDF</th>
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
                  <td class={cell}>
                    <Button
                      intent="secondary"
                      size="sm"
                      onClick={() => downloadPdf(entry)}
                      disabled={isPending(entry.application_id)}
                    >
                      {isPending(entry.application_id) ? "Generuję…" : "Pobierz PDF"}
                    </Button>
                  </td>
                </tr>
              )}
            </For>
          </tbody>
        </table>
      </Show>

      <Show when={problemText()}>
        <p class={note}>{problemText()}</p>
      </Show>
    </Card>
  );
}
