"""Structured factual selection, causal provenance and bounded safe narration."""

import json

import pytest
from pydantic import ValidationError

from src.domain.bo3_inference.models import STATS, AttributeEnvelope, PointRange
from src.domain.narrative_claims import NarrativeClaimPlan
from src.services.bo3_claim_plan import build_claim_plan
from src.services.bo3_narrative_validation import validate_draft
from src.services.explanation import explain_bo3, explain_champions_only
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


def draft(plan, analysis="Protect preserved positioning while the opponent applied pressure.", ids=None):
    return json.dumps({"claim_ids": list(plan.required_claim_ids if ids is None else ids), "analysis": analysis})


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


def test_valid_draft_uses_exact_rendered_values_without_a_second_call():
    plan = build_claim_plan(checkpoint(), "What are the EV spreads?")
    calls = []

    def explain(correction):
        calls.append(correction)
        return draft(plan)

    text = explain_bo3(explain, plan=plan)
    assert len(calls) == 1 and "HP compatible native points: 12-24" in text
    assert "declared nature: Modest" in text and "declared/verified moves: Sludge Bomb, Protect" in text
    assert "Gengar-Mega ability: Shadow Tag" in text
    assert "some stat-point intervals narrowed; other values and the joint spread remain open" in text
    assert "Strategic interpretation" in text and "did not pass" not in text


def test_verified_narrowing_and_move_citation_are_rendered_from_the_catalog():
    source = checkpoint()
    plan = build_claim_plan(source, "EV spread", (cited_hit(),))
    text = explain_bo3(lambda correction: draft(plan), plan=plan)
    assert "HP compatible native points: 12-24" in text
    assert "initial 0-32; 60.6% fewer possibilities" in text
    assert "Grassy Glide by Rillaboom into Gengar, 97% -> 32%" in text
    assert "some stat-point intervals narrowed" in text
    assert "this is not a complete spread" not in text
    assert "Grassy Glide" not in explain_bo3(
        lambda correction: draft(build_claim_plan(source, "EV spread", (cited_hit(game=2),))),
        plan=build_claim_plan(source, "EV spread", (cited_hit(game=2),)))


@pytest.mark.parametrize("analysis", [
    "Gengar-Mega benefits from Cursed Body.",
    "Ability: Cursed Body. Nature: Timid.",
    "Common Moves: Shadow Ball and Protect.",
    "The standard set is typically used here.",
    "There is no information about the stats.",
    "The winning decision was Protect.",
    "This caused the forfeit.",
    "The original spread is 32 HP / 32 SpA.",
])
def test_invalid_facts_are_retried_once_then_replaced_with_verified_findings(analysis):
    plan = build_claim_plan(checkpoint(), "EV spread and winning decision?")
    calls = []

    def explain(correction):
        calls.append(correction)
        return draft(plan, analysis)

    text = explain_bo3(explain, plan=plan)
    assert len(calls) == 2 and calls[1]
    assert "did not pass evidence validation" in text and analysis not in text
    assert "12-24" in text and "Shadow Tag" in text


def test_missing_unknown_and_duplicate_ids_are_repaired_but_extra_values_are_rejected():
    plan = build_claim_plan(checkpoint(), "spread")
    for ids in ((), ("another-player-claim",), (*plan.required_claim_ids, plan.required_claim_ids[0])):
        repaired, issues = validate_draft(draft(plan, ids=ids), plan)
        assert not issues and repaired is not None
        assert sorted(repaired.claim_ids) == sorted(plan.required_claim_ids)  # required added, unknown/repeated dropped
    payload = json.loads(draft(plan))
    payload["fabricated_spread"] = {"hp": 32}
    assert validate_draft(json.dumps(payload), plan)[1]


def test_correction_can_recover_and_a_winning_question_requires_an_answer():
    plan = build_claim_plan(checkpoint(), "What was the winning decision?")
    assert validate_draft(draft(plan, ""), plan)[1]
    calls = []

    def explain(correction):
        calls.append(correction)
        return draft(plan, "") if not correction else draft(plan)

    text = explain_bo3(explain, plan=plan)
    assert len(calls) == 2 and "Strategic interpretation" in text and "did not pass" not in text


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


def test_fallback_logs_validation_reasons_without_logging_generated_text(caplog):
    plan = build_claim_plan(checkpoint(), "spread")
    text = "Ability: Cursed Body. Private generated prose sentinel."
    explain_bo3(lambda correction: draft(plan, text), plan=plan)
    assert "attempt 1 rejected" in caplog.text and "attempt 2 rejected" in caplog.text
    assert "Do not restate trait lists" in caplog.text
    assert "Private generated prose sentinel" not in caplog.text


def test_a_reply_wrapped_in_a_fence_or_a_sentence_is_still_read_as_json():
    plan = build_claim_plan(checkpoint(), "spread")
    body = draft(plan)
    for wrapped in (f"```{body}```", f"```json\n{body}\n```", f"Here is the JSON:\n{body}\nHope this helps."):
        parsed, issues = validate_draft(wrapped, plan)
        assert parsed is not None and not issues
    assert validate_draft("### Result\nNo JSON at all.", plan)[0] is None


def test_a_move_or_item_that_shares_a_nature_word_is_not_a_nature_claim():
    plan = build_claim_plan(checkpoint(), "winning decision strategy")
    ok = '{"claim_ids": [], "analysis": "Floette-Eternal gained little from Calm Mind, and Brave Bird or an Adamant Orb changes nothing here."}'
    assert validate_draft(ok, plan)[1] == ()
    bad = '{"claim_ids": [], "analysis": "Gholdengo, a Modest attacker, should lead."}'
    assert any("Nature values" in issue for issue in validate_draft(bad, plan)[1])


def test_the_plain_words_ability_to_are_not_a_trait_claim():
    plan = build_claim_plan(checkpoint(), "winning decision strategy")
    ok = '{"claim_ids": [], "analysis": "Leading Kingambit would use its bulk and ability to take hits early."}'
    assert validate_draft(ok, plan)[1] == ()
    for bad in ("Vileplume was pivotal due to its Chlorophyll ability.", "Pikachu (Ability: Static) led."):
        assert any("trait lists" in issue for issue in validate_draft(f'{{"claim_ids": [], "analysis": "{bad}"}}', plan)[1])
