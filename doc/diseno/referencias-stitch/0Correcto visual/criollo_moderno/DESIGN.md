---
name: Criollo Moderno
colors:
  surface: '#f7f9ff'
  surface-dim: '#c9dcf3'
  surface-bright: '#f7f9ff'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#edf4ff'
  surface-container: '#e3efff'
  surface-container-high: '#d9eaff'
  surface-container-highest: '#d1e4fb'
  on-surface: '#091d2e'
  on-surface-variant: '#594238'
  inverse-surface: '#203243'
  inverse-on-surface: '#e8f2ff'
  outline: '#8c7166'
  outline-variant: '#e0c0b2'
  surface-tint: '#a23f00'
  primary: '#9e3d00'
  on-primary: '#ffffff'
  primary-container: '#c64f00'
  on-primary-container: '#fffbff'
  inverse-primary: '#ffb595'
  secondary: '#735c00'
  on-secondary: '#ffffff'
  secondary-container: '#fed023'
  on-secondary-container: '#6f5900'
  tertiary: '#73554e'
  on-tertiary: '#ffffff'
  tertiary-container: '#8d6d66'
  on-tertiary-container: '#fffbff'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#ffdbcd'
  primary-fixed-dim: '#ffb595'
  on-primary-fixed: '#351000'
  on-primary-fixed-variant: '#7c2e00'
  secondary-fixed: '#ffe084'
  secondary-fixed-dim: '#eec209'
  on-secondary-fixed: '#231b00'
  on-secondary-fixed-variant: '#574500'
  tertiary-fixed: '#ffdad2'
  tertiary-fixed-dim: '#e5beb5'
  on-tertiary-fixed: '#2b1611'
  on-tertiary-fixed-variant: '#5c403a'
  background: '#f7f9ff'
  on-background: '#091d2e'
  surface-variant: '#d1e4fb'
typography:
  display-lg:
    fontFamily: Montserrat
    fontSize: 48px
    fontWeight: '700'
    lineHeight: 56px
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: Montserrat
    fontSize: 32px
    fontWeight: '700'
    lineHeight: 40px
  headline-md:
    fontFamily: Montserrat
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
  body-lg:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '500'
    lineHeight: 28px
  body-md:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  label-xl:
    fontFamily: Inter
    fontSize: 20px
    fontWeight: '700'
    lineHeight: 20px
  label-md:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '600'
    lineHeight: 16px
    letterSpacing: 0.05em
  ticket-item:
    fontFamily: Inter
    fontSize: 22px
    fontWeight: '700'
    lineHeight: 26px
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  base: 8px
  touch-target: 48px
  gutter: 16px
  margin-mobile: 16px
  margin-tablet: 24px
  margin-desktop: 32px
---

## Brand & Style

The design system embodies the warmth of Venezuelan hospitality fused with the high-performance requirements of a fast-paced kitchen. It is **Modern Corporate** with a **Tactile** edge, prioritizing immediate recognition and physical comfort for staff.

The aesthetic balance is struck by using professional, systematic layouts (to handle complex POS data) paired with a "vibrant-organic" color palette inspired by terracotta, corn, and tropical wood. The UI must feel reliable and robust—ready to withstand the heat of the kitchen and the rush of the dining room.

**Key Principles:**
- **Clarity under Pressure:** High-contrast information hierarchy for "at-a-glance" reading.
- **Touch-First Ergonomics:** Exaggerated hit areas for fingers, not cursors.
- **Dual-Mode Optimization:** A clean, high-sunlight Light Mode for front-of-house and a high-contrast "OLED" Dark Mode for the kitchen to prevent eye fatigue.

## Colors

The palette is rooted in the "Terracotta Red" (Primary) and "Venezuelan Yellow" (Secondary) found in the brand's logo.

