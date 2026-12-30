import os
from typing import Dict, List
import edge_tts
from gtts import gTTS

EDGE_VOICES = {
    "us": "en-US-AndrewNeural",
    "uk": "en-GB-SoniaNeural",
}

GTTS_TLDS = {
    "us": "com",
    "uk": "co.uk",
}


async def _synth_edge(text: str, voice: str, out_mp3: str) -> None:
    communicate = edge_tts.Communicate(text=text, voice=voice, rate="+0%")
    await communicate.save(out_mp3)


def _synth_gtts(text: str, tld: str, out_mp3: str) -> None:
    tts = gTTS(text=text, lang="en", tld=tld, slow=False)
    tts.save(out_mp3)


async def build_item_audios(
    sentences: List[Dict],
    terms: List[Dict],
    docs_dir: str,
    date_str: str,
) -> Dict[str, Dict[str, str]]:
    """Generate individual US & UK MP3 files for every sentence and term under docs/audio/<date_str>/."""
    audio_dir = os.path.join(docs_dir, "audio", date_str)
    os.makedirs(audio_dir, exist_ok=True)

    items = []
    for s in sentences:
        items.append((s["id"], s.get("speak") or s.get("text", "")))
    for t in terms:
        items.append((t["id"], t.get("speak") or t.get("text", "")))

    audio_map: Dict[str, Dict[str, str]] = {}
    edge_blocked = False

    for item_id, text in items:
        text = text.strip()
        if not text:
            continue
        audio_map[item_id] = {}
        for accent, edge_voice in EDGE_VOICES.items():
            filename = f"{item_id}_{accent}.mp3"
            out_path = os.path.join(audio_dir, filename)
            rel_url = f"audio/{date_str}/{filename}"

            ok = False
            if not edge_blocked:
                try:
                    await _synth_edge(text, edge_voice, out_path)
                    ok = True
                except Exception as e:
                    print(f"[TTS] Edge Neural unavailable ({e}); switching remaining clips to gTTS.")
                    edge_blocked = True

            if not ok:
                try:
                    _synth_gtts(text, GTTS_TLDS[accent], out_path)
                    ok = True
                except Exception as e2:
                    print(f"[TTS] gTTS failed for {item_id}_{accent}: {e2}")

            if ok:
                audio_map[item_id][accent] = rel_url

    engine_used = "gTTS" if edge_blocked else "Edge Neural"
    print(f"[TTS] Generated individual clips for {len(items)} items using {engine_used}.")
    return audio_map
