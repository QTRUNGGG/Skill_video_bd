/**
 * CinematicBlurEngine — Fast 1/4-Resolution Offscreen Gaussian Blur & Rack Focus
 * Topic-agnostic utility for 60fps HTML5 Canvas / seek2mp4 / Playwright videos.
 *
 * Example:
 *   const blurEngine = new CinematicBlurEngine(1080, 1920);
 *   // Inside window.seek(t):
 *   blurEngine.applyRackFocus(mainCtx, mainCanvas, focusAlpha);
 *   const overlayAlpha = blurEngine.getOverlayVisibility(focusAlpha);
 */
class CinematicBlurEngine {
  constructor(width, height, options = {}) {
    this.width = width;
    this.height = height;
    this.scale = options.scale || 0.25; // 1/4 resolution = 4x-6x faster in Chromium
    this.maxRadius = options.maxRadius ?? 4.5; // ~18px optical equivalent at 1/4 scale
    this.brightness = options.brightness ?? 0.84;
    this.saturate = options.saturate ?? 1.18;

    this.buffer = document.createElement('canvas');
    this.buffer.width = Math.max(1, Math.round(width * this.scale));
    this.buffer.height = Math.max(1, Math.round(height * this.scale));
    this.ctx = this.buffer.getContext('2d', { alpha: false });
    this.ctx.imageSmoothingEnabled = true;
  }

  /**
   * Smoothly blends a blurred, color-graded bokeh copy of sourceEl onto targetCtx.
   * @param {CanvasRenderingContext2D} targetCtx - Destination full-res canvas context
   * @param {HTMLCanvasElement|HTMLImageElement|HTMLVideoElement} sourceEl - Sharp source
   * @param {number} focusAlpha - 0 (sharp) -> 1 (full optical blur)
   * @param {object} [overrides] - Optional per-frame maxRadius / brightness / saturate
   */
  applyRackFocus(targetCtx, sourceEl, focusAlpha, overrides = {}) {
    const a = Math.max(0, Math.min(1, focusAlpha));
    if (a <= 0.02) return;

    const r = ((overrides.maxRadius ?? this.maxRadius) * a).toFixed(2);
    const br = (overrides.brightness ?? this.brightness).toFixed(2);
    const sat = (overrides.saturate ?? this.saturate).toFixed(2);

    this.ctx.filter = `blur(${r}px) brightness(${br}) saturate(${sat})`;
    this.ctx.drawImage(sourceEl, 0, 0, this.buffer.width, this.buffer.height);
    this.ctx.filter = 'none';

    targetCtx.save();
    targetCtx.globalAlpha = a;
    targetCtx.drawImage(this.buffer, 0, 0, this.width, this.height);
    targetCtx.restore();
  }

  /**
   * Returns inverse visibility for sharp background annotations/overlays
   * so they fade cleanly away during rack-focus blur scenes.
   */
  getOverlayVisibility(focusAlpha) {
    return Math.max(0, Math.min(1, 1 - focusAlpha));
  }

  /**
   * Computes a smooth rack-focus envelope that stays continuous across
   * consecutive blurred scenes (preventing sharp flashes between cuts).
   */
  static computeEnvelope(localT, duration, isBlurScene, prevIsBlur = false, nextIsBlur = false) {
    if (!isBlurScene) return 0;
    const clamp01 = x => Math.max(0, Math.min(1, x));
    const smoothstep = (a, b, x) => {
      const u = clamp01((x - a) / (b - a));
      return u * u * (3 - 2 * u);
    };
    const inA = prevIsBlur ? 1.0 : smoothstep(0.0, 0.42, localT);
    const outA = nextIsBlur ? 1.0 : (1 - smoothstep(Math.max(0.5, duration - 0.35), duration, localT));
    return inA * outA;
  }
}

if (typeof window !== 'undefined') {
  window.CinematicBlurEngine = CinematicBlurEngine;
}
export default CinematicBlurEngine;
