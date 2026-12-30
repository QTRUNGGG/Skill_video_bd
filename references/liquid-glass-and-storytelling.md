# Liquid Glass 9:16 UI, Clean Editorial Cartography & Storytelling Guide (v3)

Battle-tested design & narrative rules for mobile-first 9:16 vertical map explainer videos (TikTok / Reels / YouTube Shorts).

---

## 1. True Translucent Liquid Glass (`templates/liquid_glass.css`)

- **Avoid opaque milky cards (`rgba(255,255,255,0.86)`)**: high white alpha hides the satellite map underneath and breaks the glass illusion.
- **Verified Apple-style translucent smoked-ice Liquid Glass**:
  ```css
  background: linear-gradient(
    148deg,
    rgba(255, 255, 255, 0.22) 0%,
    rgba(214, 232, 255, 0.12) 44%,
    rgba(10, 20, 38, 0.36) 100%
  );
  backdrop-filter: blur(26px) saturate(185%) brightness(0.84);
  border: 1.5px solid rgba(255, 255, 255, 0.44);
  box-shadow:
    0 24px 64px rgba(3, 10, 24, 0.44),
    inset 0 1.5px 1px rgba(255, 255, 255, 0.68),
    inset 1.5px 0 1px rgba(255, 255, 255, 0.30);
  border-radius: 34px;
  ```
- **Specular top highlight (`::before`)**: add a subtle top-left gradient sheen (`rgba(255,255,255,0.22)` fading to `0` by `52%`) so cards refract light cleanly over coastlines, cities, and rivers.
- **High-Contrast Typography**:
  - Use local `Be Vietnam Pro` (`400`–`800` weights) with crisp `#ffffff` titles/body and vivid sky/amber/emerald/coral accents (`#7dd3fc`, `#fcd34d`, `#6ee7b7`, `#fca5a5`) paired with a subtle dark text shadow (`0 2px 10px rgba(4, 10, 22, 0.62)`) so text remains effortless to read over any satellite brightness.
  - Mobile-first sizing: Hero H1 `60px`, KPI numbers `94px`, Card titles `46px`, Body descriptions `>= 34px`.
- **Zero Chapter Bars**: Do **not** pin persistent top chapter pills (`CHƯƠNG 01 • ...`) over the frame; keep the upper viewport clean and unobstructed.
- **Strict 9:16 Safe Zone (`870×1340` stage)**: Keep every card, hero title, chart, photo viewport, and map pin strictly inside:
  - `top >= 200px`
  - `bottom >= 380px`
  - `left >= 60px`
  - `right >= 150px` (clears TikTok/Reels/Shorts like/comment/share buttons)

---

## 2. Three Alternating Mobile-First Vertical Layouts

1. **Layout A (Full Map + Editorial Vectors)**: Full `1080×1920` satellite map with smooth pan/dive, Chaikin-smoothed province boundaries, clean routes, and translucent smoked-glass coordinate pins (`drawGlassPins`).
2. **Layout B (Upper Map + Lower Liquid Glass Data/Chart Card)**: Shift camera center slightly south (~`0.72°` at regional zoom) so the target territory sits cleanly in the upper window (`y = 200..850`), while the translucent `#dataCard` (`kpi_bar`, `bars`, or `stack`) anchors to the bottom of the Safe Zone.
3. **Layout C (Liquid Glass Photo Frame over Blurred Map)**:
   - Use a fast 1/4-resolution (`270×480`) offscreen blur canvas (`2.5×` faster on CPU than full-res CSS blur).
   - Fade vector overlays completely to `0` (`ovFactor = isPhoto ? (1 - sceneA) : 1.0`) so stray route lines never poke out behind the blurred backdrop.
   - Use `object-fit: cover` inside `.photo-viewport` with gentle Ken Burns zoom (`1.0 → 1.065`) — never letterbox or distort landscape photos.

---

## 3. Clean Editorial Cartography (ZERO Light Streaks / ZERO Glow)

- **Chaikin Polygon Smoothing**: Run 1 pass of closed Chaikin corner-cutting (`0.25/0.75`) on projected GADM/OSM polygons at init time so provincial borders look sleek and vector-clean instead of jagged.
- **Zero Glow / Zero Sparks / Zero Beams**:
  - Do **not** use `ctx.shadowBlur`, trailing comet sparks (`sparkRadius`), neon white inner tubes, or glowing convergence light beams (`drawConvergenceBeam`).
  - Draw provinces with `drawCleanProvince`: smooth matte translucent interior fill (`0.20–0.28` opacity) + subtle dark contrast casing (`5px`, `rgba(6,12,24,0.52)`) + crisp solid colored border (`2.8px`) + gentle centroid scale-settle (`0.985 → 1.0`).
  - For 2025 administrative mergers (`11 → 6` or ward merges): display pre-2025 thin dashed borders first, then smoothly crossfade out internal seams while filling and outlining the merged post-2025 territories cleanly.
  - Draw routes with `drawCleanRoute`: crisp dark casing + solid colored line + optional animated non-glowing dash (`lineDashOffset`) + crisp white-centered endpoint dot.

---

## 4. Engaging "Explain WHY" Storytelling & Visual Accuracy

- **Write for curious non-experts, NOT like a government report**:
  - Avoid bureaucratic listing (*"đạt 10,65%, tiếp theo là..., theo Nghị quyết..."* sentence after sentence).
  - Avoid flowery/cliché metaphors (*"cánh tay nối dài"*, *"đại bàng công nghệ"*, *"cỗ máy tăng trưởng nén chặt"*, *"vòng tuần hoàn khép kín"*).
  - Always ask and answer **WHY** with concrete everyday logic:
    - *"Vì sao Samsung đặt nhà máy ở Bắc Ninh? Đơn giản vì chạy ra sân bay Nội Bài chỉ mất nửa tiếng, cực tiện để bay hàng điện tử."*
    - *"Vì sao VinFast và LG chọn Hải Phòng? Vì cần cảng nước sâu sát cửa để chở ô tô và thiết bị nặng."*
  - Build explicit **causal bridges** between chapters (e.g., rapid urban & industrial expansion to qualify as centrally-governed cities directly creates land scarcity, gateway traffic jams, and pollution in the next chapter).
- **Strict Visual-to-Caption Consistency**:
  - Ensure every photo matches its subject authentically (e.g., sunny/golden-hour Hanoi skyline and real Hanoi traffic rather than misty generic shots or another city's street).
  - Never put a headline on a single-province photo that makes viewers confuse two provinces (e.g., do not title a Ninh Bình Tràng An photo with *"Thủ đô..."* unless clearly scoped as a multi-city corridor map).
- **Real Royalty-Free Audio**:
  - Prefer real Mixkit documentary BGM tracks (equal-power crossfaded across acts via `scripts/mix_mixkit_audio.py`) and real subtle Mixkit SFX over synthesized beeps/pads.
  - Use **Vbee HN - Thanh Long** (`hn_male_thanhlong_talk_48k-fhg`, 48 kHz) for crisp, modern explanatory storytelling (or `hn_male_phuthang_stor80dt_48k-fhg` Anh Khôi for classic historical documentaries).
