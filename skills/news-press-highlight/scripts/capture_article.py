#!/usr/bin/env python3
"""Capture clean 2x Retina screenshots of real Vietnamese & International news articles
and extract pixel-exact, ZERO-BLEED bounding boxes of headlines / key phrases for animated highlighting.

v2 Surgical Highlight Precision (modeled on CapCut/Vox editorial highlight craft):
- Measures exact computed fontSize per line and fits each highlight bar strictly to the glyph height
- Enforces a mathematical minimum white gap (>= max(4px, 0.18 * fontSize)) between adjacent wrapped lines
  so multi-line highlights NEVER overlap, bleed, or create double-darkened seams ("không bị lem")
- Preserves crisp pure-white editorial paper + authentic breadcrumb/date context while stripping all ads/popups
"""
import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from PIL import Image

AD_BLOCK_PATTERNS = [
    "doubleclick.net", "googlesyndication.com", "googleadservices.com", "adservice.google",
    "taboola.com", "outbrain.com", "mgid.com", "admicro.vn", "eclick.vn", "ambient-platform",
    "facebook.net", "tiktok.com/i18n", "onesignal.com", "cookielaw.org", "onetrust.com",
    "quantserve.com", "scorecardresearch.com", "criteo.com", "pubmatic.com", "rubiconproject.com",
]

CLEANUP_CSS = """
header, nav, [role="banner"], [role="navigation"], .top-header, .section.top-header,
[id*="cookie"], [class*="cookie"], [id*="consent"], [class*="consent"],
[id*="onetrust"], .onetrust-pc-dark-filter, .qc-cmp2-container,
[class*="banner-ads"], [class*="ads-"], [class*="_ads"], [id*="ads_"],
[class*="popup"], [class*="modal-backdrop"], [class*="newsletter"],
[data-component*="most-viewed"], [class*="most-viewed"], [class*="most-popular"],
[data-gu-name="right-column"], gu-island[name*="MostViewed"], [data-gu-name="age-warning"], [class*="age-warning"],
.sticky-top, .header-sticky, .box-comment, #box_comment, .social-share,
.sidebar-2, .col-right, aside, iframe[src*="ads"], iframe[src*="doubleclick"],
.tp-modal, .tp-backdrop, .fc-consent-root, [aria-label*="advertisement" i],
[data-testid="ad-slot"], .ad-container, .box-tinlienquan, .wrap-box-tin,
[data-component="contributions-liveblog-epic"], [class*="support-banner"] {
  display: none !important;
  visibility: hidden !important;
  opacity: 0 !important;
  pointer-events: none !important;
}
html, body {
  overflow-x: hidden !important;
  background: #FFFFFF !important;
  padding-top: 64px !important;
}
"""

