"""A free voice for drafts of the film: Kokoro, which runs on this computer and may be published.

The narrator you hear in the film is David (film3d/narrator.yaml). His recordings are not ours to hand out, so this is
how anybody else can hear a scene with its words: `make film3d SCENE=the_scare NARRATOR=heart`.

Model and voices: Apache 2.0 (huggingface.co/hexgrad/Kokoro-82M). Runner: kokoro-onnx, MIT. It uses espeak-ng,
which is GPL 3.0, so both stay an optional install and neither is shipped with this project.
Set it up once with `make voice-setup`.
"""

from __future__ import annotations

import hashlib
import re
import sys
import urllib.request
import wave
from functools import cache
from pathlib import Path

import numpy as np

from engine.loader import REPO_ROOT

VOICE, SPEED = "af_heart", 0.84
FOLDER = REPO_ROOT / ".voice"
SOURCE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FILES = {  # SHA-256 of the files downloaded on 2026-12-26
    "kokoro-v1.0.onnx": "7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5",
    "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}
# espeak's sounds to the ones Kokoro learned from, longest first. From EN_PHONES.md in hexgrad/misaki.
SOUNDS = [
    ("a^ɪ", "I"), ("a^ʊ", "W"), ("d^ʒ", "ʤ"), ("e^ɪ", "A"), ("t^ʃ", "ʧ"), ("ɔ^ɪ", "Y"), ("ə^l", "ᵊl"),
    ("e", "A"), ("r", "ɹ"), ("x", "k"), ("ç", "k"), ("ɐ", "ə"), ("ɚ", "əɹ"), ("ɬ", "l"), ("ʔ", "t"), ("ʲ", ""), ("\u0303", ""),
    ("o^ʊ", "O"), ("ɜːɹ", "ɜɹ"), ("ɜː", "ɜɹ"), ("ɪə", "iə"), ("ː", ""), ("ɾ", "T"), ("^", ""), ("ɹɹ", "ɹ"),
]  # fmt: skip


def to_model_sounds(espeak: str) -> str:
    for old, new in SOUNDS:
        espeak = espeak.replace(old, new)
    return re.sub(r"(\S)\u0329", r"ᵊ\1", espeak)


def fix_name(sounds: str, heard: str, say: str) -> str:
    """Swap a mispronounced name for the right one, wherever the sentence put its stress."""
    letters = [re.escape(c) for c in heard if c not in "ˈˌ"]
    fixed, count = re.subn("[ˈˌ]?" + "[ˈˌ]?".join(letters), say, sounds)
    if not count:
        raise ValueError(f"expected to hear {heard} in {sounds}")
    return fixed


@cache
def _espeak():
    import espeakng_loader
    from phonemizer.backend import EspeakBackend
    from phonemizer.backend.espeak.wrapper import EspeakWrapper

    EspeakWrapper.set_library(espeakng_loader.get_library_path())
    EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
    return EspeakBackend("en-us", preserve_punctuation=True, with_stress=True, tie="^")


def sounds_of(text: str, names: dict[str, str]) -> str:
    """The sounds Kokoro is given for a line. `names` says how to say the ones espeak gets wrong."""

    def heard(words: str) -> str:
        return to_model_sounds(_espeak().phonemize([words])[0].strip())

    # Years the way people say them: twenty fourteen, but two thousand six.
    sounds = heard(re.sub(r"\b(19|20)([1-9]\d)\b", r"\1 \2", text))
    sounds = re.sub(r"(?<=\w)hˈʌndɹɪd", " hˈʌndɹɪd", sounds)  # espeak runs "two hundred" together
    for name, say in names.items():
        if re.search(rf"\b{re.escape(name)}\b", text):
            sounds = fix_name(sounds, heard(name), say)
    return sounds


def check_file(path: Path, sha256: str) -> None:
    with path.open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != sha256:
            raise ValueError(f"{path} is not the file we checked. Delete it and run `make voice-setup`.")


@cache
def _kokoro():
    from kokoro_onnx import Kokoro

    for name, sha256 in FILES.items():
        check_file(FOLDER / name, sha256)
    return Kokoro(*(str(FOLDER / name) for name in FILES))


def ready() -> bool:
    try:
        import kokoro_onnx  # noqa: F401
    except ImportError:
        return False
    return all((FOLDER / name).exists() for name in FILES)


def speak(text: str, names: dict[str, str], path: Path) -> None:
    """Say one line and save it as a .wav file."""
    audio, rate = _kokoro().create(sounds_of(text, names), voice=VOICE, speed=SPEED, is_phonemes=True)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes((np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes())


def main() -> int:
    """Fetch the model and voices, about 350 MB, unless they are already here."""
    FOLDER.mkdir(exist_ok=True)
    for name, sha256 in FILES.items():
        path = FOLDER / name
        if not path.exists():
            print(f"[voice] downloading {name}")
            part = path.with_suffix(".part")
            urllib.request.urlretrieve(SOURCE + name, part)
            check_file(part, sha256)
            part.rename(path)
        check_file(path, sha256)
        print(f"[voice] {name}: ready")
    return 0


if __name__ == "__main__":
    sys.exit(main())
