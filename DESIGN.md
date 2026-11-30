---
name: TextDash
description: Single-SMS sender where every message is posted like airmail, addressed, stamped and postmarked.
colors:
  ink: "#1b2a5e"
  text: "#26325a"
  muted: "#5d6889"
  ground: "#f6f7fb"
  paper: "#ffffff"
  line: "#e3e6f0"
  line-strong: "#cbd2e4"
  airmail-red: "#d62839"
  airmail-blue: "#4361ee"
  ok: "#1d7347"
  ok-soft: "#e8f4ed"
  bad: "#c01f31"
  bad-soft: "#fdecee"
  info-soft: "#eef1fc"
typography:
  display:
    fontFamily: "Bricolage Grotesque, Segoe UI, sans-serif"
    fontSize: "clamp(1.8rem, 1.4rem + 1.4vw, 2.4rem)"
    fontWeight: 800
    lineHeight: 1.1
    letterSpacing: "-0.025em"
  headline:
    fontFamily: "Bricolage Grotesque, Segoe UI, sans-serif"
    fontSize: "1.2rem"
    fontWeight: 700
    letterSpacing: "-0.01em"
  title:
    fontFamily: "Bricolage Grotesque, Segoe UI, sans-serif"
    fontSize: "1.35rem"
    fontWeight: 800
    fontFeature: "tnum"
  body:
    fontFamily: "Atkinson Hyperlegible, Segoe UI, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "Bricolage Grotesque, Segoe UI, sans-serif"
    fontSize: "0.72rem"
    fontWeight: 800
    letterSpacing: "0.1em"
  mono:
    fontFamily: "JetBrains Mono, ui-monospace, Consolas, monospace"
    fontSize: "0.88em"
    fontWeight: 500
    letterSpacing: "-0.01em"
    fontFeature: "tnum"
rounded:
  cell: "2px"
  stamp: "3px"
  field: "8px"
  card: "10px"
  pill: "999px"
spacing:
  cell-gap: "4px"
  stack-sm: "12px"
  stack-md: "24px"
  column-gap: "28px"
  card-pad: "clamp(20px, 3vw, 32px)"
  page-x: "clamp(16px, 4vw, 56px)"
components:
  button-primary:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
    rounded: "{rounded.pill}"
    padding: "0.85rem 1.6rem"
  button-primary-hover:
    backgroundColor: "#14204b"
  button-send:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
    rounded: "{rounded.pill}"
    padding: "1rem 1.9rem"
  button-ghost-danger:
    backgroundColor: "transparent"
    textColor: "{colors.bad}"
    rounded: "{rounded.pill}"
    padding: "0.45rem 0.95rem"
  button-ghost-danger-hover:
    backgroundColor: "{colors.bad-soft}"
  input-field:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.text}"
    rounded: "{rounded.field}"
    padding: "0.75rem 0.9rem"
  input-address-line:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    typography: "{typography.mono}"
    rounded: "0"
    padding: "0.45rem 0.1rem"
  card:
    backgroundColor: "{colors.paper}"
    rounded: "{rounded.card}"
    padding: "{spacing.card-pad}"
  nav-link:
    textColor: "{colors.muted}"
    rounded: "{rounded.pill}"
    padding: "0.55rem 0.9rem"
  nav-link-active:
    backgroundColor: "{colors.info-soft}"
    textColor: "{colors.ink}"
  badge-submitted:
    textColor: "{colors.ok}"
    typography: "{typography.label}"
    rounded: "{rounded.stamp}"
    padding: "0.2rem 0.5rem"
  badge-not-submitted:
    textColor: "{colors.bad}"
    typography: "{typography.label}"
    rounded: "{rounded.stamp}"
    padding: "0.2rem 0.5rem"
  alert-success:
    backgroundColor: "{colors.ok-soft}"
    textColor: "#155c37"
    rounded: "{rounded.card}"
    padding: "0.95rem 1.15rem"
  alert-error:
    backgroundColor: "{colors.bad-soft}"
    textColor: "#9b1828"
    rounded: "{rounded.card}"
    padding: "0.95rem 1.15rem"
---

# Design System: TextDash

## Overview

**Creative North Star: "The Airmail Letter"**

Every SMS is posted like airmail: addressed, stamped, postmarked. The interface is white envelope stock laid on a cool off-white ground, edged with the red-and-navy airmail chevron, written in navy ink. The send screen is one addressed envelope (To, Message, Post); History is a mail log; Contacts is an address book. The world refuses both the chat-bubble messenger clone and the grey admin dashboard.

Density is calm and legible to a grader in seconds: one primary action per screen, generous card padding, a 17px body. Postal objects carry the meaning, not decoration. The round dated postmark marks the envelope, the uppercase rubber-stamp labels carry honest status ("Submitted" / "Not submitted", never "Delivered"), and a monospace address line holds the phone number. The system is light-only by the owner's request; there is no dark theme.

