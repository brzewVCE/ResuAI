import { style } from "@vanilla-extract/css";

import { vars } from "@/styles/theme/contract.css";
import { controlHeight, space } from "@/styles/tokens/spacing";

export const input = style({
  height: controlHeight.md,
  width: "100%",
  paddingInline: space.sm,
  fontFamily: vars.font.family.body,
  fontSize: vars.font.size.md,
  color: vars.color.text.primary,
  background: vars.color.bg.surface,
  border: `1px solid ${vars.color.border.default}`,
  borderRadius: vars.radius.sm,
  outline: "none",
  selectors: {
    "&:focus-visible": {
      borderColor: vars.color.border.focus,
      boxShadow: vars.shadow.focus,
    },
    "&:disabled": {
      background: vars.color.bg.subtle,
      color: vars.color.text.secondary,
    },
  },
});

export const inputInvalid = style({
  borderColor: vars.color.action.danger,
  background: vars.color.semantic.danger.bg,
});
