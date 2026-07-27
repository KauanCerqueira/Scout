---
name: Scout
description: Painel de controle local para candidaturas de emprego automatizadas com segurança
colors:
  ink: "oklch(22% 0.014 260)"
  ink-muted: "oklch(46% 0.014 260)"
  paper: "oklch(98% 0.004 90)"
  surface: "oklch(99% 0.002 90)"
  surface-sunken: "oklch(96% 0.006 250)"
  border: "oklch(90% 0.007 250)"
  border-strong: "oklch(82% 0.009 250)"
  signal: "oklch(45% 0.16 265)"
  signal-deep: "oklch(37% 0.15 265)"
  signal-soft: "oklch(94% 0.03 265)"
  amber: "oklch(60% 0.15 70)"
  amber-soft: "oklch(95% 0.04 75)"
  amber-ink: "oklch(35% 0.10 65)"
  forest: "oklch(50% 0.12 145)"
  forest-soft: "oklch(94% 0.035 150)"
  danger: "oklch(55% 0.19 25)"
  danger-deep: "oklch(48% 0.19 25)"
  danger-soft: "oklch(95% 0.035 25)"
typography:
  display:
    fontFamily: "Manrope Variable, Manrope, Avenir Next, system-ui, sans-serif"
    fontSize: "1.75rem"
    fontWeight: 620
    lineHeight: 1.15
    letterSpacing: "-0.01em"
  stat:
    fontFamily: "Manrope Variable, Manrope, Avenir Next, system-ui, sans-serif"
    fontSize: "1.375rem"
    fontWeight: 590
    lineHeight: 1.2
  title:
    fontFamily: "Manrope Variable, Manrope, Avenir Next, system-ui, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 590
    lineHeight: 1.3
  body:
    fontFamily: "Manrope Variable, Manrope, Avenir Next, system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.55
  control:
    fontFamily: "Manrope Variable, Manrope, Avenir Next, system-ui, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 510
    lineHeight: 1.4
  caption:
    fontFamily: "Manrope Variable, Manrope, Avenir Next, system-ui, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 400
    lineHeight: 1.4
  label:
    fontFamily: "Manrope Variable, Manrope, Avenir Next, system-ui, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 510
    letterSpacing: "0.04em"
rounded:
  sm: "6px"
  md: "8px"
  lg: "12px"
  pill: "999px"
spacing:
  xs: "6px"
  sm: "10px"
  md: "16px"
  lg: "24px"
  xl: "36px"
components:
  button-primary:
    backgroundColor: "{colors.signal}"
    textColor: "{colors.surface}"
    rounded: "{rounded.sm}"
    padding: "10px 16px"
  button-primary-hover:
    backgroundColor: "{colors.signal-deep}"
  status-pill-safe:
    backgroundColor: "{colors.forest-soft}"
    textColor: "{colors.forest}"
    rounded: "{rounded.pill}"
    padding: "4px 10px"
  status-pill-attention:
    backgroundColor: "{colors.amber-soft}"
    textColor: "{colors.amber-ink}"
    rounded: "{rounded.pill}"
    padding: "4px 10px"
---

# Design System: Scout

## Overview

**Creative North Star: "The Control Room"**

Scout reads like the control panel of someone who checks in often and needs the
truth at a glance: is automation safe right now, does anything need me. Not a dark
hacker-tool dashboard, not a playful consumer app — a calm, precise instrument for
two people (so far) making real decisions about money and career, one a developer,
one a legal assistant. It refuses the category default for "AI tool" (near-black
canvas, single neon accent, glowing edges): Scout runs on warm-white paper with a
disciplined ink-and-signal palette instead.

Structure carries the weight, not decoration. Hairline borders and a tight surface
ladder create hierarchy; a single confident indigo (signal) marks action and
selection; amber is reserved exclusively for what needs a human's attention
(paused automation, pending review, unresolved gaps) — nothing else may use it, so
its appearance is always meaningful, never decorative.

**Key Characteristics:**
- Warm-white paper ground, never stark white or near-black.
- Marca cartográfica do Scout usa o símbolo de linhas topográficas em signal
  indigo e wordmark em ink; a assinatura horizontal é a versão primária e o
  símbolo isolado identifica favicon e espaços compactos.
- One accent for action (signal indigo), one for attention (amber) — never mixed.
- Flat surfaces, hairline borders, no drop shadows at rest.
- Manrope throughout; weight does the differentiating, not a second typeface.
- Status is always visible before detail — a strip at the top answers "is
  everything OK" before the visitor scrolls to anything else.

## Colors

