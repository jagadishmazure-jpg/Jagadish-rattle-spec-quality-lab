"""Specification quality: completeness, ambiguity, and counterexamples to intent.

Fictional, offline, standard library only. This is a teaching simulation of
specification review. It is not Rattle, it proves nothing formally, and it
checks hand-written Python predicates over small candidate sets.
"""
import re
from dataclasses import dataclass, field

__all__ = [
    "Spec", "CHECKLIST", "VAGUE_WORDS", "completeness", "ambiguity_findings",
    "spec_score", "find_counterexample_to_intent", "proves_wrong_thing",
    "review_spec", "gate",
]

# The eight things a reviewable specification should state explicitly.
CHECKLIST = (
    "intent",          # one plain sentence: what the caller actually wants
    "preconditions",   # what must be true before the call
    "postconditions",  # what is guaranteed after the call
    "invariants",      # what stays true throughout / across calls
    "error_cases",     # what happens on bad input, overflow, absence
    "examples",        # concrete input -> intended output pairs
    "non_goals",       # what this deliberately does not promise
    "bounds",          # units, ranges, sizes, ordering, tie-breaking
)

VAGUE_WORDS = (
    "fast", "quickly", "appropriate", "reasonable", "as needed", "etc",
    "properly", "correctly", "efficient", "robust", "soon", "normally",
    "usually", "large", "small", "valid", "safe",
)

@dataclass
class Spec:
    """A specification as reviewable text plus a checkable postcondition."""
    name: str
    intent: str = ""
    preconditions: tuple = ()
    postconditions: tuple = ()          # human-readable statements
    invariants: tuple = ()
    error_cases: tuple = ()
    examples: tuple = ()                # (inputs_tuple, intended_output)
    non_goals: tuple = ()
    bounds: tuple = ()
    # Machine-checkable form of the postconditions: f(inputs, output) -> bool
    postcondition_fn: object = field(default=None, repr=False)

    def stated(self, item):
        value = getattr(self, item)
        return bool(value and str(value).strip()) if isinstance(value, str) else bool(value)

def completeness(spec):
    """Return (present, missing) checklist items for a spec."""
    present = tuple(i for i in CHECKLIST if spec.stated(i))
    missing = tuple(i for i in CHECKLIST if not spec.stated(i))
    return present, missing

def ambiguity_findings(spec):
    """Find vague words in the spec text. Vague words hide missing decisions."""
    text = " ".join(
        [spec.intent]
        + [str(x) for group in (spec.preconditions, spec.postconditions,
                                spec.invariants, spec.error_cases,
                                spec.non_goals, spec.bounds) for x in group]
    ).lower()
    return tuple(word for word in VAGUE_WORDS if re.search(r"\b" + re.escape(word) + r"\b", text))

def spec_score(spec):
    """Score 0-100: completeness weighted, minus an ambiguity penalty."""
    present, _ = completeness(spec)
    base = 100.0 * len(present) / len(CHECKLIST)
    penalty = min(30.0, 6.0 * len(ambiguity_findings(spec)))
    return round(max(0.0, base - penalty), 1)

def find_counterexample_to_intent(spec, implementation, intent_fn, candidates):
    """First candidate where the implementation satisfies the written
    postcondition yet disagrees with intent. That gap is the whole lesson:
    a proof checks the specification, not the intention behind it."""
    if spec.postcondition_fn is None:
        raise ValueError("spec has no machine-checkable postcondition_fn")
    for inputs in candidates:
        output = implementation(*inputs)
        if spec.postcondition_fn(inputs, output) and output != intent_fn(*inputs):
            return {"inputs": inputs, "implementation_output": output,
                    "intended_output": intent_fn(*inputs)}
    return None

def proves_wrong_thing(spec, implementation, intent_fn, candidates):
    """True when a fully 'proved' implementation can still betray intent."""
    return find_counterexample_to_intent(spec, implementation, intent_fn, candidates) is not None

def review_spec(spec, implementation=None, intent_fn=None, candidates=()):
    present, missing = completeness(spec)
    findings = ambiguity_findings(spec)
    counter = None
    if implementation is not None and intent_fn is not None and candidates:
        counter = find_counterexample_to_intent(spec, implementation, intent_fn, candidates)
    score = spec_score(spec)
    if counter is not None:
        verdict = "REJECT_WRONG_SPEC"
    elif missing or findings:
        verdict = "REVISE"
    elif score >= 90:
        verdict = "READY_FOR_PROOF"
    else:
        verdict = "REVISE"
    return {"name": spec.name, "score": score, "present": present,
            "missing": missing, "ambiguity": findings,
            "counterexample": counter, "verdict": verdict}

def gate():
    """Self-check used by scripts/eval_gate.py. Returns (ok, lines)."""
    weak = Spec(
        name="maximum (weak)",
        intent="Return the larger value quickly and properly.",
        postconditions=("result >= first argument",),
        postcondition_fn=lambda inputs, out: out >= inputs[0],
    )
    strong = Spec(
        name="maximum (strong)",
        intent="Return the larger of two integers; on a tie return that value.",
        preconditions=("both arguments are integers",),
        postconditions=("result >= first", "result >= second",
                        "result equals first or result equals second"),
        invariants=("arguments are unchanged",),
        error_cases=("non-integer input is rejected by the caller contract",),
        examples=(((2, 9), 9), ((9, 2), 9), ((5, 5), 5)),
        non_goals=("does not sort", "does not handle missing values"),
        bounds=("integers only", "tie returns the shared value"),
        postcondition_fn=lambda inputs, out: (
            out >= inputs[0] and out >= inputs[1] and out in inputs),
    )
    lazy = lambda a, b: a            # satisfies the weak spec, betrays intent
    correct = lambda a, b: a if a >= b else b
    candidates = [(2, 9), (9, 2), (5, 5), (-3, -1)]
    weak_review = review_spec(weak, lazy, correct, candidates)
    strong_review = review_spec(strong, correct, correct, candidates)
    lines = [
        f"weak spec: score={weak_review['score']} verdict={weak_review['verdict']} "
        f"counterexample={weak_review['counterexample']}",
        f"strong spec: score={strong_review['score']} verdict={strong_review['verdict']} "
        f"missing={strong_review['missing']}",
    ]
    ok = (weak_review["verdict"] == "REJECT_WRONG_SPEC"
          and weak_review["counterexample"]["inputs"] == (2, 9)
          and strong_review["verdict"] == "READY_FOR_PROOF"
          and strong_review["score"] == 100.0)
    return ok, lines
