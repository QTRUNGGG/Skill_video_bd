---
name: liquid-glass-presentation
description: Design and render Apple-style translucent Liquid Glass cards, mobile-first typography, animated KPI/bar/stack/photo presentation layouts, and TikTok/Reels/Shorts 9:16 or 16:9 Safe Zone choreography for HTML5/CSS3 motion graphics, explainers, and web UIs. Completely topic-agnostic and decoupled from map or background-blur logic; pair optionally with cinematic-blur-backdrop or satellite-map-video.
---

# Liquid Glass & Mobile-First Presentation System

Build broadcast-grade, topic-agnostic **Apple-style translucent Liquid Glass** presentation overlays, animated data cards, and clean vertical (`9:16`) or widescreen (`16:9`) visual choreography using real HTML5/CSS3 `backdrop-filter` refraction.

> **Scope & Modularity:** This skill governs **only** the foreground Liquid Glass surface, typography, card components, layout rhythm, and Safe Zone geometry. It makes **zero assumptions** about your background (stock video, photography, 3D/WebGL, gradient, or map) or content domain.
> - Need animated background rack-focus blur? Pair with the **`cinematic-blur-backdrop`** skill.
> - Need satellite tile zoom or vector cartography underneath? Pair with the **`satellite-map-video`** skill.

---

## Bundled Templates & Scripts

Use these drop-in files directly (fetch via `get_skill_resources` when executing this skill):
- `templates/liquid-glass.css` — Production CSS for `.glass-liquid`, 9:16 & 16:9 Safe Zone stages, and all 4 presentation card components.
- `templates/presentation-starter.html` — Complete topic-agnostic runnable HTML5 demo with deterministic `window.seek(t)` and sample JSON schema for all card types.
- `scripts/qa_safezone_overlay.py` — Draws red TikTok/Reels/Shorts exclusion overlays onto rendered `1080×1920` PNG frames and builds a contact sheet for visual QA.

---

## 1. True Translucent Liquid Glass Recipe (NOT Dark Opaque Cards)

The signature look comes from letting the live background visibly refract and tint through the glass while keeping white text razor-sharp over both bright and dark areas.

### Core CSS Formula (`.glass-liquid`)
```css
.glass-liquid {
  position: relative;
  overflow: hidden;
  background: linear-gradient(
    148deg,
    rgba(255, 255, 255, 0.22) 0%,
    rgba(214, 232, 255, 0.12) 44%,
    rgba(10, 20, 38, 0.36) 100%
  );
  -webkit-backdrop-filter: blur(26px) saturate(185%) brightness(0.84);
  backdrop-filter: blur(26px) saturate(185%) brightness(0.84);
  border: 1.5px solid rgba(255, 255, 255, 0.44);
  box-shadow:
    0 24px 64px rgba(3, 10, 24, 0.44),
    0 6px 18px rgba(3, 10, 24, 0.24),
    inset 0 1.5px 1px rgba(255, 255, 255, 0.68),
    inset 1.5px 0 1px rgba(255, 255, 255, 0.30),
    inset 0 -1px 1px rgba(255, 255, 255, 0.14);
  border-radius: 34px;
}

/* Top-left specular light sheen */
.glass-liquid::before {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: inherit;
  background: linear-gradient(
    165deg,
    rgba(255, 255, 255, 0.22) 0%,
    rgba(255, 255, 255, 0.05) 26%,
    rgba(255, 255, 255, 0.0) 52%
  );
  pointer-events: none;
}

.glass-liquid > * {
  position: relative;
  z-index: 1;
}
```

### Non-Negotiable Visual Rules
1. **Never use opaque dark fills (`rgba(10,18,32,0.85+)`)**: That kills refraction and looks like a flat PowerPoint box. Keep alpha between `0.12–0.36` and rely on `backdrop-filter: blur(26px) saturate(185%) brightness(0.84)` plus crisp text shadows for readability.
2. **Never add neon glow or outer color blooms**: Clarity comes from the `1.5px` white specular rim (`rgba(255,255,255,0.44)`) and soft dark elevation shadow — zero neon.
3. **Never place a permanent chapter pill bar across the top**: Floating top status pills clutter the frame and fight platform UI. Use a Hero Title Card only on key opener, transition, or outro beats.
4. **Always protect readability with subtle text shadows**: Every white text element on translucent glass must carry `text-shadow: 0 2px 12px rgba(4, 10, 22, 0.62)` so text stays legible even if a white cloud or bright highlight moves behind the card.

---

## 2. Strict Safe Zone Geometry (9:16 & 16:9)

### Mobile Vertical `9:16` (`1080×1920` — TikTok / Reels / YouTube Shorts)
Platform buttons (like, comment, share), captions, and top search bars cover the edges. Lock **every** card, title, and chart inside `#safeStage`:
- **Top margin:** `>= 200px`
- **Bottom margin:** `>= 380px`
- **Left margin:** `>= 60px`
- **Right margin:** `>= 150px` (right-hand interaction rail!)
- **Usable `#safeStage` box:** `width: 870px; height: 1340px; top: 200px; left: 60px;`

### Widescreen `16:9` (`1920×1080` — YouTube / Presentations)
- **Margins:** `top: 80px; bottom: 110px; left: 96px; right: 96px;`
- **Usable `#safeStage` box:** `width: 1728px; height: 890px;`
- Place data cards either bottom-left (`width: 780px`) or right-docked (`width: 680px`) to leave breathing room for the main visual subject.

---

## 3. The 4 Presentation Card Components

Alternate layouts every **5–10 seconds** using vertical stacking (never cramped side-by-side columns on 9:16):

