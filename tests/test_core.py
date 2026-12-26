import pytest
from spec_quality.core import (
    Spec, CHECKLIST, completeness, ambiguity_findings, spec_score,
    find_counterexample_to_intent, proves_wrong_thing, review_spec, gate,
)

def weak():
    return Spec(name="maximum (weak)",
                intent="Return the larger value quickly and properly.",
                postconditions=("result >= first argument",),
                postcondition_fn=lambda i, o: o >= i[0])

def strong():
    return Spec(name="maximum (strong)",
                intent="Return the larger of two integers; on a tie return that value.",
                preconditions=("both arguments are integers",),
                postconditions=("result >= first", "result >= second",
                                "result equals first or second"),
                invariants=("arguments are unchanged",),
                error_cases=("non-integer input rejected by caller contract",),
                examples=(((2, 9), 9),),
                non_goals=("does not sort",),
                bounds=("integers only",),
                postcondition_fn=lambda i, o: o >= i[0] and o >= i[1] and o in i)

LAZY = lambda a, b: a
CORRECT = lambda a, b: a if a >= b else b
CANDS = [(2, 9), (9, 2), (5, 5), (-3, -1)]

def test_checklist_has_eight_items():
    assert len(CHECKLIST) == 8

def test_weak_spec_missing_most_items():
    present, missing = completeness(weak())
    assert "postconditions" in present and "intent" in present
    assert "examples" in missing and "error_cases" in missing

def test_strong_spec_complete():
    present, missing = completeness(strong())
    assert missing == () and len(present) == 8

def test_ambiguity_finds_vague_words():
    found = ambiguity_findings(weak())
    assert "quickly" in found and "properly" in found

def test_strong_spec_has_no_ambiguity():
    assert ambiguity_findings(strong()) == ()

def test_score_orders_weak_below_strong():
    assert spec_score(weak()) < spec_score(strong()) == 100.0

def test_score_never_negative():
    s = Spec(name="x", intent="fast quickly appropriate reasonable etc properly")
    assert spec_score(s) >= 0.0

def test_counterexample_to_intent_found():
    c = find_counterexample_to_intent(weak(), LAZY, CORRECT, CANDS)
    assert c == {"inputs": (2, 9), "implementation_output": 2, "intended_output": 9}

def test_no_counterexample_for_strong_spec_and_correct_impl():
    assert find_counterexample_to_intent(strong(), CORRECT, CORRECT, CANDS) is None

def test_lazy_impl_fails_strong_postcondition_so_no_counterexample():
    # Lazy output breaks the strong spec, so proof would catch it: no silent gap.
    assert find_counterexample_to_intent(strong(), LAZY, CORRECT, CANDS) is None

def test_proves_wrong_thing_true_for_weak():
    assert proves_wrong_thing(weak(), LAZY, CORRECT, CANDS) is True

def test_proves_wrong_thing_false_for_strong():
    assert proves_wrong_thing(strong(), CORRECT, CORRECT, CANDS) is False

def test_missing_postcondition_fn_raises():
    with pytest.raises(ValueError):
        find_counterexample_to_intent(Spec(name="bare"), LAZY, CORRECT, CANDS)

def test_review_rejects_wrong_spec():
    r = review_spec(weak(), LAZY, CORRECT, CANDS)
    assert r["verdict"] == "REJECT_WRONG_SPEC" and r["counterexample"] is not None

def test_review_ready_for_strong():
    r = review_spec(strong(), CORRECT, CORRECT, CANDS)
    assert r["verdict"] == "READY_FOR_PROOF" and r["missing"] == ()

def test_review_revise_when_incomplete_but_not_wrong():
    s = strong(); s.examples = ()
    r = review_spec(s, CORRECT, CORRECT, CANDS)
    assert r["verdict"] == "REVISE" and "examples" in r["missing"]

def test_review_without_implementation_still_scores():
    r = review_spec(weak())
    assert r["counterexample"] is None and r["verdict"] == "REVISE"

def test_empty_spec_scores_zero():
    assert spec_score(Spec(name="empty")) == 0.0

def test_gate_passes():
    ok, lines = gate()
    assert ok and len(lines) == 2

def test_tie_case_matches_intent():
    assert find_counterexample_to_intent(strong(), CORRECT, CORRECT, [(5, 5)]) is None
