import { recipe } from "@vanilla-extract/recipes";

import { vars } from "@/styles/theme/contract.css";
import { controlHeight, space } from "@/styles/tokens/spacing";

export const button = recipe({
  base: {
    display: "inline-flex",
    alignItems: "center",
    justifyContent: "center",
    borderRadius: vars.radius.md,
    fontFamily: vars.font.family.body,
    fontWeight: vars.font.weight.medium,
    border: "1px solid transparent",
    cursor: "pointer",
    outline: "none",
    selectors: {
      "&:focus-visible": {
        boxShadow: vars.shadow.focus,
      },
      "&:disabled": {
        cursor: "not-allowed",
        background: vars.color.action.disabled,
        color: vars.color.text.secondary,
      },
    },
  },
  variants: {
    intent: {
      primary: {
        color: vars.color.text.inverse,
        background: vars.color.action.primary,
        selectors: {
          "&:hover:not(:disabled)": {
            background: vars.color.action.primaryHover,
          },
        },
      },
      secondary: {
        color: vars.color.text.primary,
        background: vars.color.bg.surface,
        borderColor: vars.color.border.default,
      },
      danger: {
        color: vars.color.text.inverse,
        background: vars.color.action.danger,
      },
    },
    size: {
      sm: { height: controlHeight.sm, paddingInline: space.sm, fontSize: vars.font.size.sm },
      md: { height: controlHeight.md, paddingInline: space.md, fontSize: vars.font.size.md },
    },
  },
  defaultVariants: {
    intent: "primary",
    size: "md",
  },
});
