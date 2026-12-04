import { style } from "@vanilla-extract/css";

import { vars } from "@/styles/theme/contract.css";
import { space } from "@/styles/tokens/spacing";

export const loadRecentTable = style({
  width: "100%",
  marginTop: space.md,
  borderCollapse: "collapse",
  fontSize: vars.font.size.sm,
});

export const headCell = style({
  textAlign: "left",
  padding: space.sm,
  borderBottom: `1px solid ${vars.color.border.default}`,
  color: vars.color.text.secondary,
  fontWeight: vars.font.weight.medium,
});

export const cell = style({
  textAlign: "left",
  padding: space.sm,
  borderBottom: `1px solid ${vars.color.border.default}`,
  color: vars.color.text.primary,
});
