import type { JSX } from "solid-js";

import { heading, note } from "@/app/shell.css";
import { Card } from "@/shared/ui/card/Card";

export function ProfilePage(): JSX.Element {
  return (
    <Card>
      <h1 class={heading}>Profil osobowy</h1>
      <p class={note}>Formularze profilu i kwalifikacji pojawią się w kolejnym etapie.</p>
    </Card>
  );
}
