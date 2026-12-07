import type { Component, JSX } from "solid-js";
import { Show, createResource, createSignal } from "solid-js";
import { A, useParams } from "@solidjs/router";

import { loadApplicationPdf } from "@/domain/application/api/application.api";
import type { Composition } from "@/domain/application/model/composition";
import { CvDocument } from "@/domain/application/ui/CvDocument";
import type { ProblemState } from "@/shared/error/problem";
import { fetchJson } from "@/shared/api/client";
import { loadPreviewToken } from "@/shared/api/preview-token";
import { printActionBar, status } from "@/domain/application/ui/cv.css";
import { Button } from "@/shared/ui/button/Button";

type CvResult = { composition: Composition | null; problem: ProblemState | null };

/** Token z linku agenta, a gdy adres go nie ma — z sesji konsoli. Bez tokenu API odpowiada 404. */
const previewToken = async (): Promise<string> => {
  const tokenFromUrl = new URLSearchParams(window.location.search).get("t") ?? "";
  if (tokenFromUrl !== "") {
    return tokenFromUrl;
  }

  const result = await loadPreviewToken();
  return result.ok ? result.data.token : "";
};

const loadComposition = async (applicationId: string): Promise<CvResult> => {
  const token = await previewToken();
  const result = await fetchJson<Composition>(`/api/cv/${applicationId}?t=${encodeURIComponent(token)}`);
  return result.ok ? { composition: result.data, problem: null } : { composition: null, problem: result.problem };
};

/** Trasa podglądu: ten sam dokument, z którego Playwright drukuje PDF. */
export const CvPage: Component = () => {
  const params = useParams<{ applicationId: string }>();
  const [composition] = createResource(() => params.applicationId, loadComposition);
  const [pdfProblem, setPdfProblem] = createSignal("");
  const [isRendering, setIsRendering] = createSignal(false);

  const downloadPdf = async () => {
    setPdfProblem("");
    setIsRendering(true);
    const result = await loadApplicationPdf(params.applicationId);
    setIsRendering(false);

    if (!result.ok) {
      setPdfProblem(`${result.problem.detail} ${result.problem.errors}`.trim());
      return;
    }

    const pdfUrl = URL.createObjectURL(result.data);
    const anchor = document.createElement("a");
    anchor.href = pdfUrl;
    anchor.download = `cv-${params.applicationId}.pdf`;
    anchor.click();
    URL.revokeObjectURL(pdfUrl);
  };

  return (
    <Show
      when={composition()?.composition ?? null}
      fallback={
        <div class={status}>
          <p>Nie udało się wczytać kompozycji.</p>
          <Show when={composition()?.problem}>
            {(problem): JSX.Element => (
              <p>
                HTTP {problem().status} · {problem().title} · {problem().detail}
                {problem().errors === "" ? "" : ` · ${problem().errors}`}
              </p>
            )}
          </Show>
        </div>
      }
    >
      {(loaded): JSX.Element => (
        <>
          <div class={printActionBar}>
            <A href="/applications">Wróć do listy</A>
            <Button intent="secondary" size="sm" onClick={downloadPdf} disabled={isRendering()}>
              {isRendering() ? "Generuję…" : "Pobierz PDF"}
            </Button>
            <Show when={pdfProblem()}>
              <span>{pdfProblem()}</span>
            </Show>
          </div>
          <CvDocument composition={loaded()} />
        </>
      )}
    </Show>
  );
};
