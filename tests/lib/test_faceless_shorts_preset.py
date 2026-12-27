"""The faceless-shorts preset: vertical profile resolution + its playbook.

A brief that says `target_platform: youtube` used to render 1920x1080 even
when the user asked for a Short. `profile_for_brief` closes that gap: an
explicit `output_profile` wins, and the vertical-only `faceless-shorts`
playbook pulls YouTube onto `youtube_shorts`.
"""

import json
from pathlib import Path

import jsonschema
import pytest

from lib.media_profiles import (
    ALL_PROFILES,
    AspectRatio,
    get_profile,
    profile_for_brief,
)
from styles.playbook_loader import load_playbook, validate_accessibility

REPO = Path(__file__).resolve().parents[2]


def _brief(**overrides):
    brief = {
        "version": "1.0",
        "title": "Why this coin is worth more than your house",
        "hook": "This coin is worth more than your house.",
        "key_points": ["A minting error made only 15 of them"],
        "tone": "curious",
        "style": "faceless-shorts",
        "target_platform": "youtube",
        "target_duration_seconds": 40,
    }
    brief.update(overrides)
    return brief


@pytest.mark.parametrize(
    "platform, expected",
    [
        ("youtube", "youtube_shorts"),
        ("instagram", "instagram_reels"),
        ("tiktok", "tiktok"),
        ("generic", "youtube_shorts"),
    ],
)
def test_faceless_style_resolves_vertical(platform, expected):
    profile = profile_for_brief(_brief(target_platform=platform))
    assert profile.name == expected
    assert (profile.width, profile.height) == (1080, 1920)
    assert profile.aspect_ratio is AspectRatio.PORTRAIT_9_16


def test_explicit_output_profile_wins():
    brief = _brief(style="clean-professional", output_profile="youtube_shorts")
    assert profile_for_brief(brief).name == "youtube_shorts"


def test_landscape_default_unchanged_for_other_styles():
    brief = _brief(style="clean-professional")
    assert profile_for_brief(brief).name == "youtube_landscape"


def test_missing_platform_falls_back_to_generic():
    brief = _brief(style="clean-professional")
    del brief["target_platform"]
    assert profile_for_brief(brief).name == "generic_hd"


def test_shorts_and_reels_allow_three_minutes():
    assert get_profile("youtube_shorts").max_duration_seconds == 180
    assert get_profile("instagram_reels").max_duration_seconds == 180


def test_brief_schema_accepts_output_profile_and_lists_every_profile():
    schema = json.loads(
        (REPO / "schemas" / "artifacts" / "brief.schema.json").read_text(encoding="utf-8")
    )
    jsonschema.validate(_brief(output_profile="youtube_shorts"), schema)
    enum = schema["properties"]["output_profile"]["enum"]
    assert sorted(enum) == sorted(ALL_PROFILES)
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(_brief(output_profile="twitter_landscape"), schema)


def test_faceless_playbook_is_valid_and_accessible():
    playbook = load_playbook("faceless-shorts")
    result = validate_accessibility(playbook)
    assert result["pass"], result["issues"]
    assert result["warning_count"] == 0, result["issues"]


def test_faceless_playbook_uses_a_bundled_remotion_font():
    """Space Grotesk ships in remotion-composer/src/fonts; other fonts may not render."""
    playbook = load_playbook("faceless-shorts")
    assert playbook["typography"]["headings"]["font"] == "Space Grotesk"
    assert playbook["typography"]["body"]["font"] == "Space Grotesk"


def test_faceless_skill_is_indexed():
    index = (REPO / "skills" / "INDEX.md").read_text(encoding="utf-8")
    assert "creative/faceless-shorts.md" in index
    assert (REPO / "skills" / "creative" / "faceless-shorts.md").is_file()
