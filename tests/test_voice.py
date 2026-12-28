"""The free draft voice says names and numbers properly. Most of this runs without the voice installed."""

from __future__ import annotations

import json
import re

import pytest
import yaml

from engine.loader import REPO_ROOT, load_repo_dataset
from engine.voice import check_file, fix_name, sounds_of, to_model_sounds

NAMES = yaml.safe_load(
    (REPO_ROOT / "matchups" / "pacquiao-mayweather" / "pronunciations.yaml").read_text(encoding="utf-8")
)
# Every sound the American voices know, from EN_PHONES.md in hexgrad/misaki, plus T, the quick "t" in "better".
KNOWN = set("AIWYbdfhijklmnpstuvwzðŋɑɔəɛɜɡɪɹʃʊʌʒʤʧˈˌθᵊOæɾᵻT")


@pytest.fixture(scope="module")
def film_lines() -> list[str]:
    facts = json.loads((REPO_ROOT / "artifacts" / "story.json").read_text(encoding="utf-8"))["facts"]
    scenes = [scene.with_facts(facts) for scene in load_repo_dataset().film3d_scenes]
    return [line.text for scene in scenes for beat in scene.beats for line in beat.lines]


def test_sounds_match_the_published_example():
    assert to_model_sounds("mˈɜːt^ʃəntʃˌɪp") == "mˈɜɹʧəntʃˌɪp"
    assert to_model_sounds("bˈɛɾɚɹ ɪt") == "bˈɛTəɹ ɪt"  # one r, not two


def test_a_name_is_fixed_wherever_the_stress_falls():
    assert fix_name("wˌI kʊd pækwˈɪW wˈɪn", "pækwˈɪW", "pˈækiˌW") == "wˌI kʊd pˈækiˌW wˈɪn"
    assert fix_name("pˌækwɪWz lˈɛft", "pækwˈɪW", "pˈækiˌW") == "pˈækiˌWz lˈɛft"
    with pytest.raises(ValueError, match="expected to hear"):
        fix_name("hˈi wˈɪnz", "pækwˈɪW", "pˈækiˌW")


def test_the_name_list_is_in_the_film_and_in_known_sounds(film_lines):
    for name, say in NAMES.items():
        assert any(re.search(rf"\b{name}\b", line) for line in film_lines), f"{name} is never said"
        assert set(say) <= KNOWN, name


def test_a_changed_download_is_refused(tmp_path):
    path = tmp_path / "voice.bin"
    path.write_bytes(b"not the voice")
    with pytest.raises(ValueError, match="not the file we checked"):
        check_file(path, "0" * 64)


def test_every_line_in_the_film_can_be_said(film_lines):
    pytest.importorskip("phonemizer", reason="needs `make voice-setup`")
    for line in film_lines:
        assert set(sounds_of(line, NAMES)) - set(" .,:;?!'\"-") <= KNOWN, line


def test_years_are_said_the_way_people_say_them():
    pytest.importorskip("phonemizer", reason="needs `make voice-setup`")

    def said(text: str) -> str:
        return re.sub("[ˈˌ]", "", sounds_of(text, {}))

    assert said("In 1981.") == said("In nineteen eighty one.")
    assert said("In 2014.") == said("In twenty fourteen.")
    assert said("In 2006.") == said("In two thousand six.")
    assert said("He threw 200.") == said("He threw two hundred.")
