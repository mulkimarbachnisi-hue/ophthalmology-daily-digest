import asyncio
import os
from typing import Dict, List
import edge_tts

VOICES = {
    "US": "en-US-AndrewNeural",
    "UK": "en-GB-SoniaNeural",
}


async def _synth_track(audio_items: List[Dict], voice: str, out_mp3: str) -> str:
    # Join sentences and terms with natural spoken section cues so a single MP3
    # is effortless to play directly on a phone inside any email app.
    parts = []
    for item in audio_items:
        label = item.get("label", "").strip()
        speak = item.get("speak", "").strip()
        if speak:
            parts.append(f"{label}. ... {speak}")
    full_script = "\n\n".join(parts)

    communicate = edge_tts.Communicate(text=full_script, voice=voice, rate="-5%")
    await communicate.save(out_mp3)
    return out_mp3


async def build_audio_attachments(audio_items: List[Dict], out_dir: str, date_str: str) -> List[str]:
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    tasks = []
    for accent, voice in VOICES.items():
        mp3_path = os.path.join(out_dir, f"Ophthalmology_Audio_{date_str}_{accent}.mp3")
        paths.append(mp3_path)
        tasks.append(_synth_track(audio_items, voice, mp3_path))
    await asyncio.gather(*tasks)
    return paths
