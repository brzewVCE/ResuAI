import type { Component, JSX } from "solid-js";
import { Show, createResource } from "solid-js";
import { useParams } from "@solidjs/router";

import type { Composition } from "@/domain/application/model/composition";
import { CvDocument } from "@/domain/application/ui/CvDocument";
import type { ProblemState } from "@/shared/error/problem";
import { fetchJson } from "@/shared/api/client";
import { status } from "@/domain/application/ui/cv.css";

type CvResult = { composition: Composition | null; problem: ProblemState | null };

const loadComposition = (applicationId: string): Promise<CvResult> =>
  fetchJson<Composition>(`/api/cv/${applicationId}${window.location.search}`).then((result) =>
    result.ok ? { composition: result.data, problem: null } : { composition: null, problem: result.problem },
  );

/** Trasa podglądu: ten sam dokument, z którego Playwright drukuje PDF. */
export const CvPage: Component = () => {
  const params = useParams<{ applicationId: string }>();
  const [composition] = createResource(() => params.applicationId, loadComposition);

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
      {(loaded): JSX.Element => <CvDocument composition={loaded()} />}
    </Show>
  );
};
