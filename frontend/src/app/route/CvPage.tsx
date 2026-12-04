import type { Component } from "solid-js";
import { useParams } from "@solidjs/router";

import { documentSheet } from "@/app/route/cv-page.css";

/** Dokument CV: z tej trasy Playwright drukuje PDF po znaczniku `data-cv-ready`. */
export const CvPage: Component = () => {
  const params = useParams<{ applicationId: string }>();

  return (
    <article class={documentSheet} data-cv-ready>
      <p>Dokument CV dla aplikacji {params.applicationId}.</p>
      <p>Kompozycja pojawi się w etapie scalania z danymi osobowymi.</p>
    </article>
  );
};
