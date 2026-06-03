---
name: Celestial Precision
colors:
  surface: '#131313'
  surface-dim: '#131313'
  surface-bright: '#393939'
  surface-container-lowest: '#0e0e0e'
  surface-container-low: '#1b1b1b'
  surface-container: '#1f1f1f'
  surface-container-high: '#2a2a2a'
  surface-container-highest: '#353535'
  on-surface: '#e2e2e2'
  on-surface-variant: '#c4c6d3'
  inverse-surface: '#e2e2e2'
  inverse-on-surface: '#303030'
  outline: '#8e909d'
  outline-variant: '#434652'
  surface-tint: '#b1c5ff'
  primary: '#b1c5ff'
  on-primary: '#002c71'
  primary-container: '#0b3d91'
  on-primary-container: '#8dadff'
  inverse-primary: '#345baf'
  secondary: '#ffb4a6'
  on-secondary: '#660700'
  secondary-container: '#d21c01'
  on-secondary-container: '#ffe7e2'
  tertiary: '#ffb597'
  on-tertiary: '#591d00'
  tertiary-container: '#762900'
  on-tertiary-container: '#ff9162'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#dae2ff'
  primary-fixed-dim: '#b1c5ff'
  on-primary-fixed: '#001947'
  on-primary-fixed-variant: '#144296'
  secondary-fixed: '#ffdad4'
  secondary-fixed-dim: '#ffb4a6'
  on-secondary-fixed: '#3f0300'
  on-secondary-fixed-variant: '#900f00'
  tertiary-fixed: '#ffdbcd'
  tertiary-fixed-dim: '#ffb597'
  on-tertiary-fixed: '#360f00'
  on-tertiary-fixed-variant: '#7c2e04'
  background: '#131313'
  on-background: '#e2e2e2'
  surface-variant: '#353535'
  nasa-blue: '#0B3D91'
  nasa-red: '#FC3D21'
  deep-space: '#000000'
  surface-white: '#FFFFFF'
  action-blue: '#288BFF'
typography:
  display-lg:
    fontFamily: Public Sans
    fontSize: 48px
    fontWeight: '700'
    lineHeight: 56px
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: Public Sans
    fontSize: 32px
    fontWeight: '600'
    lineHeight: 40px
  headline-lg-mobile:
    fontFamily: Public Sans
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
  headline-md:
    fontFamily: Public Sans
    fontSize: 24px
    fontWeight: '500'
    lineHeight: 32px
  body-lg:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '400'
    lineHeight: 28px
  body-md:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  label-md:
    fontFamily: JetBrains Mono
    fontSize: 14px
    fontWeight: '500'
    lineHeight: 20px
    letterSpacing: 0.05em
  label-sm:
    fontFamily: JetBrains Mono
    fontSize: 12px
    fontWeight: '500'
    lineHeight: 16px
    letterSpacing: 0.05em
rounded:
  sm: 0.125rem
  DEFAULT: 0.25rem
  md: 0.375rem
  lg: 0.5rem
  xl: 0.75rem
  full: 9999px
spacing:
  base: 8px
  container-max: 1280px
  gutter: 24px
  margin-desktop: 64px
  margin-tablet: 32px
  margin-mobile: 16px
---

## Brand & Style

This design system embodies the spirit of cosmic exploration through a lens of technical rigor and institutional authority. It is designed for researchers, enthusiasts, and the general public, evoking a sense of wonder backed by scientific certainty.

The aesthetic follows a **Corporate / Modern** style with **Minimalist** influences. It prioritizes clarity and high-contrast layouts to handle complex data and high-resolution imagery. The interface feels "mission-critical"—functional, unobtrusive, and exceptionally organized. Visual depth is achieved through stark contrasts between deep space blacks and luminous white surfaces, ensuring that content remains the focal point.

## Colors

The palette is anchored by "NASA Blue," representing the vastness of the sky and sea, and "NASA Red," used sparingly for high-impact accents and emergency signifiers. 

The default mode is **dark**, utilizing a "Deep Space" black (#000000) for primary backgrounds to make imagery pop and reduce eye strain in technical environments. White is reserved for primary text and high-level surface containers. A lighter "Action Blue" is included for interactive states and links to ensure accessibility against dark backgrounds.

## Typography

Typography is clean, utilitarian, and highly legible. **Public Sans** provides a sturdy, institutional feel for headlines, conveying authority. **Inter** is used for body copy due to its exceptional readability on digital screens, particularly for data-dense passages. 

For technical data, telemetry, and metadata, **JetBrains Mono** (or similar monospaced font) is utilized to evoke the feeling of code and scientific instruments. All labels should be uppercase with slightly increased letter spacing to enhance their "instrumental" aesthetic.

## Layout & Spacing

The system uses a **Fixed Grid** for desktop views to maintain a controlled, editorial feel, transitioning to a fluid layout for smaller devices. A strict 8px spacing scale governs all padding and margins.

- **Desktop (1280px+):** 12-column grid with 24px gutters and 64px side margins.
- **Tablet (768px - 1279px):** 8-column grid with 24px gutters and 32px side margins.
- **Mobile (Up to 767px):** 4-column grid with 16px gutters and 16px side margins.

Content should feel structured and intentional. Large sections of "whitespace" should be treated as "dark space," providing breathing room between high-density data modules.

## Elevation & Depth

In this dark-mode-first system, elevation is conveyed through **Tonal Layers** rather than heavy shadows. 

1. **Level 0 (Base):** Deep Space (#000000).
2. **Level 1 (Cards/Surfaces):** A dark navy or charcoal (#111111) to subtly distinguish surfaces.
3. **Level 2 (Modals/Overlays):** Slightly lighter grey or high-contrast white with 0.9 opacity.

**Low-contrast outlines** in subtle greys (1px solid #333333) are used to define boundaries on buttons and input fields, maintaining a flat, technical look. Thin "hairline" dividers are preferred over shadows to separate content blocks.

## Shapes

The shape language is primarily **Soft (0.25rem)**. This slight rounding provides a modern touch while maintaining the structural integrity and "engineered" feel of the interface. 

- **Interactive Elements:** Buttons and inputs use a 4px (0.25rem) radius.
- **Media Containers:** Images and video players use a 0px (Sharp) or 4px radius to feel like viewports or monitors.
- **Data Tags:** Small labels and chips can use a 2px radius to remain crisp at small sizes.

## Components

- **Buttons:** Primary buttons use a solid "NASA Blue" background with white text. Secondary buttons are outlined with "Action Blue." All buttons use uppercase labels in the monospaced font.
- **Cards:** Cards should have no background (transparent) with a 1px #333333 border, or a subtle #111111 solid fill. Titles inside cards use Public Sans.
- **Inputs:** Text fields use a solid #000000 fill with a persistent 1px border. Focus states use "Action Blue" with a 2px stroke.
- **Chips/Status Indicators:** Use "NASA Red" only for critical alerts. "NASA Blue" or "Action Blue" for active filters.
- **Data Visualizations:** Charts should utilize a high-contrast palette of primaries against the black background, ensuring lines are thin and precise.
- **Telemetry Bars:** Progress bars and capacity indicators should be rectangular with sharp or minimally rounded corners, reminiscent of cockpit instruments.