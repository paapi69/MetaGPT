# PM Max Frontend Design

Date: 2026-04-27
Status: Locked for MVP

## Purpose

This document completes the missing frontend design pass for PM Max. It translates the approved product direction and Behance-derived component map into an implementation-ready UI specification.

This spec is grounded in:

1. The master PM Max design
2. The approved artifact command center direction
3. The locked Behance component references
4. The decision to use review-and-revise prompts instead of full inline artifact editing
5. Desktop-first, tablet-good responsive priority

This is not an open-ended dashboard brief. The approved PM Max component-map screenshot is the exact frontend target for MVP adaptation. The build should follow that shell, panel rhythm, and component hierarchy while replacing logistics content with PM Max product content.

## Design Source And Adaptation Rules

PM Max takes visual inspiration from the approved C3 dashboard references, but adapts them into a product-definition workspace rather than copying logistics semantics.

Locked inspiration mappings:

1. Workspace shell: dark three-column command-center frame
2. Top strip: compact status/summary chips
3. Right rail: stacked intelligence modules
4. Artifact cards: modular review surfaces
5. Donut widget: clarification readiness summary
6. Matrix widget: blocker/risk density view

Do not copy literally:

1. Map-centered canvases
2. Tactical or military wording
3. Exact telemetry semantics
4. Over-dense small-text layouts
5. Logistics-specific iconography

## Locked Component Map

The frontend build should map directly to the approved numbered component references.

### Primary shell components

1. `Workspace Shell`
   The PM Max app frame. A premium dark command-center shell with persistent left rail, center working canvas, and right intelligence rail.
2. `Run Status Strip`
   Compact top summary strip containing readiness, research, approval, and export state.
3. `Intelligence Rail`
   Right-side stacked intelligence modules for blockers, assumptions, research, and specialist activity.
4. `Artifact Cards`
   Modular review cards for `Brief`, `Research`, `PRD`, `Architecture`, `Execution`, `QA`, and `Decision Log`.
5. `Pre-Export Review`
   Dense final bundle review surface with all critical readiness and approval information visible in one place.

### Secondary supporting components

1. `Typography Mood`
   Strong, premium workspace heading system with confident titles and clear section hierarchy.
2. `Mini KPI Cards`
   Small compact summary cards for artifact counts, approval counts, blocker counts, and research confidence.
3. `Readiness Widget`
   Circular readiness summary showing score, pass/fail state, and blocker visibility.
4. `Risk Matrix`
   Compact matrix for unresolved dimensions, artifact dependency health, or blocker density.
5. `Surface Styling`
   Premium dark command-center panels with clear panel boundaries, subtle depth, and deliberate spacing.

### Non-negotiable implementation rule

If a frontend decision would make the product drift toward a generic admin dashboard, generic chat app, or generic doc app, it is the wrong decision. The implementation should stay anchored to the approved component-map layout and visual hierarchy.

## Information Architecture

### Primary navigation

The product should use a persistent left-side navigation with these top-level destinations:

1. `Current Run`
2. `Artifacts`
3. `Runs`
4. `Exports`
5. `Settings`

`Current Run` is the default home and the primary product surface for new and in-progress work.

### Page responsibilities

1. `Current Run`
   Active intake, clarification, research, synthesis, generation, and first-pass review
2. `Artifacts`
   Cross-run artifact board and artifact detail access
3. `Runs`
   Historical run list, statuses, timestamps, and resumable sessions
4. `Exports`
   Generated handoff bundles and export history
5. `Settings`
   Product preferences, model/tool settings, and future integrations

## Primary Screens

### 1. Current Run workspace

The default operational home. This is where the user spends most of their time during an active run.

### 2. Artifact detail

A focused artifact reader/reviewer for PRD, Architecture, Execution, QA, Research, or Decision Log.

### 3. Artifact board

A board/list view of artifacts across the active run, with statuses, attribution, blocker counts, and filters.

### 4. Runs list

A history view showing past runs, active stage, status, updated time, and export state.

### 5. Export review

A final pre-export bundle review screen that collects all critical readiness, approval, and blocker information in one place.

## Workspace Shell

### Desktop layout

The default shell is a three-column split studio:

1. Left rail
2. Center canvas
3. Right intelligence rail

### Left rail

The left rail should contain:

1. Brand/product anchor
2. Primary nav items
3. Current run stage list
4. Recent specialist activity summary
5. Resume/exit run affordance

The left rail is operational, not decorative. It should stay narrow and scannable.

### Top status strip

A compact top strip should sit above the center canvas. It contains:

1. Active run title
2. Clarification readiness state
3. Research mode (`none`, `light`, `deep`)
4. Overall approval state
5. Export readiness state

These should be shown as compact, high-contrast chips/cards rather than verbose labels.

The top strip should visually match the approved compact summary-card rhythm, not a plain text toolbar.

### Right intelligence rail

The right rail is a stacked panel system for high-trust decision signals. It contains:

1. Clarification readiness widget
2. Blocking unknowns
3. Assumptions and inferred facts
4. Research trigger reason or research summary
5. Specialist activity timeline
6. Dependency warnings between artifacts

The right rail should always show why PM Max is asking something, pausing something, or allowing something.

The right rail should visually feel like the approved intelligence cluster: tall, modular, data-rich, and clearly grouped.