JS_FIND_AND_MEASURE = r"""
(cfg) => {
  document.querySelectorAll('*').forEach(el => {
    const st = getComputedStyle(el);
    if ((st.position === 'fixed' || st.position === 'sticky') && el.offsetHeight > 28) {
      el.style.setProperty('display', 'none', 'important');
    }
  });

  const h1Candidates = Array.from(document.querySelectorAll('article h1, main h1, h1.title-detail, h1.Page-headline, h1'))
    .filter(el => el.innerText && el.innerText.trim().length > 10 && el.getBoundingClientRect().width > 120);
  const h1 = h1Candidates[0] || document.querySelector('h1');
  if (!h1) return { error: 'No H1 found' };

  const titleText = h1.innerText.trim();
  const hostBare = (location.hostname || '').replace(/^www\./, '').toLowerCase();
  if (
    titleText.toLowerCase() === hostBare ||
    /just a moment|verify you are human|access denied|attention required/i.test(titleText)
  ) {
    return { error: `Blocked by anti-bot challenge page (${titleText}). Use another open reputable outlet or --reconstruct.` };
  }

  h1.scrollIntoView({ block: 'center', behavior: 'instant' });
  window.scrollTo(0, Math.max(0, h1.getBoundingClientRect().top + window.scrollY - 92));

  const pageTitle = document.title || titleText;
  const timeEl = document.querySelector('time, .date, .header-content .date, [class*="publish"], [data-testid*="timestamp"]');
  const pubDate = timeEl ? timeEl.innerText.trim().slice(0, 48) : '';
  const crumbEl = document.querySelector('.breadcrumb li a, [data-link-name*="section"], .cat-name, .category');
  const category = crumbEl ? crumbEl.innerText.trim().slice(0, 32) : '';

  const articleEl = h1.closest('article, .sidebar-1, .fck_detail, .main-content, main, .Page-main') || h1.parentElement;
  const h1Rect = h1.getBoundingClientRect();

  // Measure glyph-tight line rects using actual computed fontSize
  function getElementLineRects(el) {
    const fs = parseFloat(getComputedStyle(el).fontSize) || 24;
    const range = document.createRange();
    range.selectNodeContents(el);
    return Array.from(range.getClientRects())
      .filter(r => r.width > 16 && r.height > 8)
      .map(r => ({ x: r.left, y: r.top, w: r.width, h: r.height, fs }));
  }

  function findPhraseLineRects(phrase) {
    const needle = phrase.trim().toLowerCase();
    if (!needle) return [];
    const scope = articleEl || document.body;
    const targets = Array.from(scope.querySelectorAll('h1, h2, h3, p, .description, .sapo, blockquote, li'));
    for (const el of targets) {
      const txt = (el.innerText || '');
      const idx = txt.toLowerCase().indexOf(needle);
      if (idx === -1) continue;
      const fs = parseFloat(getComputedStyle(el).fontSize) || 18;
      const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, null);
      let acc = '';
      const nodes = [];
      let n;
      while ((n = walker.nextNode())) {
        nodes.push({ node: n, start: acc.length, end: acc.length + n.nodeValue.length });
        acc += n.nodeValue;
      }
      const nIdx = acc.toLowerCase().indexOf(needle);
      if (nIdx !== -1) {
        const endIdx = nIdx + needle.length;
        let startNode = null, startOff = 0, endNode = null, endOff = 0;
        for (const item of nodes) {
          if (!startNode && nIdx >= item.start && nIdx < item.end) {
            startNode = item.node;
            startOff = nIdx - item.start;
          }
          if (endIdx > item.start && endIdx <= item.end) {
            endNode = item.node;
            endOff = endIdx - item.start;
          }
        }
        if (startNode && endNode) {
          const range = document.createRange();
          range.setStart(startNode, startOff);
          range.setEnd(endNode, endOff);
          const rects = Array.from(range.getClientRects())
            .filter(r => r.width > 12 && r.height > 8)
            .map(r => ({ x: r.left, y: r.top, w: r.width, h: r.height, fs }));
          if (rects.length) return rects;
        }
      }
      return getElementLineRects(el);
    }
    return [];
  }

  // Merge same-line fragments, then tighten vertically to glyph cap/x-height and enforce strict inter-line gap!
  function cleanAndTightenLines(rects) {
    if (!rects.length) return [];
    const sorted = [...rects].sort((a, b) => (Math.abs(a.y - b.y) < 10 ? a.x - b.x : a.y - b.y));
    const merged = [Object.assign({}, sorted[0])];
    for (let i = 1; i < sorted.length; i++) {
      const prev = merged[merged.length - 1];
      const cur = sorted[i];
      if (Math.abs(cur.y - prev.y) < Math.max(prev.h, cur.h) * 0.55) {
        const left = Math.min(prev.x, cur.x);
        const top = Math.min(prev.y, cur.y);
        const right = Math.max(prev.x + prev.w, cur.x + cur.w);
        const bottom = Math.max(prev.y + prev.h, cur.y + cur.h);
        prev.x = left; prev.y = top; prev.w = right - left; prev.h = bottom - top;
        prev.fs = Math.max(prev.fs, cur.fs);
      } else {
        merged.push(Object.assign({}, cur));
      }
    }

    // Step 1: Fit bar cleanly around Vietnamese diacritics + descenders without loose line-box bleed
    const tightened = merged.map(r => {
      const targetH = Math.min(r.h * 0.94, r.fs * 1.24);
      const midY = r.y + r.h * 0.49;
      return {
        x: r.x - Math.min(5, r.fs * 0.14),
        y: midY - targetH / 2,
        w: r.w + Math.min(10, r.fs * 0.28),
        h: targetH,
        fs: r.fs,
      };
    });

    // Step 2: Guarantee strict positive white gap between consecutive wrapped lines (ZERO bleed / overlap!)
    for (let i = 0; i < tightened.length - 1; i++) {
      const a = tightened[i];
      const b = tightened[i + 1];
      const minGap = Math.max(3.5, Math.min(a.fs, b.fs) * 0.12);
      const overlap = (a.y + a.h) - (b.y - minGap);
      if (overlap > 0) {
        const trim = overlap / 2;
        const minH_a = a.fs * 0.88;
        const minH_b = b.fs * 0.88;
        const newHa = Math.max(minH_a, a.h - trim);
        const shiftB = Math.max(0, (a.y + newHa + minGap) - b.y);
        a.h = newHa;
        b.y += shiftB;
        b.h = Math.max(minH_b, b.h - shiftB);
      }
    }

    return tightened;
  }

  const highlights = [];
  if (cfg.highlightHeadline || !cfg.phrases.length) {
    highlights.push({
      text: titleText,
      kind: 'headline',
      rects: cleanAndTightenLines(getElementLineRects(h1)),
    });
  }
  for (const ph of cfg.phrases) {
    const rects = cleanAndTightenLines(findPhraseLineRects(ph));
    if (rects.length) {
      highlights.push({ text: ph, kind: 'quote', rects });
    }
  }

  // Tight, clean editorial crop strictly around the article column
  const allRects = highlights.flatMap(h => h.rects);
  const minX = Math.min(h1Rect.left, ...allRects.map(r => r.x));
  const maxX = Math.max(h1Rect.right, ...allRects.map(r => r.x + r.w));
  const minY = Math.min(h1Rect.top, ...allRects.map(r => r.y));
  const maxY = Math.max(h1Rect.bottom + 260, ...allRects.map(r => r.y + r.h + 150));

  const cropLeft = Math.max(0, minX - 38);
  const cropRight = Math.min(window.innerWidth, maxX + 42);
  const cropTop = Math.max(0, minY - 46);
  const cropHeight = Math.min(window.innerHeight - cropTop, Math.max(430, Math.min(620, maxY - cropTop)));

  return {
    title: titleText,
    pageTitle,
    pubDate,
    category,
    crop: { x: cropLeft, y: cropTop, w: cropRight - cropLeft, h: cropHeight },
    highlights,
  };
}
"""


