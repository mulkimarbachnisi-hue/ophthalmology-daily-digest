import json
import os
from typing import Dict, List
import markdown


def build_daily_page(
    docs_dir: str,
    date_str: str,
    headline: str,
    md_body: str,
    sentences: List[Dict],
    terms: List[Dict],
    audio_map: Dict[str, Dict[str, str]],
) -> str:
    os.makedirs(docs_dir, exist_ok=True)
    article_html = markdown.markdown(md_body, extensions=["extra", "nl2br", "sane_lists"])

    page_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>每日眼科精选 | {date_str}</title>
  <style>
    :root {{
      --bg: #f8fafc;
      --card: #ffffff;
      --border: #e2e8f0;
      --text: #0f172a;
      --muted: #64748b;
      --primary: #2563eb;
      --primary-soft: #eff6ff;
      --accent: #0f172a;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 16px;
      background: var(--bg);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
      line-height: 1.7;
    }}
    .wrap {{
      max-width: 820px;
      margin: 0 auto;
    }}
    .topbar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 14px;
      font-size: 13px;
    }}
    .topbar a {{
      color: var(--primary);
      text-decoration: none;
      font-weight: 500;
    }}
    .hero {{
      background: linear-gradient(135deg, #0f172a, #1e3a8a);
      color: #ffffff;
      padding: 20px 24px;
      border-radius: 14px;
      margin-bottom: 18px;
    }}
    .hero h1 {{
      margin: 0;
      font-size: 20px;
      line-height: 1.4;
    }}
    .hero p {{
      margin: 6px 0 0;
      font-size: 13px;
      color: #cbd5e1;
    }}
    .card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 20px 22px;
      margin-bottom: 18px;
    }}
    .controls {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      padding-bottom: 14px;
      border-bottom: 1px solid var(--border);
      margin-bottom: 14px;
    }}
    .ctrl-group {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
    }}
    .seg {{
      display: inline-flex;
      border: 1px solid var(--border);
      border-radius: 8px;
      overflow: hidden;
    }}
    .seg button {{
      border: none;
      background: transparent;
      padding: 5px 10px;
      font-size: 12px;
      cursor: pointer;
      color: var(--muted);
    }}
    .seg button.active {{
      background: var(--primary);
      color: #ffffff;
      font-weight: 600;
    }}
    .btn {{
      border: 1px solid var(--border);
      background: #ffffff;
      color: var(--text);
      padding: 5px 11px;
      border-radius: 8px;
      font-size: 12px;
      cursor: pointer;
    }}
    .btn.primary {{
      background: var(--primary);
      border-color: var(--primary);
      color: #ffffff;
      font-weight: 600;
    }}
    .btn.active {{
      background: var(--primary-soft);
      border-color: var(--primary);
      color: var(--primary);
      font-weight: 600;
    }}
    .status {{
      font-size: 12px;
      color: var(--muted);
    }}
    .sec-title {{
      font-size: 13px;
      font-weight: 600;
      color: var(--muted);
      margin: 0 0 10px;
    }}
    .sentence-btn {{
      width: 100%;
      text-align: left;
      display: flex;
      align-items: flex-start;
      gap: 10px;
      padding: 12px 14px;
      margin-bottom: 10px;
      border: 1px solid var(--border);
      border-radius: 10px;
      background: #ffffff;
      cursor: pointer;
      transition: all 0.15s ease;
    }}
    .sentence-btn:hover {{
      border-color: #93c5fd;
      background: #f8fbff;
    }}
    .sentence-btn.playing {{
      border-color: var(--primary);
      background: var(--primary-soft);
      box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.15);
    }}
    .badge {{
      flex-shrink: 0;
      background: #e2e8f0;
      color: #0f172a;
      font-size: 12px;
      font-weight: 600;
      padding: 3px 8px;
      border-radius: 6px;
      margin-top: 2px;
    }}
    .sentence-btn.playing .badge {{
      background: var(--primary);
      color: #ffffff;
    }}
    .en-text {{
      font-size: 14px;
      color: var(--text);
      display: block;
    }}
    .zh-text {{
      font-size: 13px;
      color: var(--muted);
      display: block;
      margin-top: 4px;
    }}
    .terms-wrap {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-top: 6px;
    }}
    .term-chip {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 7px 12px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: #ffffff;
      cursor: pointer;
      font-size: 13px;
      transition: all 0.15s ease;
    }}
    .term-chip:hover {{
      border-color: #93c5fd;
      background: #f8fbff;
    }}
    .term-chip.playing {{
      border-color: var(--primary);
      background: var(--primary-soft);
    }}
    .ipa {{
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 12px;
      color: var(--muted);
    }}
    .term-zh {{
      font-size: 12px;
      color: #475569;
    }}
    .article h2 {{
      font-size: 18px;
      border-bottom: 2px solid var(--border);
      padding-bottom: 6px;
      margin-top: 24px;
    }}
    .article h3 {{
      font-size: 16px;
      color: #1e40af;
      margin-top: 20px;
    }}
    .article blockquote {{
      border-left: 4px solid var(--primary);
      background: var(--primary-soft);
      margin: 12px 0;
      padding: 10px 14px;
      border-radius: 0 8px 8px 0;
    }}
    .article code {{
      background: #f1f5f9;
      padding: 2px 6px;
      border-radius: 4px;
      font-size: 13px;
    }}
    .article a {{
      color: var(--primary);
      text-decoration: none;
    }}
    .article hr {{
      border: none;
      border-top: 1px solid var(--border);
      margin: 20px 0;
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="topbar">
      <a href="index.html">← 查看往期全部归档</a>
      <span class="status" id="status">点击下方任意金句或术语即可跟读</span>
    </div>

    <div class="hero">
      <h1>👁️ {headline}</h1>
      <p>{date_str} · 眼科前沿精读与逐句英语发音跟读</p>
    </div>

    <div class="card">
      <div class="controls">
        <div class="ctrl-group">
          <div class="seg" role="group" aria-label="口音切换">
            <button type="button" class="accent-btn active" data-accent="us">US 美音</button>
            <button type="button" class="accent-btn" data-accent="uk">UK 英音</button>
          </div>
          <div class="seg" role="group" aria-label="倍速切换">
            <button type="button" class="rate-btn" data-rate="0.75">0.75x</button>
            <button type="button" class="rate-btn" data-rate="0.85">0.85x</button>
            <button type="button" class="rate-btn active" data-rate="1.0">1.0x</button>
          </div>
        </div>
        <div class="ctrl-group">
          <button type="button" id="loopBtn" class="btn">🔁 单句循环：关</button>
          <button type="button" id="playAllBtn" class="btn primary">▶ 连读全部金句</button>
          <button type="button" id="stopBtn" class="btn">⏹ 停止</button>
        </div>
      </div>

      <div class="sec-title">🎙️ 原文金句逐句精听（点击单句精准播放）</div>
      <div id="sentences"></div>

      <div class="sec-title" style="margin-top:16px;">🔊 核心眼科术语发音（点击即听 · 附 IPA 音标）</div>
      <div id="terms" class="terms-wrap"></div>
    </div>

    <div class="card article">
      {article_html}
    </div>
  </div>

  <script>
    const AUDIO_MAP = {json.dumps(audio_map, ensure_ascii=False)};
    const SENTENCES = {json.dumps(sentences, ensure_ascii=False)};
    const TERMS = {json.dumps(terms, ensure_ascii=False)};

    let accent = "us";
    let rate = 1.0;
    let loopSingle = false;
    let activeEl = null;
    let activeId = null;
    let queue = [];
    let gapTimer = null;

    const audio = new Audio();
    audio.preservesPitch = true;
    const statusEl = document.getElementById("status");

    function clearPlaying() {{
      if (activeEl) {{
        activeEl.classList.remove("playing");
        activeEl = null;
      }}
    }}

    function stopPlayback() {{
      queue = [];
      if (gapTimer) {{
        clearTimeout(gapTimer);
        gapTimer = null;
      }}
      audio.pause();
      audio.currentTime = 0;
      clearPlaying();
      activeId = null;
    }}

    function playItem(id, el, fromQueue = false) {{
      if (!fromQueue) {{
        queue = [];
        if (gapTimer) {{
          clearTimeout(gapTimer);
          gapTimer = null;
        }}
      }}
      const src = AUDIO_MAP[id] && AUDIO_MAP[id][accent];
      if (!src) {{
        statusEl.textContent = "该条目暂无音频";
        return;
      }}
      clearPlaying();
      activeEl = el;
      activeId = id;
      if (el) el.classList.add("playing");

      audio.src = src;
      audio.playbackRate = rate;
      audio.preservesPitch = true;
      audio.play().then(() => {{
        statusEl.textContent = `播放中 · ${{accent === "us" ? "美音" : "英音"}} · ${{rate}}x`;
      }}).catch(() => {{
        statusEl.textContent = "请再次点击播放";
      }});
    }}

    audio.addEventListener("ended", () => {{
      if (loopSingle && queue.length === 0 && activeId && activeEl) {{
        gapTimer = setTimeout(() => {{
          if (activeId && activeEl) playItem(activeId, activeEl, false);
        }}, 700);
        return;
      }}
      if (queue.length > 0) {{
        const next = queue.shift();
        gapTimer = setTimeout(() => playItem(next.id, next.el, true), 650);
        return;
      }}
      clearPlaying();
      activeId = null;
      statusEl.textContent = "播放完成";
    }});

    const sentencesEl = document.getElementById("sentences");
    const rowEls = [];
    SENTENCES.forEach((s) => {{
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "sentence-btn";
      btn.innerHTML = `
        <span class="badge">▶ ${{s.label || "金句"}}</span>
        <span>
          <span class="en-text">${{s.text}}</span>
          <span class="zh-text">${{s.zh || ""}}</span>
        </span>
      `;
      btn.addEventListener("click", () => playItem(s.id, btn));
      sentencesEl.appendChild(btn);
      rowEls.push(btn);
    }});

    const termsEl = document.getElementById("terms");
    TERMS.forEach((t) => {{
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = "term-chip";
      chip.innerHTML = `
        <span>🔊</span>
        <strong>${{t.text}}</strong>
        <span class="ipa">${{t.ipa || ""}}</span>
        <span class="term-zh">${{t.zh || ""}}</span>
      `;
      chip.addEventListener("click", () => playItem(t.id, chip));
      termsEl.appendChild(chip);
    }});

    document.querySelectorAll(".accent-btn").forEach((b) => {{
      b.addEventListener("click", () => {{
        accent = b.dataset.accent;
        document.querySelectorAll(".accent-btn").forEach((x) => x.classList.toggle("active", x === b));
        if (activeId && activeEl && !audio.paused) playItem(activeId, activeEl);
      }});
    }});

    document.querySelectorAll(".rate-btn").forEach((b) => {{
      b.addEventListener("click", () => {{
        rate = parseFloat(b.dataset.rate);
        audio.playbackRate = rate;
        document.querySelectorAll(".rate-btn").forEach((x) => x.classList.toggle("active", x === b));
      }});
    }});

    const loopBtn = document.getElementById("loopBtn");
    loopBtn.addEventListener("click", () => {{
      loopSingle = !loopSingle;
      loopBtn.textContent = loopSingle ? "🔁 单句循环：开" : "🔁 单句循环：关";
      loopBtn.classList.toggle("active", loopSingle);
    }});

    document.getElementById("playAllBtn").addEventListener("click", () => {{
      stopPlayback();
      queue = SENTENCES.map((s, i) => ({{ id: s.id, el: rowEls[i] }}));
      const first = queue.shift();
      if (first) playItem(first.id, first.el, true);
    }});

    document.getElementById("stopBtn").addEventListener("click", () => {{
      stopPlayback();
      statusEl.textContent = "已停止";
    }});
  </script>
</body>
</html>
"""

    page_path = os.path.join(docs_dir, f"{date_str}.html")
    with open(page_path, "w", encoding="utf-8") as f:
        f.write(page_html)
    return page_path


def update_archive_index(docs_dir: str, date_str: str, headline: str) -> None:
    archive_path = os.path.join(docs_dir, "archive.json")
    entries = []
    if os.path.exists(archive_path):
        with open(archive_path, "r", encoding="utf-8") as f:
            entries = json.load(f)

    entries = [e for e in entries if e.get("date") != date_str]
    entries.insert(0, {"date": date_str, "headline": headline, "file": f"{date_str}.html"})
    entries = entries[:180]

    with open(archive_path, "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)

    items_html = "\n".join(
        f'<a class="item" href="{e["file"]}">'
        f'<span class="date">{e["date"]}</span>'
        f'<span class="title">{e["headline"]}</span>'
        f'<span class="arrow">跟读 →</span>'
        f'</a>'
        for e in entries
    )

    index_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>每日眼科文献精读与跟读归档</title>
  <style>
    body {{
      margin: 0;
      padding: 20px 16px;
      background: #f8fafc;
      color: #0f172a;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
    }}
    .wrap {{ max-width: 760px; margin: 0 auto; }}
    .hero {{
      background: linear-gradient(135deg, #0f172a, #1e3a8a);
      color: #fff;
      padding: 22px 24px;
      border-radius: 14px;
      margin-bottom: 20px;
    }}
    .hero h1 {{ margin: 0; font-size: 20px; }}
    .hero p {{ margin: 6px 0 0; font-size: 13px; color: #cbd5e1; }}
    .item {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      background: #fff;
      border: 1px solid #e2e8f0;
      border-radius: 12px;
      padding: 14px 18px;
      margin-bottom: 10px;
      text-decoration: none;
      color: #0f172a;
    }}
    .item:hover {{ border-color: #2563eb; background: #f8fbff; }}
    .date {{
      font-family: ui-monospace, monospace;
      font-size: 13px;
      color: #2563eb;
      font-weight: 600;
      flex-shrink: 0;
    }}
    .title {{ flex: 1; font-size: 14px; font-weight: 500; }}
    .arrow {{ font-size: 13px; color: #64748b; flex-shrink: 0; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="hero">
      <h1>👁️ 每日眼科文献精选 · 逐句发音跟读归档</h1>
      <p>每天 20:30 自动更新 · PubMed 实时核验 · 支持美音/英音逐句与术语点击发音</p>
    </div>
    {items_html}
  </div>
</body>
</html>
"""
    with open(os.path.join(docs_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(index_html)