**Key Characteristics:**
- White paper cards on a cool ground, navy ink, airmail red reserved for postal marks.
- The patterned airmail chevron appears in exactly two places: the 10px shell strip and the top edge of the compose envelope.
- Signature move: a live-dated round postmark on the envelope, echoed by a mini postmark that stamps into the success alert.
- Status as outlined rubber stamps in uppercase display type.
- Monospace only for phone numbers and counters.

## Colors

A restrained navy-on-white letter palette, with airmail red as the single warm voice and blue held back for focus.

### Primary
- **Airmail Navy Ink** (ink): headings, wordmark, primary and send buttons, active nav text, the address-line underline, filled counter cells. Hover deepens to #14204b.

### Secondary
- **Airmail Red** (airmail-red): the chevron's red bands, the postmark, the wordmark envelope icon, the text caret, an over-limit counter and the Unicode warning. Never used for body copy or fills.

### Tertiary
- **Airmail Blue** (airmail-blue): focus only. The 3px focus outline, focused field borders and their 4px translucent halo (rgba(67, 97, 238, .16)). It is not part of the chevron.

### Neutral
- **Envelope Stock** (paper): cards, top bar, fields.
- **Cool Ground** (ground): page background and nav hover.
- **Letter Text** (text): body copy.
- **Pencil Grey-Blue** (muted): secondary text, ledger words, table headers, inactive nav (5.6:1 on white).
- **Hairline** (line): card borders, row dividers, empty counter cells.
- **Ruled Line** (line-strong): field borders, table header rule, dashed preview "To" rule.
- **Status pairs**: ok / ok-soft for submitted, bad / bad-soft for not submitted and errors, info-soft for the active nav pill and neutral alerts.

### Named Rules
**The Postal Red Rule.** Airmail red belongs to postal marks (chevron, postmark, caret, over-limit warnings). Errors use the separate bad red; the two are never interchanged.

**The Two Chevrons Rule.** The patterned chevron (red, white, navy, white at 135deg) appears only on the shell strip (10px) and the compose envelope's top edge (7px). Other cards stay plain white stock.

## Typography

**Display Font:** Bricolage Grotesque (with Segoe UI, sans-serif)
**Body Font:** Atkinson Hyperlegible (with Segoe UI, sans-serif)
**Label/Mono Font:** JetBrains Mono (with ui-monospace, Consolas, monospace)

**Character:** A tight, characterful grotesque for headings and stamps over a body face built for legibility; the monospace is the typewritten address.

All three load from Google Fonts (Atkinson 400/700, Bricolage 600-800 with optical sizing, JetBrains Mono 500/700).

### Hierarchy
- **Display** (800, clamp(1.8rem to 2.4rem), 1.1, -0.025em, balanced wrap): page and envelope headings.
- **Headline** (700, 1.2rem, -0.01em): card titles.
- **Title** (800, 1.35rem, tabular numerals): ledger figures in the History head; the wordmark uses the same face at 1.45rem, -0.03em.
- **Body** (400, 17px, 1.55): all reading text; labels and alerts use the 700 weight.
- **Label** (800, 0.72rem, 0.1em, uppercase): rubber-stamp status badges. Table headers use the display face at 0.82rem, 700, 0.03em in sentence case.
- **Mono** (500, 0.88em, tabular): phone numbers, the recipient field (1.35rem), the character and part counter.

### Named Rules
**The Typewritten Address Rule.** JetBrains Mono is for phone numbers and counters only. Never use it for headings, labels or prose.

**The Stamp Case Rule.** Uppercase tracked type is reserved for status stamps and the text inside postmarks. Nothing else gets uppercase.

## Layout

Full-width white top bar (min 68px) under the chevron strip; content in a centered container (max 1200px, horizontal padding clamp(16px, 4vw, 56px), top clamp(24px, 4vw, 48px), 64px bottom). Compose and Contacts use a two-column grid: a fluid main column and a 380px side column with a 28px gap; side cards stack with 24px gaps. Pages without an envelope open with a heading plus a muted one-line description.

History totals are a ledger line, a single wrapped row of bold display figures with lowercase words ("12 posted", "9 submitted", "3 not submitted"). It is not a strip of stat cards.

Responsive: at 960px and below the grid collapses to one column and the top bar wraps. At 560px and below the postmark shrinks to 84px and drops its cancellation waves, the contact picker stacks under the recipient field, the send button goes full width, nav tightens, and the History table reflows each row into a stacked entry (time and recipient left, stamp top right, message full width; parts and provider hidden).

## Elevation & Depth

