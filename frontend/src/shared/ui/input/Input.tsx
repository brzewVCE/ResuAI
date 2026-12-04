import type { JSX } from "solid-js";
import { splitProps } from "solid-js";

import { input, inputInvalid } from "./input.css";

type InputProps = JSX.InputHTMLAttributes<HTMLInputElement> & {
  isInvalid?: boolean;
};

export function Input(props: InputProps): JSX.Element {
  const [local, rest] = splitProps(props, ["isInvalid", "class"]);

  return (
    <input
      class={`${input} ${local.isInvalid === true ? inputInvalid : ""} ${local.class ?? ""}`}
      aria-invalid={local.isInvalid === true ? "true" : undefined}
      {...rest}
    />
  );
}
