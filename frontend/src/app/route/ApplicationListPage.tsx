import type { JSX } from "solid-js";

import { heading, note } from "@/app/shell.css";
import { Card } from "@/shared/ui/card/Card";

export function ApplicationListPage(): JSX.Element {
  return (
    <Card>
      <h1 class={heading}>Aplikacje</h1>
      <p class={note}>Lista aplikacji z linkami do PDF pojawi się w kolejnym etapie.</p>
    </Card>
  );
}