Warm neutrals carry the canvas; two disciplined accents carry meaning.

### Primary
- **Signal Indigo** (`oklch(45% 0.16 265)` / ~#3c3a9e): primary actions, active
  navigation, links, current selection, focus rings.

### Secondary
- **Amber Alert** (`oklch(60% 0.15 70)` / ~#b3711f): reserved exclusively for
  states that need human attention — kill switch paused, pending manual review,
  unconfirmed gap. Never used for decoration or unrelated emphasis.

### Tertiary
- **Forest Confirm** (`oklch(50% 0.12 145)` / ~#2f7a4a): safe/active/sent
  confirmation states — automation running, item approved, submission logged.
- **Signal Danger** (`oklch(55% 0.19 25)` / ~#c23b2a): destructive or blocking
  actions — reject, pause with consequence, hard errors.

### Neutral
- **Paper** (`oklch(98% 0.004 90)` / ~#faf9f7): page background.
- **Surface** (`oklch(99% 0.002 90)` / ~#fdfdfc): card and panel background,
  fractionally lighter than paper so cards read as lifted without a shadow.
- **Surface Sunken** (`oklch(96% 0.006 250)` / ~#f2f3f6): sidebar, status strip,
  input backgrounds — a cooler-tinted layer beneath content.
- **Border** (`oklch(90% 0.007 250)` / ~#dbdce3): default hairline dividers.
- **Border Strong** (`oklch(82% 0.009 250)` / ~#c3c5d0): input borders, focus-
  adjacent structure.
- **Ink** (`oklch(22% 0.014 260)` / ~#232333): primary text.
- **Ink Muted** (`oklch(46% 0.014 260)` / ~#6b6c7c): secondary text, captions,
  timestamps.

### Named Rules
**The One Meaning Rule.** Amber never appears for anything except "this needs a
human." If a state is not asking for attention, it does not get amber.

## Typography

**Body Font:** Manrope Variable (fallback: Avenir Next, system-ui, sans-serif)

**Character:** A single, disciplined sans carries every role. Weight and size
differentiate, not a second typeface — labels lean on a custom 510 weight (between
Regular and Semibold) for emphasis without the heaviness of true bold.

### Hierarchy
- **Display** (620, 1.75rem, 1.15 line-height, -0.01em tracking): page title only
  ("Scout").
- **Stat** (590, 1.375rem, 1.2): status-strip numbers — submissions remaining,
  pending review count.
- **Title** (590, 1.0625rem, 1.3): section/card headings.
- **Body** (400, 0.9375rem, 1.55): all prose, form values, list content.
- **Control** (510, 0.875rem, 1.4): button labels, audit rows, summary/disclosure
  labels — interactive text that needs more presence than a caption but doesn't
  carry prose.
- **Caption** (400, 0.8125rem, 1.4, ink-muted): secondary/meta text — form field
  hints, timestamps, helper copy under a control.
- **Label** (510, 0.75rem, 0.04em tracking, uppercase): field labels, status
  pills, eyebrow text, table headers.

A tighter ratio than a marketing surface would use is deliberate here — Operate
mode carries more type steps than a brand page, and the steps stay legible
because weight (400 / 510 / 590 / 620), not just size, does the differentiating.

### Named Rules
**The One Family Rule.** Every element uses Manrope. A second family is never
introduced, including for data or numerals.

## Layout

Sidebar (280px, fixed) + main content, the proven Operate pattern: profile
switcher and onboarding wizard live in the sidebar; everything scoped to the
active profile lives in the main column. A status strip pinned to the top of
the main column shows kill switch state, application mode, remaining daily
submissions, and pending review count before any other content — the "is
everything OK" answer arrives before detail, on every screen including the
onboarding wizard. Content sections stack in a single column at 720–880px measure;
data-dense areas (audit log, platform grid) may run wider. Below 760px the sidebar
collapses above the content.

## Elevation & Depth

Flat by default. Hierarchy comes from the surface ladder (paper → surface →
surface-sunken) and 1px hairline borders, not shadows. The only shadow in the
system is a soft ambient shadow on truly floating elements (dropdown menus,
toasts) that must visually separate from a stacking context they aren't the
size of.

### Shadow Vocabulary
- **Float** (`box-shadow: 0 8px 24px oklch(22% 0.014 260 / 0.12)`): dropdowns,
  toasts, anything positioned above the flow.

### Named Rules
**The Flat-at-Rest Rule.** Cards and panels never carry a shadow at rest. Depth
is structural (the surface ladder + borders), reserved motion for things that are
genuinely floating above the page.

## Shapes

Cards, panels, and inputs use an 8px radius (`{rounded.md}`); buttons use 6px
(`{rounded.sm}`) — slightly tighter, so actions read as more precise than
containers. Status pills are fully rounded (`{rounded.pill}`) — the one place the
system uses a pill shape, so it stays legible as "this is a state," not a button.
Borders are 1px solid, never doubled or dashed.

## Components

### Buttons
- **Shape:** 6px radius.
- **Primary:** signal indigo background, surface text, 10px/16px padding, weight
  510 label.
- **Hover / Focus:** primary darkens to signal-deep; focus-visible gets a 2px
  signal-soft ring offset 2px from the border.
- **Secondary / Ghost:** surface background, border-strong outline, ink text;
  hover fills surface-sunken.
- **Danger:** signal-danger background, surface text — reserved for destructive
  confirmations (reject, pause with consequence).

### Chips / Status Pills
- **Style:** pill radius, label typography, 4px/10px padding.
- **State:** forest-soft background + forest text for safe/active/sent; amber-
  soft background + amber-ink text for anything needing attention; surface-
  sunken + ink-muted for neutral/inactive.

### Cards / Containers
- **Corner Style:** 8px radius.
- **Background:** surface, sitting on paper.
- **Shadow Strategy:** none at rest (see Elevation).
- **Border:** 1px border (default hairline).
- **Internal Padding:** `{spacing.lg}` (24px), `{spacing.md}` (16px) between
  internal groups.

### Inputs / Fields
- **Style:** surface background, border-strong outline, 8px radius, 10px/12px
  padding, body typography.
- **Focus:** border shifts to signal, 2px signal-soft ring.
- **Error:** border shifts to danger, helper text in danger.
- **Disabled:** surface-sunken background, ink-muted text.

### Navigation (Sidebar)
- **Style:** surface-sunken background, label typography for section headers,
  body typography for items; active profile/item gets a signal-soft background
  with signal text, 6px radius; hover gets a subtler surface background shift.

### Status Strip (Signature Component)
Four compact stat cells (kill switch state, application mode, submissions
remaining today, pending review count) laid edge-to-edge along the top of the
main column, divided by hairline borders rather than gaps — reads as one
instrument, not four separate cards. Each cell pairs a label (uppercase,
ink-muted) with a large body-weight value and, where relevant, a status pill.
The application-mode cell never uses amber: the mode is information, not an
alarm — it reads as plain stat text with a caption ("você revisa cada envio" /
"envia até o teto diário").

### Feedback Region
A single `role="status"` live region sits at the top of the main column and
carries every asynchronous outcome — no native `alert`/`window.confirm`
anywhere. Four semantic variants: **info** (signal-soft/signal-deep) for neutral
outcomes, **success** (forest-soft/forest) for confirmed mutations, **warning**
(amber-soft/amber-ink) for outcomes that need human review (unverified AI
estimate, automation paused, automatic mode activated), and **error**
(danger-soft/danger) for failed requests and validations. Inline field errors
(danger text + danger input border) sit next to the offending control; the
banner never replaces inline validation.

### Confirm Dialog
Consequential actions (kill switch, enabling platform submission, switching to
automatic mode, approving/rejecting review items, activating a profile in
automatic mode) use an in-system `alertdialog`: surface card with the Float
shadow (its sanctioned use), consequence copy in plain language, cancel +
confirm buttons, Esc/backdrop dismissal, focus moved to the confirm action.
Destructive confirmations use the danger button.

## Do's and Don'ts

### Do:
- **Do** keep amber exclusive to states that need a human's attention — including
  warning feedback (unverified estimates, automation paused, automatic mode).
- **Do** lead every screen with the status strip before any other content —
  including the onboarding wizard.
- **Do** use hairline borders and the surface ladder for hierarchy instead of
  shadows.
- **Do** use weight 510 for labels and emphasis instead of introducing bold text
  everywhere.
- **Do** give every consequential action an in-system confirm with consequence
  copy; never `window.confirm` or native `alert`.

### Don't:
- **Don't** default to a dark near-black canvas — paper is the default ground.
- **Don't** use signal indigo for anything except action and selection; don't use
  it for status.
- **Don't** add a shadow to a card or panel at rest.
- **Don't** introduce a second typeface for data, numerals, or emphasis.
- **Don't** surface raw backend vocabulary (`event_type`, decision codes,
  "Discovery/Submission") in the UI — interface copy is always plain pt-BR.
- **Don't** use placeholder-only fields in forms; every input gets a persistent
  visible label.