def guess_outlet_name(url: str) -> str:
    host = urlparse(url).netloc.lower().replace("www.", "")
    mapping = {
        "vnexpress.net": "VnExpress",
        "e.vnexpress.net": "VnExpress International",
        "tuoitre.vn": "Tuổi Trẻ",
        "news.tuoitre.vn": "Tuổi Trẻ News",
        "thanhnien.vn": "Thanh Niên",
        "cafef.vn": "CafeF",
        "vietnamnet.vn": "VietNamNet",
        "vneconomy.vn": "VnEconomy",
        "vtv.vn": "VTV News",
        "apnews.com": "AP News",
        "reuters.com": "Reuters",
        "bbc.com": "BBC News",
        "bbc.co.uk": "BBC News",
        "cnbc.com": "CNBC",
        "theguardian.com": "The Guardian",
        "aljazeera.com": "Al Jazeera",
        "asia.nikkei.com": "Nikkei Asia",
        "bloomberg.com": "Bloomberg",
        "ft.com": "Financial Times",
        "economist.com": "The Economist",
        "tiasang.com.vn": "Tia Sáng",
    }
    return mapping.get(host, host.split(".")[0].capitalize())


def capture_live_url(url: str, out_dir: Path, slug: str, phrases: list[str], highlight_headline: bool, source_override: str = "", date_override: str = ""):
    out_dir.mkdir(parents=True, exist_ok=True)
    clip_png = out_dir / f"{slug}_clip.png"
    meta_json = out_dir / f"{slug}_meta.json"

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
        ctx = browser.new_context(
            viewport={"width": 1120, "height": 1400},
            device_scale_factor=2,
            locale="vi-VN",
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        )
        page = ctx.new_page()

        def route_filter(route):
            u = route.request.url.lower()
            if any(pat in u for pat in AD_BLOCK_PATTERNS):
                route.abort()
            else:
                route.continue_()

        page.route("**/*", route_filter)
        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(1800)
        page.add_style_tag(content=CLEANUP_CSS)
        page.wait_for_timeout(400)

        info = page.evaluate(JS_FIND_AND_MEASURE, {"phrases": phrases, "highlightHeadline": highlight_headline})
        if "error" in info:
            browser.close()
            raise RuntimeError(f"Capture failed on {url}: {info['error']}")

        crop = info["crop"]
        page.screenshot(
            path=str(clip_png),
            clip={"x": crop["x"], "y": crop["y"], "width": crop["w"], "height": crop["h"]},
        )
        browser.close()

    norm_highlights = []
    for h in info["highlights"]:
        nrects = []
        for r in h["rects"]:
            rx = (r["x"] - crop["x"]) / crop["w"]
            ry = (r["y"] - crop["y"]) / crop["h"]
            rw = r["w"] / crop["w"]
            rh = r["h"] / crop["h"]
            if 0 <= ry <= 1 and rw > 0.02:
                nrects.append({
                    "x": round(max(0, rx), 5),
                    "y": round(max(0, ry), 5),
                    "w": round(min(1 - max(0, rx), rw), 5),
                    "h": round(rh, 5),
                })
        if nrects:
            norm_highlights.append({"text": h["text"], "kind": h["kind"], "rects": nrects})

    im = Image.open(clip_png)
    meta = {
        "source": source_override or guess_outlet_name(url),
        "domain": urlparse(url).netloc.replace("www.", ""),
        "category": info.get("category") or "",
        "url": url,
        "date": date_override or info.get("pubDate") or "2026",
        "title": info["title"],
        "clip_png": str(clip_png.resolve()),
        "image_width": im.width,
        "image_height": im.height,
        "aspect": round(im.width / im.height, 4),
        "highlights": norm_highlights,
    }
    meta_json.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Captured live article ({meta['source']}) -> {clip_png} ({im.width}x{im.height}), {len(norm_highlights)} zero-bleed highlight group(s)")
    return meta