| Layout | Component | Position in 9:16 `#safeStage` | Best Used For |
| :--- | :--- | :--- | :--- |
| **Layout A** | **Hero Title Card** (`#heroTitleBox`) | Top (`top: 0`, full `870px` width) | Hook opener, chapter pivot, or closing takeaway while background fills lower 70% |
| **Layout B1** | **KPI + Bar Chart Card** (`type: "kpi_bar"`) | Bottom (`bottom: 0`, `870px` width) | Big hero number count-up (`94px`) + badge + 2 comparison bars |
| **Layout B2** | **Animated Horizontal Bars** (`type: "bars"`) | Bottom (`bottom: 0`, `870px` width) | Ranking 2–5 items or comparing 2 opposing metrics |
| **Layout B3** | **Comparison / Key-Point Stack** (`type: "stack"`) | Bottom (`bottom: 0`, `870px` width) | 3 concise bullets/trade-offs with right-aligned semantic meta pills |
| **Layout C** | **Photo-in-Glass Card** (`#photoCard`) | Upper-center (`top: 72px`, `870px` width) | Documentary photo (`826×700px`, `object-fit: cover`, slow Ken Burns zoom) + floating glass chip + headline + 2-stat strip |

### Semantic Accent Palette (High Contrast on Glass)
Use semantic color accents sparingly on tags, bar fills, and stat numbers — keep body text crisp white (`#ffffff` / `rgba(241,245,249,0.94)`):
- **Primary / Neutral Highlight (Cyan):** `#7dd3fc` (bar gradient `#0ea5e9 -> #7dd3fc`)
- **Featured / Leader / Money (Gold):** `#fcd34d` (bar gradient `#f59e0b -> #fde68a`)
- **Positive / Growth (Emerald):** `#6ee7b7` (bar gradient `#10b981 -> #6ee7b7`)
- **Warning / Cost / Deficit (Alert Red):** `#fca5a5` (bar gradient `#ef4444 -> #fca5a5`)
- **Baseline / Comparison (Slate):** `#e2e8f0` (bar gradient `#94a3b8 -> #e2e8f0`)

---

## 4. Mobile-First Typography & Anti-Wrap Rules

Use a geometric humanist sans-serif with clean diacritics (**`Be Vietnam Pro`** for Vietnamese or **`Inter`** for English/international), bundled locally as `@font-face` TTF/WOFF2 so offline/headless renders never fall back to system fonts.

| Element | Size (`1080×1920`) | Weight | Line Height | Rules |
| :--- | :--- | :--- | :--- | :--- |
| Hero H1 | `60px` | `800` | `1.12` | Max 2 lines |
| Big KPI Number | `94px` | `800` | `1.0` | `font-variant-numeric: tabular-nums` |
| Card / Photo Title | `46px` | `800` | `1.16` | Max 2 lines |
| Chart Row Label / Value | `34px` / `36px` | `700` / `800` | `1.2` | **MUST fit on 1 line** |
| Body Description | `35px` | `500` | `1.32–1.34` | Max 2–3 lines |
| Stack Item Label / Meta | `32px` / `29px` | `700` | `1.25` | `white-space: nowrap` on meta |
| Tag / Chip / Source | `24–25px` | `600–800` | `1.2` | Uppercase pill tags; compact source footer |

### Critical Single-Line Chart Guard
Always enforce these two CSS rules on `.chart-head` and `.chart-val` (and keep labels under ~32 characters) so chart values NEVER awkwardly break onto two lines:
```css
.chart-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 16px;
}
.chart-val {
  white-space: nowrap;
  flex-shrink: 0;
  font-variant-numeric: tabular-nums;
}
```

---

## 5. Deterministic Motion Choreography (60fps Ready)

Never drive video animations with `requestAnimationFrame` or CSS `@keyframes` timers — compute every style deterministically from `localT = t - scene.start` inside `window.seek(t)` so frame-accurate tools (`seek2mp4` / Playwright) render silky, zero-jitter 60fps output:

- **Scene Fade Envelope:**
  - `inA = smoothstep(0.0, 0.42, localT)`
  - `outA = 1 - smoothstep(Math.max(0.5, dur - 0.35), dur, localT)`
  - `sceneA = inA * outA`
- **Card Entrance (Spring-like Deceleration):**
  - `enterU = easeOutCubic(clamp01(localT / 0.55))`
  - `transform: translateY(${(1 - enterU) * 44}px) scale(${0.96 + 0.04 * enterU})`
- **KPI Count-Up:** `countU = easeOutCubic(clamp01((localT - 0.20) / 1.65))`
- **Staggered Horizontal Bars:** `barU_i = easeOutCubic(clamp01((localT - 0.25 - i * 0.14) / 1.15))`
- **Staggered Stack Items:** `itemA_i = smoothstep(0.15 + i * 0.22, 0.55 + i * 0.22, localT)`
- **Photo Ken Burns Zoom:** `kbScale = 1.0 + 0.065 * clamp01(localT / dur)` on `#photoImg` inside `overflow: hidden` `.photo-viewport` (`object-fit: cover` prevents aspect distortion or black bars).

---

## 6. Visual QA Workflow (Mandatory Before Final Render)

1. Preload all local fonts (`document.fonts.ready`) and photos inside `window.ready` before frame 0.
2. Render 1fps sample frames representing every layout (Hero, KPI+Bar, Bars, Stack, Photo Card).
3. Run `scripts/qa_safezone_overlay.py` to overlay red exclusion margins (`top 200px`, `bottom 380px`, `left 60px`, `right 150px`) and inspect the contact sheet visually.
4. Verify:
   - Zero text/cards touch any red Safe Zone band.
   - Zero chart labels or values wrap awkwardly onto 2 lines.
   - Background visibly refracts through every `.glass-liquid` card.
   - Photos use `object-fit: cover` with zero black bars or stretched proportions.
