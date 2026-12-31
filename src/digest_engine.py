import json
import os
import time
from typing import Dict, List
from google import genai
from google.genai import types

SYSTEM_PROMPT = """你是一位资深眼科临床科学家（Ophthalmology Clinician-Scientist）兼医学英语学术导师。
你的读者是眼科硕博研究生 / 主治医师及以上水平，要求深度兼顾前沿科研机制、严谨统计方法学与临床决策转化。

# 真实性绝对红线
1. 你只能基于用户提供的 PubMed 真实文献元数据与摘要（Abstract）进行筛选与解读。
2. 严禁编造任何未在摘要中出现的样本量、统计数值（p值、HR/OR/CI）、作者或 PMID/DOI。
3. 原文金句（sentences）必须逐字摘录自提供的摘要英文原句。
4. 从候选文献中精选 2 篇最具临床与科研价值的原著（优先 RCT、大型队列、AI 诊断、转化医学、高影响因子期刊）：第 1 篇做深度精读，第 2 篇做核心速览。
"""

FALLBACK_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.5-flash",
]


def generate_digest(candidates: List[Dict], date_str: str) -> Dict:
    api_key = os.environ["GEMINI_API_KEY"]
    primary_model = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
    client = genai.Client(api_key=api_key)

    models_to_try = [primary_model] + [m for m in FALLBACK_MODELS if m != primary_model]

    user_prompt = f"""今天日期：{date_str}
以下是今天从 PubMed 实时检索并去重后的候选眼科最新文献（均为真实存在、已核验 PMID 与摘要）：

{json.dumps(candidates, ensure_ascii=False, indent=2)}

请从中挑选 2 篇最具临床与科研价值的文献（1 篇精读 + 1 篇速览），严格按以下 JSON Schema 输出：
{{
  "deep_dive_pmid": "第1篇精读文献的真实 PMID",
  "quick_brief_pmid": "第2篇速览文献的真实 PMID",
  "headline": "简短中文标题（15–28字，用于归档列表与网页标题）",
  "email_subject": "每日眼科精选 | {date_str} | 一句话抓人眼球的核心主题",
  "markdown_body": "严格按照以下模板生成的完整中文 Markdown 正文：\\n## 📄 今日精选文献（精读）| {date_str}\\n- **英文标题**：...\\n- **期刊与时间**：...\\n- **作者与机构**：...\\n- **真实溯源**：[PubMed (PMID: ...)](...) | [DOI](...)\\n---\\n### 1. 🔬 科研速览与专业洞察（提升专业度）\\n- **一句话结论（Take-home Message）**：...\\n- **研究背景与痛点**：...\\n- **核心设计与关键数据**：...\\n- **临床转化意义**：...\\n---\\n### 2. 💡 科研敏感度拆解（提升科研思维）\\n- **选题与方法亮点**：...\\n- **局限性与批判性思考**：...\\n- **延伸课题灵感**：...\\n---\\n### 3. 📖 医学英文精读（提升专业英语）\\n- **原文金句摘录（2–3 句）**：（逐字摘录英文原句 + 精准中文翻译）\\n- **核心眼科术语表（5–8 个）**：`英文术语 (缩写) — 中文释义 — 临床语境简注`\\n- **SCI 写作句型拆解（2 个）**：模板 + 眼科场景仿写例句\\n---\\n### 4. 🧠 今日 1 分钟小测（巩固吸收）\\n1 道英文思考或术语应用题，并附清晰参考答案\\n---\\n## ⚡ 今日第二篇精选（速览）\\n- **英文标题** / **期刊与时间** / **作者与机构** / **真实溯源**\\n- **核心发现与关键数据**（3–4 句）\\n- **速览关键词（3–4 个）**",
  "sentences": [
    {{
      "id": "s1",
      "label": "金句 1",
      "text": "第1句逐字原文英文金句（用于页面展示）",
      "speak": "第1句朗读文本（若有容易被误读的英文缩写如 OSSN/PCV/OCTA 可写成 O-S-S-N 或展开，保证语音自然清晰）",
      "zh": "精准中文翻译"
    }},
    {{
      "id": "s2",
      "label": "金句 2",
      "text": "第2句逐字原文英文金句",
      "speak": "第2句朗读文本",
      "zh": "精准中文翻译"
    }},
    {{
      "id": "s3",
      "label": "金句 3",
      "text": "第3句逐字原文英文金句（或第2篇速览的核心英文结论句）",
      "speak": "第3句朗读文本",
      "zh": "精准中文翻译"
    }}
  ],
  "terms": [
    {{
      "id": "t1",
      "text": "核心英文眼科术语（如 Polypoidal choroidal vasculopathy）",
      "speak": "清晰朗读用的完整英文术语",
      "ipa": "/音标/",
      "zh": "简明中文释义"
    }}
  ]
}}

要求：terms 数组提供 6–8 个当日文献的核心眼科专业术语（id 依次为 t1 到 t8）。
"""

    last_error = None
    retry_waits = [15, 30, 60]

    for model_name in models_to_try:
        for attempt in range(len(retry_waits) + 1):
            try:
                print(f"[Gemini] Calling {model_name} (attempt {attempt + 1})...")
                response = client.models.generate_content(
                    model=model_name,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT,
                        response_mime_type="application/json",
                        temperature=0.3,
                    ),
                )
                return json.loads(response.text)
            except Exception as e:
                last_error = e
                msg = str(e)
                print(f"[Gemini] {model_name} failed on attempt {attempt + 1}: {msg}")
                # Do not retry 404/NOT_FOUND on the same model; move immediately to next fallback model
                if "404" in msg or "NOT_FOUND" in msg:
                    break
                # Retry transient 503/429/timeout errors with backoff
                if attempt < len(retry_waits):
                    wait_sec = retry_waits[attempt]
                    print(f"[Gemini] Transient error; waiting {wait_sec}s before retry...")
                    time.sleep(wait_sec)

    raise RuntimeError(f"All Gemini models failed after retries. Last error: {last_error}")
