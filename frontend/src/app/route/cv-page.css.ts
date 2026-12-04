import { style } from "@vanilla-extract/css";

import { vars } from "@/styles/theme/contract.css";

/** Dokument CV. Docelowo tokeny przeniesione z `static/style/document.css`. */
export const documentSheet = style({
  maxWidth: "48rem",
  margin: "0 auto",
  padding: "2.5rem",
  background: vars.color.bg.surface,
  color: vars.color.text.primary,
  fontFamily: vars.font.family.body,
  lineHeight: vars.font.lineHeight.relaxed,
});
