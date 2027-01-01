"""Structured factual selection, causal provenance and bounded safe narration."""

import json

import pytest
from pydantic import ValidationError

from src.domain.bo3_inference.models import STATS, AttributeEnvelope, PointRange
from src.domain.narrative_claims import NarrativeClaimPlan
from src.services.bo3_claim_plan import build_claim_plan, render_claim_plan
from src.services.review_answer import json_object
from src.services.explanation import explain_champions_only
from tests.test_spread_interpretation import cited_hit, narrowed


def checkpoint():
    current = narrowed()
    mon = current.summaries[0].model_copy(update={
        "nature_declared": True, "declared_ability": "Cursed Body", "declared_item": "Gengarite",
        "declared_moves": ("Sludge Bomb", "Protect"),
        "attributes": (AttributeEnvelope(species="Gengar-Mega", supported=True, forme_ability="Shadow Tag",
            attributes={stat: PointRange(minimum=100, maximum=132) for stat in STATS}),),
    })
    return current.model_copy(update={"summaries": (mon,)})


def test_plan_has_real_checkpoint_references_and_does_not_turn_lookup_hits_into_proof():
    source = checkpoint()
    original = source.model_dump_json()
    plan = build_claim_plan(source, "What are the EV spreads?")
    bound = next(claim for claim in plan.claims if claim.kind == "bounds")
    assert bound.value == (12, 24) and bound.stat == "hp"
    assert bound.source.checkpoint_id == source.id
    assert bound.source.pokemon_id == "Alice:slot1" and bound.source.field == "summary.stat_points.hp"
    assert "hit1" not in bound.model_dump_json()
    assert source.model_dump_json() == original
    assert next(claim for claim in plan.claims if claim.kind == "forme_ability").value == "Shadow Tag"


def test_the_required_findings_are_rendered_with_their_exact_values():
    plan = build_claim_plan(checkpoint(), "What are the EV spreads?")
    text = render_claim_plan(plan, plan.required_claim_ids)
    assert "HP compatible native points: 12-24" in text
    assert "declared nature: Modest" in text and "declared/verified moves: Sludge Bomb, Protect" in text
    assert "Gengar-Mega ability: Shadow Tag" in text
    assert "some stat-point intervals narrowed; other values and the joint spread remain open" in text


def test_verified_narrowing_and_move_citation_are_rendered_from_the_catalog():
    source = checkpoint()
    plan = build_claim_plan(source, "EV spread", (cited_hit(),))
    text = render_claim_plan(plan, plan.required_claim_ids)
    assert "HP compatible native points: 12-24" in text
    assert "initial 0-32; 60.6% fewer possibilities" in text
    assert "Grassy Glide by Rillaboom into Gengar, 97% -> 32%" in text
    assert "this is not a complete spread" not in text
    later = build_claim_plan(source, "EV spread", (cited_hit(game=2),))
    assert "Grassy Glide" not in render_claim_plan(later, later.required_claim_ids)  # no evidence from a later game


def test_plan_rejects_future_other_player_and_wrong_attribute_provenance():
    original = build_claim_plan(checkpoint(), "spread").model_dump(mode="json")
    for field, value in (("game", 3), ("pokemon_id", "Bob:slot1"), ("checkpoint_id", "g2:after_game")):
        payload = json.loads(json.dumps(original))
        payload["claims"][0]["source"][field] = value
        with pytest.raises(ValidationError):
            NarrativeClaimPlan.model_validate(payload)
    payload = json.loads(json.dumps(original))
    bound = next(claim for claim in payload["claims"] if claim["kind"] == "bounds")
    bound["source"]["field"] = "summary.stat_points.spe"
    with pytest.raises(ValidationError):
        NarrativeClaimPlan.model_validate(payload)


def test_conflict_does_not_credit_retained_bounds_and_plain_bo1_is_unchanged():
    source = checkpoint().model_copy(update={"outcome": "conflict"})
    plan = build_claim_plan(source, "spread")
    assert not any(claim.kind == "bounds" for claim in plan.claims)
    assert explain_champions_only(lambda correction: "Ordinary BO1 review.") == "Ordinary BO1 review."


def test_a_reply_wrapped_in_a_fence_or_a_sentence_is_still_read_as_json():
    body = '{"fact_ids": ["P1"]}'
    for wrapped in (f"```{body}```", f"```json\n{body}\n```", f"Here is the JSON:\n{body}\nHope this helps."):
        assert json.loads(json_object(wrapped)) == {"fact_ids": ["P1"]}
