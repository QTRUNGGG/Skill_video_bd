---
name: cinematic-blur-backdrop
description: Implement fast 60fps cinematic Gaussian background blur, animated depth-of-field rack-focus transitions, dual-layer blur separation (offscreen canvas blur vs foreground backdrop-filter), anti-halo edge cropping, and vignette framing for HTML5/Canvas/CSS videos and UIs. Completely topic-agnostic and decoupled from map or card styling; pair optionally with liquid-glass-presentation or satellite-map-video.
---

# Cinematic Background Blur & Depth-of-Field Layering

Produce silky, optical-grade background blur and rack-focus transitions in HTML5 Canvas, CSS, and 60fps headless video renders (`seek2mp4` / Playwright / Remotion) without tanking frame rates or introducing edge halos.

> **Scope & Modularity:** This skill governs **only** background depth blur, optical rack-focus transitions, overlay fadeout coordination, and edge vignetting. It is 100% independent of your visual subject (video, photo, abstract canvas, WebGL, or map) and foreground UI cards.
> - Need Apple-style translucent cards on top of blurred or sharp backdrops? Pair with **`liquid-glass-presentation`**.
> - Need satellite tile zoom or vector cartography as the source layer? Pair with **`satellite-map-video`**.

---

## Bundled Templates

Fetch these ready-to-use files via `get_skill_resources`:
- `templates/blur-backdrop.js` — Drop-in `CinematicBlurEngine` class implementing the 1/4-res offscreen Gaussian blur buffer and deterministic rack-focus transitions.
- `templates/blur-layers.css` — Reusable CSS layer helpers (`.cinematic-vignette`, edge-safe `.blur-bg-media`, and 3 `backdrop-filter` intensity presets).

---

## 1. The 3-Layer Depth Architecture (Why Order Matters)

Never stack raw CSS blur arbitrarily on top of everything. Separate depth into **3 distinct optical planes**:

```text
Layer 3 (Foreground UI)     : Crisp cards / text with local backdrop-filter (z-index: 20)
Layer 2 (Atmospheric Frame) : Subtle radial + top/bottom edge vignette (z-index: 10)
Layer 1 (Scene Backdrop)    : Sharp background OR blurred rack-focus buffer (z-index: 0)
  └─ Sub-layer 1B (Optional): Background vector/annotation overlay whose opacity fades
                              inversely with blur: ovFactor = 1 - focusAlpha
```

### Critical Rule: Inverse Overlay Fadeout (`ovFactor`)
When your background transitions into a blurred rack-focus state (e.g., to spotlight a centered photo card or quote), **any sharp lines, annotations, or callouts drawn on Layer 1B MUST fade out proportionally**:
```js
const ovFactor = isBlurredScene ? (1 - focusAlpha) : 1.0;
```
Leaving unblurred annotations on top of a blurred background breaks depth realism and creates distracting visual clutter behind foreground cards.

---

## 2. Fast 60fps Offscreen Canvas Blur (4×–6× Faster Than Full-Res CSS Blur)

Applying CSS `filter: blur(22px)` to a full `1080×1920` or `1920×1080` animated canvas in headless Chromium forces a huge per-pixel software convolution on every frame, dropping render speed dramatically.

### The 1/4-Resolution Offscreen Buffer Technique
Downscale the rendered background to **1/4 width × 1/4 height** (`270×480` for `1080×1920`, or `480×270` for `1920×1080`), apply a compact Gaussian blur (`4.5px` at 1/4 scale ≈ `18px` smooth optical bokeh at full scale) with gentle luminance/saturation grading, then composite back with `globalAlpha = focusAlpha`:

```js
// One-time setup (1/4 resolution offscreen buffer)
const blurCanvas = document.createElement('canvas');
blurCanvas.width = Math.round(W / 4);   // 270 for 1080p vertical
blurCanvas.height = Math.round(H / 4);  // 480 for 1080p vertical
const blurCtx = blurCanvas.getContext('2d', { alpha: false });
blurCtx.imageSmoothingEnabled = true;

// Inside deterministic window.seek(t)
if (focusAlpha > 0.02) {
  const radius = (4.5 * focusAlpha).toFixed(2);
  blurCtx.filter = `blur(${radius}px) brightness(0.84) saturate(1.18)`;
  blurCtx.drawImage(sourceCanvas, 0, 0, blurCanvas.width, blurCanvas.height);
  blurCtx.filter = 'none';

  targetCtx.save();
  targetCtx.globalAlpha = focusAlpha;
  targetCtx.drawImage(blurCanvas, 0, 0, W, H);
  targetCtx.restore();
}
```

### Why These Exact Optical Parameters Work
- **`blur(4.5px)` at 1/4 scale**: Produces smooth, creamy cinema bokeh with zero banding and 4×–6× faster software Chromium rendering.
- **`brightness(0.84)`**: Gently lowers background luminance by `16%` during rack-focus so foreground white typography and photos pop immediately without looking muddy or artificially blacked out.
- **`saturate(1.18)`**: Compensates for the color washout caused by Gaussian blur so background hues stay rich and filmic through frosted glass.

---

## 3. Smooth Animated Rack-Focus Envelopes

Never snap blur hard ON/OFF between cuts. Drive `focusAlpha` with a deterministic `smoothstep` envelope synced to `localT`:

```js
const inA  = smoothstep(0.0, 0.42, localT);
const outA = 1 - smoothstep(Math.max(0.5, dur - 0.35), dur, localT);
const focusAlpha = isBlurScene ? (inA * outA) : 0;
```

