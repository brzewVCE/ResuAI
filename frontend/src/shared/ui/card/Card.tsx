import type { JSX } from "solid-js";

import { card } from "./card.css";

type CardProps = JSX.HTMLAttributes<HTMLElement>;

export function Card(props: CardProps): JSX.Element {
  return <section class={card} {...props} />;
}
