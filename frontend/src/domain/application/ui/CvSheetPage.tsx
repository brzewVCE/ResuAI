import type { Component, JSX } from "solid-js";
import { Show, createResource, createSignal } from "solid-js";
import { A } from "@solidjs/router";

import type { ApiResult } from "@/shared/api/client";
import { loadRequestPreviewToken } from "@/shared/api/preview-token";
import type { CompositionBody } from "@/domain/application/model/composition";
import { CvDocument } from "@/domain/application/ui/CvDocument";
import type { ProblemState } from "@/shared/error/problem";
import { printActionBar, status } from "@/domain/application/ui/cv.css";
import { Button } from "@/shared/ui/button/Button";

export type CvResult = { composition: CompositionBody | null; problem: ProblemState | null };

type CvSheetPageProps = {
  compositionKey: string;
  loadComposition: () => Promise<CvResult>;
  loadPdf: () => Promise<ApiResult<Blob>>;
  pdfFileName: string;
  backHref: string;
  backLabel: string;
  noteText?: string;
};

/** Powłoka dokumentu CV: pasek akcji, komunikat błędu i ten sam dokument, z którego powstaje PDF. */
export const CvSheetPage: Component<CvSheetPageProps> = (props) => {
  const [composition] = createResource(() => props.compositionKey, props.loadComposition);
  const [photoToken] = createResource(loadRequestPreviewToken);
  const [pdfProblem, setPdfProblem] = createSignal("");
  const [isRendering, setIsRendering] = createSignal(false);

  /** Zdjęcie leży za tą samą granicą co CV, więc idzie przez token podglądu. */
  const photoUrl = (composition: CompositionBody): string => {
    const token = photoToken();
    if (!composition.profile_picture_path || !token) {
      return "";
    }
    return `/api/photo?t=${encodeURIComponent(token)}`;
  };

  const downloadPdf = async () => {
    setPdfProblem("");
    setIsRendering(true);
    const result = await props.loadPdf();
    setIsRendering(false);

    if (!result.ok) {
      setPdfProblem(`${result.problem.detail} ${result.problem.errors}`.trim());
      return;
    }

    const pdfUrl = URL.createObjectURL(result.data);
    const anchor = document.createElement("a");
    anchor.href = pdfUrl;
    anchor.download = props.pdfFileName;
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
            <A href={props.backHref}>{props.backLabel}</A>
            <Button intent="secondary" size="sm" onClick={downloadPdf} disabled={isRendering()}>
              {isRendering() ? "Generuję…" : "Pobierz PDF"}
            </Button>
            <Show when={props.noteText}>{(note) => <span>{note()}</span>}</Show>
            <Show when={pdfProblem()}>
              <span>{pdfProblem()}</span>
            </Show>
          </div>
          <CvDocument composition={loaded()} photoUrl={photoUrl(loaded())} />
        </>
      )}
    </Show>
  );
};
