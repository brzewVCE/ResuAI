import type { Component, JSX } from "solid-js";
import { Show, createResource } from "solid-js";
import { useParams } from "@solidjs/router";

import type { Composition } from "@/domain/application/model/composition";
import { CvDocument } from "@/domain/application/ui/CvDocument";
import { fetchJson } from "@/shared/api/client";
import { status } from "@/domain/application/ui/cv.css";

const loadComposition = (applicationId: string): Promise<Composition | null> =>
  fetchJson<Composition>(`/api/cv/${applicationId}${window.location.search}`).then((result) =>
    result.ok ? result.data : null,
  );

/** Trasa podglądu: ten sam dokument, z którego Playwright drukuje PDF. */
export const CvPage: Component = () => {
  const params = useParams<{ applicationId: string }>();
  const [composition] = createResource(() => params.applicationId, loadComposition);

  return (
    <Show when={composition()} fallback={<p class={status}>Nie znaleziono kompozycji.</p>}>
      {(loaded): JSX.Element => <CvDocument composition={loaded()} />}
    </Show>
  );
};
