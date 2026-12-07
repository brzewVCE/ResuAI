import type { Component } from "solid-js";

import { loadPreviewComposition, loadPreviewPdf } from "@/domain/application/api/application.api";
import { CvSheetPage, type CvResult } from "@/domain/application/ui/CvSheetPage";

const loadResult = async (): Promise<CvResult> => {
  const result = await loadPreviewComposition();
  return result.ok
    ? { composition: result.data, problem: null }
    : { composition: null, problem: result.problem };
};

/** Podgląd bez aplikacji: dane osobowe z profilu, lorem ipsum w miejscach treści agenta. */
export const CvPreviewPage: Component = () => (
  <CvSheetPage
    compositionKey="preview"
    loadComposition={loadResult}
    loadPdf={loadPreviewPdf}
    pdfFileName="cv-preview.pdf"
    backHref="/"
    backLabel="Wróć do profilu"
    noteText="Dane osobowe są prawdziwe. Miejsca, które pisze agent, to lorem ipsum."
  />
);
