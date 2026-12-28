"""Speaks the lines of script.py into sound files, ready for pack.gd.

    python studio.py speak MODEL OUT [part/parts]   speech, through the radio
    python studio.py check OUT [part/parts]         what a speech recogniser understands

Needs kokoro-onnx and soundfile, and faster-whisper for the check. MODEL is a folder with
kokoro-v1.0.onnx and voices-v1.0.bin. See README.md. The game itself needs none of this.
"""
import difflib
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

import script

RADIO = 12000 # Samples per second of a radio call: nothing above 3.4 kHz is left in it,
CLEAN = 24000 # and of the voice in the cockpit.
BAND = (330, 3300)
URGENT = 1.05 # An excited voice is a little higher, and faster.


def lines():
    """Folder, name, speaker, voice, speed and spoken text of every clip."""
    for who, (_, voice, speed, _) in script.CAST.items():
        for key, n, _, spoken in script.versions(who):
            yield who, f"{key}.{n}", who, voice, speed, spoken
    for place, talks in script.CHATTER.items():
        _, voice, speed, _ = script.CAST[place]
        for i, (tower, crew) in enumerate(talks):
            yield "chatter", f"{place}.{i}.0", place, voice, speed * 1.05, tower
            yield "chatter", f"{place}.{i}.1", place, script.CREWS[i % len(script.CREWS)], 1.15, crew


def part(items, share):
    i, n = map(int, share.split("/"))
    return list(items)[i - 1::n]


def trim(a: np.ndarray, rate: int, after: float) -> np.ndarray:
    size = rate // 100
    loud = np.sqrt([np.mean(a[i:i + size] ** 2) for i in range(0, len(a), size)])
    voiced = np.flatnonzero(loud > loud.max() * .02)
    first = max(0, voiced[0] - 2) * size
    last = min(len(a), (voiced[-1] + 2) * size)
    return np.concatenate([a[first:last], np.zeros(int(after * rate), a.dtype)])


def band(a: np.ndarray, rate: int, low: float, high: float) -> np.ndarray:
    f = np.fft.rfft(a, 2 * len(a))
    q = np.fft.rfftfreq(2 * len(a), 1 / rate)
    f *= 1 / np.sqrt(1 + (low / np.maximum(q, 1)) ** 8) / np.sqrt(1 + (q / high) ** 14)
    return np.fft.irfft(f)[:len(a)]


def resample(a: np.ndarray, rate: float, to: float) -> np.ndarray:
    return np.interp(np.arange(0, len(a) - 1, rate / to), np.arange(len(a)), a)


def level(a: np.ndarray, rms: float) -> np.ndarray:
    loud = np.abs(a) > np.abs(a).max() * .05
    return a * rms / np.sqrt(np.mean(a[loud] ** 2))


def edges(a: np.ndarray, rate: int) -> np.ndarray:
    n = rate // 200
    a[:n] *= np.linspace(0, 1, n)
    a[-n:] *= np.linspace(1, 0, n)
    return a


def on_air(a: np.ndarray, rate: int, drive: float, hiss: float, seed: int) -> np.ndarray:
    """A telephone band, squashed by the transmitter, with the hiss of the receiver. The
    consonants come first: they have to get through the noise of the engine."""
    a = level(band(a, rate, *BAND), .1)
    a = a + 1.6 * band(a, rate, 1200, BAND[1])
    a = np.tanh(drive * level(a, .25)) / np.tanh(drive)
    noise = band(np.random.default_rng(seed).normal(0, 1, len(a)), rate, *BAND)
    a = band(level(a, .2) + noise * hiss, rate, BAND[0], 3600)
    return edges(resample(a, rate, RADIO), RADIO)


def squelch(opening: bool) -> np.ndarray:
    """The key of the microphone, and the burst of noise when it is let go."""
    rng = np.random.default_rng(5)
    t = np.arange(int((.05 if opening else .16) * CLEAN)) / CLEAN
    noise = band(rng.normal(0, 1, len(t)), CLEAN, 500, 3400)
    shape = np.exp(-60 * t) if opening else np.minimum(t * 200, 1) * (t < .11) + (t >= .11) * np.exp(-90 * (t - .11))
    a = noise * shape * (.12 if opening else .16) + .1 * np.sin(2 * np.pi * 900 * t) * np.exp(-150 * t)
    return edges(resample(a, CLEAN, RADIO), RADIO)