A light paper lift: cards sit just off the ground with a soft navy-tinted two-layer shadow plus a hairline border. Primary buttons carry a slightly deeper, tighter navy shadow. Ghost and small buttons, fields, badges and alerts are flat.

### Shadow Vocabulary
- **Paper lift** (`box-shadow: 0 1px 2px rgba(27, 42, 94, .06), 0 8px 24px -12px rgba(27, 42, 94, .18)`): every card.
- **Ink press** (`box-shadow: 0 1px 2px rgba(27, 42, 94, .2), 0 6px 16px -8px rgba(27, 42, 94, .55)`): primary and send buttons at rest; removed when disabled.
- **Focus halo** (`box-shadow: 0 0 0 4px rgba(67, 97, 238, .16)`): focused boxed fields.

### Named Rules
**The Soft Paper Rule.** Shadows are diffuse and navy-tinted, never black and never hard-offset.

## Shapes

Gently rounded paper (10px cards and alerts, 8px fields), fully round pills for buttons and nav links, and near-square 3px corners on rubber stamps so they read as stamped ink. Counter cells are 22x8px bars at 2px. The recipient field drops its box entirely and becomes an addressed line: no radius, a 2px navy underline. The postmark is a perfect circle (double ring with arced text), rotated about -11deg; the mini postmark sits at -12deg. The preview "To" row uses a dashed ruled line.

## Components

### Buttons
Confident navy ink pills.
- **Shape:** fully round (999px).
- **Primary:** navy ink fill, white 700 text, 1rem, icon gap 0.55rem, ink-press shadow. The send variant is larger (1.05rem) with the send icon.
- **Hover / Focus:** fill deepens to #14204b over 0.2s; active nudges down 1px; focus is the global 3px blue outline. Disabled turns #7d87a8 with a progress cursor (double-send protection).
- **Small:** 0.9rem, no shadow. **Ghost danger:** transparent with bad-red text and a 1.5px #ecc3c8 border, hover fills bad-soft (contact delete).

### Chips (status stamps)
- **Style:** transparent, 2px currentColor border, 3px radius, uppercase display label. Submitted in ok green, Not submitted in bad red.
- **State:** two values only; the vocabulary is fixed.

### Cards / Containers
- **Corner Style:** 10px.
- **Background:** paper, 1px hairline border.
- **Shadow Strategy:** paper lift (see Elevation & Depth).
- **Internal Padding:** clamp(20px, 3vw, 32px). The envelope variant adds top padding and the 7px chevron edge.

### Inputs / Fields
- **Style:** paper fill, 1.5px ruled-line border, 8px radius, 0.75rem 0.9rem padding; hover border #aab3cc. Selects use a custom muted chevron caret. Textareas start at 170px, resizable vertically.
- **Address line:** the recipient field is mono 1.35rem navy on a 2px navy underline, no box.
- **Focus:** border turns airmail blue with the 4px halo; the address line swaps to a blue underline.
- **Error:** bad-red border, #fffafa fill, bold bad-red message below.

### Navigation
White top bar with the red envelope icon and navy wordmark, then pill links with 18px stroke icons in muted 700 text. Hover goes ink on ground; active is ink on info-soft with aria-current. On mobile the pills tighten (16px icons, 0.95rem).

### Postmark (signature)
A round red postmark at the compose envelope's top right (118px): an outer and inner ring, arced "TEXTDASH · PILIPINAS · SMS ·" text, today's date and year in the centre, and wavy cancellation lines to its left. After a successful send the success alert carries a 62px mini postmark reading "SUBMITTED · TEXTDASH ·" with the date, in the alert's own green, stamping in with a 0.6s scale-and-fade (cubic-bezier(.16, 1, .3, 1)). All motion is disabled under reduced-motion.

### SMS Part Counter
A mono readout of characters and parts with six 22x8px cells that fill navy per part used, and turn airmail red when over the limit.

## Do's and Don'ts

### Do:
- **Do** keep the system light-only: cool ground (#f6f7fb), white stock, navy ink.
- **Do** carry status with the outlined rubber-stamp label and only the words "Submitted" and "Not submitted".
- **Do** set phone numbers and counters in JetBrains Mono with tabular numerals.
- **Do** keep the postmark dated live and let the mini postmark stamp only into the success alert after a send.
- **Do** show totals as a ledger line of figures and words.
- **Do** reflow the History table into stacked entries at 560px and below.

### Don't:
- **Don't** call a message "Delivered" or style any state as delivery.
- **Don't** add the patterned chevron to any surface beyond the shell strip and the compose envelope.
- **Don't** build chat bubbles or a grey admin dashboard with stat cards.
- **Don't** use airmail red for errors or body text, or airmail blue for anything but focus.
- **Don't** use black or hard-offset shadows.
- **Don't** add a dark theme.