- **Rack-In (`0.42s`)**: Background melts smoothly out of focus as the foreground spotlight card enters.
- **Rack-Out (`0.35s`)**: Background pulls smoothly back to crisp focus right before the next scene cuts in.
- **Adjacent Blurred Scenes**: If scene `N` and scene `N+1` are BOTH blurred spotlight scenes, keep `focusAlpha = 1.0` across the cut boundary so the background doesn't awkwardly flash sharp for 0.3s between two consecutive cards!

---

## 4. CSS-Only Media Blur (When Background Is `<video>` or `<img>`)

When blurring a DOM `<video>` or `<img>` directly in CSS (instead of `<canvas>`), Gaussian blur pulls transparent pixels inward from the edges, leaving ugly dark/white edge halos.

### Mandatory Anti-Halo Crop Pattern
Always wrap the blurred media inside an `overflow: hidden` container and scale it up by `1.06–1.08`:
```css
.blur-bg-wrapper {
  position: absolute;
  inset: 0;
  overflow: hidden;
  z-index: 0;
}
.blur-bg-media {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transform: scale(1.07); /* eliminates transparent edge bleed */
  filter: blur(20px) brightness(0.84) saturate(1.18);
  will-change: filter, transform;
}
```

---

## 5. Edge Vignette & Focal Framing

Place a lightweight CSS `.cinematic-vignette` (`pointer-events: none`) above the background layer and below `#safeStage`:
- Darkens only the extreme outer edges (`radial-gradient` starting at `50%` transparent -> `0.42` at corners) plus soft top/bottom linear fades (`0.42` top, `0.50` bottom).
- Guides the viewer's eye toward the center subject and gives top/bottom UI margins natural visual grounding without dimming the mid-frame.

---

## 6. Choosing `backdrop-filter` Presets (Localized Glass vs Full Backdrop)

Keep **full-scene blur** (`CinematicBlurEngine` / `.blur-bg-media`) strictly separate from **localized element refraction** (`backdrop-filter`):

| Preset Class | `backdrop-filter` Recipe | Best Use Case |
| :--- | :--- | :--- |
| `.frosted-subtle` | `blur(14px) saturate(160%) brightness(0.92)` | Small pills, badges, floating photo chips |
| `.frosted-medium` | `blur(24px) saturate(180%) brightness(0.86)` | Standard Liquid Glass cards over sharp backgrounds |
| `.frosted-deep` | `blur(32px) saturate(195%) brightness(0.78)` | Dense tables or charts over high-contrast busy video |

> **Performance Tip:** When a card with `backdrop-filter` sits over an already-blurred Layer 1 backdrop, both layers compose cleanly in Chromium — keep card `border-radius` + `overflow: hidden` clean and avoid animating `backdrop-filter` radius per frame on DOM nodes (animate `opacity` and `transform` instead!).

---

## 7. Using Cinematic Blur on Real Video Footage (`<video>` & FFmpeg MP4)

Yes — this blur architecture works identically on **real recorded `.mp4` footage**, not just `<canvas>` graphics:

### Mode A: Real `<video>` Inside HTML5 / `seek2mp4` / Remotion
1. **Canvas Engine (`CinematicBlurEngine`)**: Pass a loaded `<video>` element directly as `sourceEl` into `blurEngine.applyRackFocus(ctx, videoEl, focusAlpha)` after seeking `videoEl.currentTime = t` (wait for `seeked` event inside `window.seek(t)`). You get exact 1/4-res fast bokeh + smooth animated rack-focus at 60fps.
2. **CSS `<video>` Backdrop**: Wrap `<video class="blur-bg-media">` inside `.blur-bg-wrapper` (`overflow: hidden` + `scale(1.07)` anti-halo crop). Works seamlessly with `liquid-glass-presentation` cards floating on top.

### Mode B: Direct Fast Blur on Any `.mp4` File via FFmpeg (No Browser Needed)
Replicate the exact **1/4-res optical bokeh + brightness/saturation grade** directly on an existing `.mp4` file at blistering speed:

```bash
# Full-clip cinematic bokeh backdrop (1/4-res fast Gaussian blur + optical grade)
ffmpeg -y -i input.mp4 \
  -vf "scale=iw/4:ih/4,gblur=sigma=4.5,scale=iw*4:ih*4:flags=bicubic,eq=brightness=-0.06:saturation=1.18" \
  -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a copy output_blurred.mp4
```

### Mode C: Timed Rack-Focus Window Inside an Existing `.mp4` (FFmpeg)
Keep footage crisp outside `[t1, t2]` and smoothly rack-focus to bokeh during `[t1, t2]` (e.g., `5s` to `12s` with `0.45s` optical fade in/out):

```bash
ffmpeg -y -i input.mp4 -filter_complex "
  [0:v]split=2[sharp][src];
  [src]scale=iw/4:ih/4,gblur=sigma=4.5,scale=iw*4:ih*4:flags=bicubic,eq=brightness=-0.06:saturation=1.18,format=yuva420p,
  geq=lum='p(X,Y)':cb='p(X,Y)':cr='p(X,Y)':a='255*if(lt(T,5.0),0,if(lt(T,5.45),(T-5.0)/0.45,if(lt(T,11.55),1,if(lt(T,12.0),(12.0-T)/0.45,0))))'[bokeh];
  [sharp][bokeh]overlay=0:0:shortest=1[vout]
" -map "[vout]" -map 0:a? -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a copy output_rackfocus.mp4
```