- **Primary (#D35400):** Used for critical actions, selected states, and brand-heavy elements.
- **Secondary (#F1C40F):** Used for "Pending" statuses and highlighting non-destructive primary information.
- **Tertiary (#4E342E):** An earthy brown used for secondary text and borders to ground the vibrant colors.
- **Neutral:** A deep slate blue-grey is used for structural UI elements to maintain a modern SaaS feel rather than a purely rustic one.

**Theme Specifics:**
- **Light Mode:** Uses a `#FDFEFE` background with subtle `#F4F7F6` surfacing.
- **Dark Mode (Kitchen):** Uses a `#0C0C0C` background. Component surfaces use `#1A1A1A` to ensure "Ticket" cards pop with high contrast.

## Typography

Typography is the backbone of the management system. We use **Montserrat** for headlines to provide a bold, confident character and **Inter** for all functional data to ensure maximum legibility at small sizes.

- **Size Scaling:** For the Kitchen (Dark Mode), font sizes for order items are increased by 20% compared to the Admin view to ensure they are readable from 3-5 feet away.
- **Weight:** Use SemiBold (600) or Bold (700) for all status labels and item quantities to prevent them from "washing out" under bright restaurant lights.
- **Language:** All casing should follow Spanish grammar rules, though specific labels like `ENTREGADO` use uppercase for instant recognition.

## Layout & Spacing

The system uses a **Fluid Grid** model with strict adherence to an 8px spacing scale. 

**Responsive Behavior:**
- **Tablet (Primary Device):** 12-column grid. Side navigation is persistent on the left (min 80px, max 240px). 
- **Kitchen Display (KDS):** A horizontal scrolling layout of cards. Each card has a fixed width (320px) to mimic a physical paper ticket.
- **Mobile:** Single column with a bottom navigation bar for quick status checks.

**Touch Targets:**
All interactive elements (buttons, checkboxes, list items) must maintain a minimum height of `48px` to accommodate grease-resistant or gloved hands in the kitchen.

## Elevation & Depth

This design system utilizes **Tonal Layers** combined with **Ambient Shadows** to create a functional hierarchy.

- **Level 0 (Background):** Flat, neutral color.
- **Level 1 (Cards/Surface):** Used for tickets and menu items. In light mode, a 1px border (`#EAECEE`) is used. In dark mode, a subtle elevation shadow (0px 4px 12px rgba(0,0,0,0.5)) is used.
- **Level 2 (Active Elements):** Modals and dropdowns use a high-diffusion shadow with a slight Primary color tint (rgba(211, 84, 0, 0.15)) to make them "float" above the management interface.
- **The "Kitchen Ticket" Effect:** Active kitchen orders use a thicker top-border (4px) colored by their status (e.g., Orange for "En Proceso") to mimic the feel of a ticket clipped to a rail.

## Shapes

The design uses a **Rounded** (0.5rem) corner strategy. This softens the "industrial" feel of a management tool, making it more approachable for staff while still fitting the tropical/organic brand theme.

- **Buttons:** 0.5rem (rounded-md).
- **Status Badges:** Full-pill (rounded-full) to distinguish them clearly from interactive buttons.
- **Input Fields:** 0.5rem with a 2px border on focus for high visibility.
- **Kitchen Tickets:** Top corners are rounded (0.5rem), but bottom corners are sharp (0px) to simulate a torn piece of paper.

## Components

### Action Buttons
- **Primary:** Terracotta background, White text. High-contrast shadow on hover.
- **POS Specialized:** Large squares (80x80px) for common menu items (e.g., Arepas, Cachapas) with secondary color icons.

### Status Badges
Badges use high-saturation backgrounds with high-contrast text for maximum legibility in high-stress environments.
- `Pendiente`: Yellow background / Black text.
- `Proceso`: Orange background / White text.
- `Entregado`: Green background / White text.
- `Cancelado`: Red background / White text.

### Kitchen Cards (Tickets)
- **Header:** Table number and Timer (auto-coloring red if > 15 mins).
- **Body:** List of items with `ticket-item` typography.
- **Footer:** "MARCAR COMO LISTO" (Mark as Ready) button, spanning the full width of the card.

### Input Fields
- Underline style for "Quick Entry" in POS.
- Boxed style with clear labels for "Admin Settings."
- All inputs must feature a "Clear" (X) button for easy correction.

### Lists
- Multi-line lists for "Recent Orders" with a trailing status icon and a leading time-stamp.