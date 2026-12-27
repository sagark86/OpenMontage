"""Contract tests for the YouTube monetization guardrails meta skill.

The skill is an agent-facing contract: every pipeline must point to it at the
idea/proposal and publish stages, and the checklist it asks for must fit the
existing artifact schemas without a schema change.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import jsonschema
import pytest


ROOT = Path(__file__).resolve().parent.parent.parent
SKILL_REL = "skills/meta/youtube-monetization-guardrails.md"
SKILL = ROOT / SKILL_REL
PIPELINE_SKILLS = ROOT / "skills" / "pipelines"
GUARDRAILS = [
    "G1_authentic",
    "G2_transformed",
    "G3_ai_disclosure",
    "G4_no_fake_expert",
    "G5_not_gaming",
    "G6_ad_friendly",
    "G7_rights",
]


def _checklist_example() -> dict:
    text = SKILL.read_text(encoding="utf-8")
    blocks = re.findall(r"```json\n(.*?)```", text, flags=re.DOTALL)
    examples = [json.loads(b) for b in blocks if '"monetization_check"' in b]
    assert len(examples) == 1, "skill must carry exactly one monetization_check example"
    return examples[0]["monetization_check"]


def test_skill_is_discoverable():
    assert SKILL.exists()
    assert "youtube-monetization-guardrails.md" in (ROOT / "AGENT_GUIDE.md").read_text(encoding="utf-8")
    assert "meta/youtube-monetization-guardrails.md" in (ROOT / "skills" / "INDEX.md").read_text(encoding="utf-8")
    assert "youtube-monetization-guardrails.md" in (ROOT / "skills" / "meta" / "reviewer.md").read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "path",
    sorted(PIPELINE_SKILLS.glob("*/publish-director.md"))
    + sorted(PIPELINE_SKILLS.glob("*/idea-director.md"))
    + sorted(PIPELINE_SKILLS.glob("*/proposal-director.md")),
    ids=lambda p: f"{p.parent.name}/{p.name}",
)
def test_stage_directors_point_to_guardrails(path: Path):
    assert SKILL_REL in path.read_text(encoding="utf-8")


def test_pipelines_without_publish_stage_check_at_compose():
    for pipeline_dir in sorted(p for p in PIPELINE_SKILLS.iterdir() if p.is_dir()):
        if (pipeline_dir / "publish-director.md").exists():
            continue
        compose = pipeline_dir / "compose-director.md"
        if compose.exists():
            assert SKILL_REL in compose.read_text(encoding="utf-8"), compose


def test_checklist_example_covers_every_guardrail():
    check = _checklist_example()
    assert check["status"] in {"pass", "warn", "fail"}
    assert set(check["checks"]) == set(GUARDRAILS)
    for result in check["checks"].values():
        assert result["result"] in {"pass", "warn", "block"}
    assert isinstance(check["checks"]["G3_ai_disclosure"]["ai_disclosure_required"], bool)
    assert any("AI use" in line for line in check["upload_instructions"])


def test_checklist_fits_publish_log_schema():
    schema = json.loads((ROOT / "schemas" / "artifacts" / "publish_log.schema.json").read_text(encoding="utf-8"))
    publish_log = {
        "version": "1.0",
        "entries": [
            {
                "platform": "youtube",
                "status": "exported",
                "export_path": "projects/example/exports",
                "timestamp": "2026-12-20T10:00:00+00:00",
            }
        ],
        "metadata": {"monetization_check": _checklist_example()},
    }
    jsonschema.validate(instance=publish_log, schema=schema)