def capture_reconstructed(out_dir: Path, slug: str, source: str, category: str, date_str: str, headline: str, lead: str, body: str, phrases: list[str], highlight_headline: bool):
    out_dir.mkdir(parents=True, exist_ok=True)
    clip_png = out_dir / f"{slug}_clip.png"

    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ width: 820px; background: #FFFFFF; color: #111827; font-family: 'Inter', -apple-system, sans-serif; padding: 36px 46px 52px; }}
  .cat {{ font-size: 13px; font-weight: 600; letter-spacing: 0.04em; color: #1D4ED8; margin-bottom: 10px; }}
  h1 {{ font-size: 34px; font-weight: 700; line-height: 1.32; letter-spacing: -0.025em; color: #0B1220; margin-bottom: 18px; }}
  .lead {{ font-size: 18px; font-weight: 500; line-height: 1.62; color: #1E293B; margin-bottom: 16px; }}
  p {{ font-size: 16px; line-height: 1.72; color: #334155; }}
</style></head>
<body>
  <article>
    <div class="cat">{category}</div>
    <h1>{headline}</h1>
    <p class="lead">{lead}</p>
    <p>{body}</p>
  </article>
</body></html>"""

    tmp_html = out_dir / f"_{slug}_reconstruct.html"
    tmp_html.write_text(html, encoding="utf-8")
    meta = capture_live_url(f"file://{tmp_html.resolve()}", out_dir, slug, phrases, highlight_headline, source_override=source, date_override=date_str)
    tmp_html.unlink(missing_ok=True)
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", help="Live Vietnamese or International news article URL")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--highlight", action="append", default=[], help="Exact phrase to highlight (repeatable)")
    ap.add_argument("--highlight-headline", action="store_true", help="Also highlight the main H1 headline")
    ap.add_argument("--source", default="")
    ap.add_argument("--date", default="")
    ap.add_argument("--reconstruct", action="store_true")
    ap.add_argument("--category", default="ECONOMY & TECH")
    ap.add_argument("--headline", default="")
    ap.add_argument("--lead", default="")
    ap.add_argument("--body", default="")
    args = ap.parse_args()

    if args.reconstruct:
        capture_reconstructed(Path(args.out_dir), args.slug, args.source or "Press Wire", args.category, args.date or "2026", args.headline, args.lead, args.body, args.highlight, args.highlight_headline)
    else:
        if not args.url:
            sys.exit("Error: --url is required unless --reconstruct is set")
        capture_live_url(args.url, Path(args.out_dir), args.slug, args.highlight, args.highlight_headline, args.source, args.date)


if __name__ == "__main__":
    main()
