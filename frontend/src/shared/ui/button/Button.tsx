import type { JSX } from "solid-js";
import { splitProps } from "solid-js";

import { button } from "./button.css";

type ButtonProps = JSX.ButtonHTMLAttributes<HTMLButtonElement> & {
  intent?: "primary" | "secondary" | "danger";
  size?: "sm" | "md";
};

export function Button(props: ButtonProps): JSX.Element {
  const [local, rest] = splitProps(props, ["intent", "size", "class"]);

  return (
    <button
      type="button"
      class={`${button({ intent: local.intent, size: local.size })} ${local.class ?? ""}`}
      {...rest}
    />
  );
}
