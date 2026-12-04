/* @refresh reload */
import { render } from "solid-js/web";

import { App } from "@/app/App";
import { baseThemeClass } from "@/styles/theme/base-theme.css";
import "@/styles/global.css";

const root = document.getElementById("root");
if (root === null) {
  throw new Error("Brak elementu #root");
}

render(() => (
  <div class={baseThemeClass}>
    <App />
  </div>
), root);