## Center Canvas Modes

The center canvas uses a hybrid thread-to-doc morph. It does not stay purely chat-first or purely doc-first.

### Mode 1: Intake

The center shows:

1. Prompt input or structured brief input
2. Examples and starter cues
3. Existing run continuation if present

### Mode 2: Clarification

The center becomes a guided conversation workspace. It shows:

1. Current question
2. Prior answer thread
3. Evolving brief summary
4. Inline explanation when PM Max asks a question

### Mode 3: Synthesis

The center shifts toward document form. It shows:

1. Structured brief
2. Product definition sections
3. Gaps that still block generation

### Mode 4: Artifact review

After generation, the center becomes an artifact-first review surface. It shows:

1. Selected artifact content
2. Status and attribution
3. Revision request actions
4. Cross-links to related artifacts

## Clarification Workspace Behavior

The clarification experience should feel guided and rigorous, not like generic chat.

Required behavior:

1. One high-value question at a time
2. Current brief summary visible during clarification
3. Readiness progress visible without becoming distracting
4. Explicit blocker labels when PM Max cannot proceed
5. Research triggers surfaced inline when activated

MVP artifact editing mode:

1. Users do not directly edit the full artifact body inline
2. Users review artifact content
3. Users request changes through targeted revise prompts
4. PM Max regenerates affected sections while preserving provenance and state

## Artifact Board Layout

### Placement

Artifact cards appear in two places:

1. Inline within `Current Run` after generation
2. Fully expanded in the dedicated `Artifacts` view

### Artifact cards

Each artifact card must show:

1. Artifact title
2. Artifact kind
3. Status (`Draft`, `Needs Review`, `Approved`, `Revised`, `Blocked`)
4. Specialist attribution
5. Blocker count
6. Last updated time
7. Quick action (`Open`, `Review`, `Revise`, or `Approve`)

Each artifact card should use the approved modular review-panel rhythm rather than flat list styling.

### Artifact grouping

The `Artifacts` view should support:

1. Group by status
2. Group by artifact kind
3. Filter to current run
4. Filter to blocked or unapproved artifacts

## Visual Language

### Shell vs content contrast

PM Max should use:

1. A premium dark shell for chrome, rails, and control surfaces
2. A slightly lighter dark panel system for modular cards
3. A more editorial reading surface for center-canvas documents

### Color roles

Colors should be role-based:

1. Accent color for active state and guidance
2. Green for approved/healthy
3. Amber for warning/research/needs review
4. Red for blockers
5. Muted neutral for background and inactive state

Do not overload the product with neon accents everywhere. Reserve saturation for meaning.

### Typography

Use strong display hierarchy inspired by the approved typography board:

1. Large confident workspace titles
2. Clear section titles
3. Dense but legible metadata text
4. Slightly editorial artifact reading typography

### Card and panel rhythm

Cards should feel modular and deliberate:

1. Strong boundaries
2. Subtle depth
3. Tight internal spacing
4. Scannable status hierarchy

Required visual anchors from the approved component map:

1. Premium dark shell surfaces
2. Framed working areas
3. Compact KPI-style cards
4. Strong right-rail module grouping
5. Circular readiness widget
6. Matrix-style blocker/risk view
7. Distinct pre-export review surface

## State Behavior

### Empty states

Required empty states:

1. No run started
2. No artifacts generated yet
3. No research triggered
4. No blockers
5. No exports yet

Each empty state should explain what happens next instead of feeling blank.

### Loading states

Required loading states:

1. Run booting
2. Clarification thinking
3. Research running
4. Specialist generation running
5. Export bundling

Loading should communicate which stage is active and why.

### Error states

Required error states:

1. Clarification cannot proceed
2. Research failed
3. Artifact generation partial failure
4. Export blocked
5. Session restore failure

Errors should appear inline with the affected panel, not only as global banners.

### Approval and revision behavior

Artifacts move through:

1. `Draft`
2. `Needs Review`
3. `Approved`
4. `Revised`

If an upstream artifact becomes invalid, downstream artifacts should surface dependency warnings instead of silently remaining approved.

## Responsive Rules

### Desktop

Use full three-column split studio:

1. Persistent left rail
2. Full center canvas
3. Persistent right intelligence rail

### Tablet

Use two-column mode:

1. Left rail remains visible or partially collapsible
2. Right rail collapses into a drawer or tabbed inspector
3. Artifact strip remains visible

### Mobile

Mobile is simplified and review-first. It is not full feature parity.

Mobile should use:

1. Single-column stage view
2. Top progress/status bar
3. Bottom sheet for blockers/readiness
4. Horizontal artifact strip
5. Stacked artifact cards in list form

Direct long-form review is supported. Dense command-center interaction is reduced.

## Acceptance Criteria

The frontend design pass is complete when:

1. An implementer can build the shell without inventing layout structure
2. An implementer can build artifact cards without inventing state contents
3. Clarification behavior is specified clearly enough to avoid generic chat UI
4. Desktop/tablet/mobile priorities are explicit
5. Visual direction is distinctive and anchored to approved references without copying their domain semantics
6. The numbered component map is specific enough that the implementation can be reviewed against it
7. The shell, status strip, intelligence rail, artifact cards, readiness widget, risk matrix, and pre-export review are all explicit build targets