def speak(model: str, out: Path, share: str) -> None:
    import onnxruntime
    from kokoro_onnx import Kokoro
    options = onnxruntime.SessionOptions()
    options.intra_op_num_threads = max(1, os.cpu_count() // 2 // int(share.split("/")[1])) # Shares run side by side.
    session = onnxruntime.InferenceSession(f"{model}/kokoro-v1.0.onnx", options, providers=["CPUExecutionProvider"])
    kokoro = Kokoro.from_session(session, f"{model}/voices-v1.0.bin")
    for folder, name, who, voice, speed, text in part(lines(), share):
        path = out / folder / f"{name}.wav"
        raw = out / "raw" / folder / f"{name}.wav"
        recipe = raw.with_suffix(".txt") # Only what has changed is spoken again.
        path.parent.mkdir(parents=True, exist_ok=True)
        raw.parent.mkdir(parents=True, exist_ok=True)
        if not recipe.exists() or recipe.read_text() != f"{voice} {speed:.3f} {text}":
            style = np.mean([kokoro.get_voice_style(v) for v in voice.split("+")], axis=0)
            sf.write(raw, *kokoro.create(text, voice=style, speed=speed, lang="en-gb" if voice[0] == "b" else "en-us"))
            recipe.write_text(f"{voice} {speed:.3f} {text}")
        a, rate = sf.read(raw)
        if text.endswith("!"):
            a = resample(a, rate * URGENT, rate)
        a = trim(np.asarray(a, dtype=np.float64), rate, .05 if text.endswith(",") else .12)
        if who in script.CLEAN:
            a = edges(np.clip(level(a, .16), -1, 1), rate)
        else:
            far = folder == "chatter"
            a, rate = on_air(a, rate, 2.6 if far else 2.0, .016 if far else .007, len(text)), RADIO
        sf.write(path, np.clip(a, -.98, .98), rate, subtype="PCM_16")
    if share.startswith("1/"):
        (out / "static").mkdir(parents=True, exist_ok=True)
        sf.write(out / "static" / "open.0.wav", squelch(True), RADIO, subtype="PCM_16")
        sf.write(out / "static" / "close.0.wav", squelch(False), RADIO, subtype="PCM_16")
        contents(out)


def contents(out: Path) -> None:
    """What pack.gd puts into the banks: speaker -> name and lines (id -> texts)."""
    banks = {}
    for who, (title, *_, phrases) in script.CAST.items():
        banks[who] = {"title": title, "lines": {k: [t.partition("|")[0] for t in texts] for k, texts in phrases.items()}}
    banks["static"] = {"title": "", "lines": {"open": [""], "close": [""]}}
    banks["chatter"] = {"title": "", "lines": {f"{place}.{i}": talk for place, talks in script.CHATTER.items()
                                               for i, talk in enumerate(talks)}}
    (out / "banks.json").write_text(json.dumps(banks, ensure_ascii=False, indent=1))


# -- The check ------------------------------------------------------------------------

NUMBERS = {word: str(n) for n, word in enumerate(script.SMALL)} | {"niner": "9", "twenty": "2", "thirty": "3", "forty": "4"}


def plain(text: str) -> str:
    words = re.sub(r"[^a-z0-9 ]", "", text.lower().replace("-", " ").replace("'", "")).split()
    return "".join(NUMBERS.get(w, w) for w in words)


def check(out: Path, share: str) -> None:
    from faster_whisper import WhisperModel
    ear = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=4, download_root=str(out.parent / "whisper"))
    heard = {}
    for folder, name, *_, text in part(lines(), share):
        a, rate = sf.read(out / folder / f"{name}.wav", dtype="float32")
        # The recogniser wants half a second of silence around such short clips.
        a = np.pad(resample(a, rate, 16000), 8000).astype(np.float32)
        found, _ = ear.transcribe(a, beam_size=3, language="en", initial_prompt="Military radio call.")
        words = "".join(s.text for s in found).strip()
        same = difflib.SequenceMatcher(None, plain(text), plain(words)).ratio()
        heard[f"{folder}/{name}"] = [round(same, 2), text, words]
    (out / f"heard-{share.replace('/', '-')}.json").write_text(json.dumps(heard, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "speak":
        speak(sys.argv[2], Path(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else "1/1")
    else:
        check(Path(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else "1/1")
