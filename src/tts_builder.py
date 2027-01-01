import os
from typing import Dict, List
import soundfile as sf
from gtts import gTTS

KOKORO_VOICES = {
    "us": ("af_heart", "en-us"),
    "uk": ("bf_emma", "en-gb"),
}

GTTS_TLDS = {
    "us": "com",
    "uk": "co.uk",
}


def _load_kokoro():
    model_path = os.environ.get("KOKORO_MODEL_PATH", "models/kokoro-v1.0.onnx")
    voices_path = os.environ.get("KOKORO_VOICES_PATH", "models/voices-v1.0.bin")
    if not (os.path.exists(model_path) and os.path.exists(voices_path)):
        raise FileNotFoundError(f"Kokoro model files not found: {model_path}, {voices_path}")
    from kokoro_onnx import Kokoro
    return Kokoro(model_path, voices_path)


def _save_audio(samples, sr: int, base_path: str) -> str:
    """Save natively via libsndfile as MP3 (works on iOS Safari/Chrome/Android), falling back to WAV."""
    mp3_path = f"{base_path}.mp3"
    try:
        sf.write(mp3_path, samples, sr, format="MP3")
        return mp3_path
    except Exception:
        wav_path = f"{base_path}.wav"
        sf.write(wav_path, samples, sr, format="WAV", subtype="PCM_16")
        return wav_path


async def build_item_audios(
    sentences: List[Dict],
    terms: List[Dict],
    docs_dir: str,
    date_str: str,
) -> Dict[str, Dict[str, str]]:
    """Generate broadcast-grade US (af_heart) & UK (bf_emma) audio clips offline via Kokoro-82M."""
    audio_dir = os.path.join(docs_dir, "audio", date_str)
    os.makedirs(audio_dir, exist_ok=True)

    items = []
    for s in sentences:
        items.append((s["id"], s.get("speak") or s.get("text", ""), 0.95))
    for t in terms:
        items.append((t["id"], t.get("speak") or t.get("text", ""), 0.92))

    kokoro = None
    try:
        kokoro = _load_kokoro()
        print("[TTS] Loaded Kokoro-82M offline neural TTS engine.")
    except Exception as e:
        print(f"[TTS] Kokoro unavailable ({e}); falling back to gTTS.")

    kokoro_ok_count = 0
    audio_map: Dict[str, Dict[str, str]] = {}
    for item_id, text, speed in items:
        text = text.strip()
        if not text:
            continue
        audio_map[item_id] = {}
        for accent, (voice_name, lang_code) in KOKORO_VOICES.items():
            base_path = os.path.join(audio_dir, f"{item_id}_{accent}")
            saved_path = None

            if kokoro is not None:
                try:
                    samples, sr = kokoro.create(text, voice=voice_name, speed=speed, lang=lang_code)
                    saved_path = _save_audio(samples, sr, base_path)
                    kokoro_ok_count += 1
                except Exception as e:
                    print(f"[TTS] Kokoro failed for {item_id}_{accent}: {e}")

            if not saved_path:
                try:
                    mp3_path = f"{base_path}.mp3"
                    tts = gTTS(text=text, lang="en", tld=GTTS_TLDS[accent], slow=False)
                    tts.save(mp3_path)
                    saved_path = mp3_path
                except Exception as e2:
                    print(f"[TTS] Fallback gTTS failed for {item_id}_{accent}: {e2}")

            if saved_path:
                audio_map[item_id][accent] = f"audio/{date_str}/{os.path.basename(saved_path)}"

    print(f"[TTS] Finished generating audio for {len(items)} items (Kokoro clips: {kokoro_ok_count}).")
    return audio_map
