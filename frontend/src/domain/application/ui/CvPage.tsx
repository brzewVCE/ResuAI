import type { Component } from "solid-js";
import { useParams } from "@solidjs/router";

import { loadApplicationPdf, loadComposition } from "@/domain/application/api/application.api";
import { CvSheetPage, type CvResult } from "@/domain/application/ui/CvSheetPage";

const loadResult = async (applicationId: string): Promise<CvResult> => {
  const result = await loadComposition(applicationId);
  return result.ok
    ? { composition: result.data, problem: null }
    : { composition: null, problem: result.problem };
};

/** Trasa podglądu zapisanej aplikacji. Ten sam dokument drukuje Playwright do PDF-a. */
export const CvPage: Component = () => {
  const params = useParams<{ applicationId: string }>();

  return (
    <CvSheetPage
      compositionKey={params.applicationId}
      loadComposition={() => loadResult(params.applicationId)}
      loadPdf={() => loadApplicationPdf(params.applicationId)}
      pdfFileName={`cv-${params.applicationId}.pdf`}
      backHref="/applications"
      backLabel="Wróć do listy"
    />
  );
};
