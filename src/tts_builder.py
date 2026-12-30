import asyncio
import os
from typing import Dict, List
import edge_tts
from gtts import gTTS

EDGE_VOICES = {
    "US": "en-US-AndrewNeural",
    "UK": "en-GB-SoniaNeural",
}

GTTS_TLDS = {
    "US": "com",
    "UK": "co.uk",
}


def _build_script(audio_items: List[Dict]) -> str:
    parts = []
    for item in audio_items:
        label = item.get("label", "").strip()
        speak = item.get("speak", "").strip()
        if speak:
            parts.append(f"{label}. {speak}")
    return "\n\n".join(parts)


async def _synth_edge(script: str, voice: str, out_mp3: str) -> None:
    communicate = edge_tts.Communicate(text=script, voice=voice, rate="-5%")
    await communicate.save(out_mp3)


def _synth_gtts(script: str, tld: str, out_mp3: str) -> None:
    tts = gTTS(text=script, lang="en", tld=tld, slow=False)
    tts.save(out_mp3)


async def build_audio_attachments(audio_items: List[Dict], out_dir: str, date_str: str) -> List[str]:
    os.makedirs(out_dir, exist_ok=True)
    script = _build_script(audio_items)
    if not script:
        return []

    paths: List[str] = []
    for accent, edge_voice in EDGE_VOICES.items():
        mp3_path = os.path.join(out_dir, f"Ophthalmology_Audio_{date_str}_{accent}.mp3")
        try:
            await _synth_edge(script, edge_voice, mp3_path)
            print(f"[TTS] Synthesized {accent} via Edge Neural ({edge_voice})")
            paths.append(mp3_path)
        except Exception as e:
            print(f"[TTS] Edge Neural unavailable for {accent} ({e}); falling back to gTTS...")
            try:
                _synth_gtts(script, GTTS_TLDS[accent], mp3_path)
                print(f"[TTS] Synthesized {accent} via gTTS (tld={GTTS_TLDS[accent]})")
                paths.append(mp3_path)
            except Exception as e2:
                print(f"[TTS] Fallback gTTS also failed for {accent}: {e2}")
    return paths
