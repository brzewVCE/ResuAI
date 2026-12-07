import { createThemeContract } from "@vanilla-extract/css";

export const vars = createThemeContract({
  color: {
    bg: {
      app: null,
      surface: null,
      subtle: null,
    },
    text: {
      primary: null,
      secondary: null,
      inverse: null,
      brand: null,
    },
    border: {
      default: null,
      focus: null,
    },
    action: {
      primary: null,
      primaryHover: null,
      danger: null,
      disabled: null,
    },
    semantic: {
      success: { bg: null, fg: null },
      danger: { bg: null, fg: null },
    },
  },
  font: {
    family: {
      body: null,
      document: null,
      mono: null,
    },
    size: {
      sm: null,
      md: null,
      lg: null,
      xl: null,
    },
    weight: {
      regular: null,
      medium: null,
      semibold: null,
    },
    lineHeight: {
      normal: null,
      relaxed: null,
    },
  },
  radius: {
    sm: null,
    md: null,
    lg: null,
  },
  shadow: {
    sm: null,
    md: null,
    focus: null,
  },
  zIndex: {
    overlay: null,
    modal: null,
  },
});
