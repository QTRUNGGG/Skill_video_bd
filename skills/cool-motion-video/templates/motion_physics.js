/**
 * Nordic Cool Motion Physics Engine (Deterministic for 60fps seek2mp4 & Live Web)
 * Inspired by ColorOS 16 Parallel Spring, Samsung One UI 8 Optical Blur-Scale, and macOS Core Animation.
 */
(function (global) {
  function clamp01(x) {
    return x < 0 ? 0 : x > 1 ? 1 : x;
  }

  function seg(t, start, dur) {
    return clamp01((t - start) / Math.max(0.0001, dur));
  }

  function easeExpoOut(p) {
    p = clamp01(p);
    return p === 1 ? 1 : 1 - Math.pow(2, -10 * p);
  }

  function easeCubicInOut(p) {
    p = clamp01(p);
    return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
  }

  /**
   * Analytical under-damped / critically-damped harmonic spring solver (ColorOS / macOS).
   * Returns 0 at t<=0, approaches 1 smoothly with organic physical settle.
   */
  function spring(t, opts) {
    if (t <= 0) return 0;
    const stiffness = (opts && opts.stiffness) || 210;
    const damping = (opts && opts.damping) || 23;
    const mass = (opts && opts.mass) || 1.0;

    const w0 = Math.sqrt(stiffness / mass);
    const zeta = damping / (2 * Math.sqrt(stiffness * mass));

    if (zeta < 1) {
      const wd = w0 * Math.sqrt(1 - zeta * zeta);
      const env = Math.exp(-zeta * w0 * t);
      return 1 - env * (Math.cos(wd * t) + (zeta * w0 / wd) * Math.sin(wd * t));
    }
    const env = Math.exp(-w0 * t);
    return 1 - env * (1 + w0 * t);
  }

  /**
   * One UI 8 / macOS Optical Blur-Scale Reveal (never plain linear fade).
   */
  function applyOpticalReveal(el, p, opts) {
    if (!el) return;
    const o = opts || {};
    const maxBlur = o.blur != null ? o.blur : 14;
    const fromScale = o.scale != null ? o.scale : 0.94;
    const fromY = o.y != null ? o.y : 26;
    const e = easeExpoOut(p);
    const blur = (1 - e) * maxBlur;
    const sc = fromScale + (1 - fromScale) * e;
    const y = (1 - e) * fromY;
    el.style.opacity = clamp01(p * 1.45).toFixed(4);
    el.style.transform = `translate3d(0, ${y.toFixed(2)}px, 0) scale(${sc.toFixed(4)})`;
    el.style.filter = blur > 0.15 ? `blur(${blur.toFixed(2)}px)` : 'none';
  }

  /**
   * ColorOS 16 Parallel Spring Entrance (natural overshoot + zero stutter).
   */
  function applySpringSlide(el, tLocal, opts) {
    if (!el) return;
    const o = opts || {};
    const fromY = o.y != null ? o.y : 52;
    const fromX = o.x != null ? o.x : 0;
    const fromScale = o.scale != null ? o.scale : 0.95;
    const s = spring(tLocal, o);
    const op = clamp01(tLocal / 0.24);
    const tx = fromX * (1 - s);
    const ty = fromY * (1 - s);
    const sc = fromScale + (1 - fromScale) * s;
    el.style.opacity = op.toFixed(4);
    el.style.transform = `translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, 0) scale(${sc.toFixed(4)})`;
    el.style.filter = 'none';
  }

  /**
   * Editorial Mask Wipe (clip-path reveal from bottom, left, or right).
   */
  function applyMaskWipe(el, p, dir) {
    if (!el) return;
    const e = easeExpoOut(p);
    const pct = ((1 - e) * 100).toFixed(2);
    el.style.opacity = clamp01(p * 2.5).toFixed(4);
    if (dir === 'left') {
      el.style.clipPath = `inset(0 ${pct}% 0 0 round 12px)`;
    } else if (dir === 'right') {
      el.style.clipPath = `inset(0 0 0 ${pct}% round 12px)`;
    } else {
      el.style.clipPath = `inset(${pct}% 0 0 0)`;
      el.style.transform = `translate3d(0, ${((1 - e) * 18).toFixed(2)}px, 0)`;
    }
  }

  /**
   * Draw SVG stroke path deterministically from 0..1.
   */
  function drawSvgPath(pathEl, p) {
    if (!pathEl) return 0;
    const len = pathEl.getTotalLength();
    const e = easeExpoOut(p);
    pathEl.style.strokeDasharray = `${len}`;
    pathEl.style.strokeDashoffset = `${(len * (1 - e)).toFixed(2)}`;
    return e;
  }

  /**
   * Smooth tabular number formatter.
   */
  function formatCount(from, to, p, decimals, suffix, prefix) {
    const e = easeExpoOut(p);
    const val = from + (to - from) * e;
    const str = decimals > 0 ? val.toFixed(decimals) : Math.round(val).toString();
    return `${prefix || ''}${str}${suffix || ''}`;
  }

  /**
   * Scene cross-transition envelope (smooth optical enter & exit).
   */
  function sceneEnvelope(t, start, end, enterDur, exitDur) {
    const ed = enterDur || 0.45;
    const xd = exitDur || 0.35;
    if (t < start - 0.05 || t > end + xd) return { active: false, local: 0, alpha: 0, exit: 0 };
    const local = t - start;
    const enterP = clamp01(local / ed);
    const exitP = t > end ? clamp01((t - end) / xd) : 0;
    const alpha = clamp01(enterP * (1 - exitP));
    return { active: true, local: Math.max(0, local), alpha, enter: enterP, exit: exitP };
  }

  global.CoolMotion = {
    clamp01,
    seg,
    easeExpoOut,
    easeCubicInOut,
    spring,
    applyOpticalReveal,
    applySpringSlide,
    applyMaskWipe,
    drawSvgPath,
    formatCount,
    sceneEnvelope,
  };
})(window);
