# Jagadish-rattle-spec-quality-lab

By Aventure Cloud

## Specification Quality: A Wrong Specification Proves the Wrong Thing

A fictional NorthHarvest pricing helper, `maximum(first, second)`, is specified
weakly: "result >= first argument". A lazy implementation that always returns
the first argument satisfies that rule completely, so a formal proof against
the written specification would succeed — while `maximum(2, 9)` returns `2`.
This lab scores specification completeness against an eight-item checklist
(intent, preconditions, postconditions, invariants, error cases, examples,
non-goals, bounds), flags vague words that hide missing decisions, and searches
for a counterexample to intent: an input where the implementation passes the
written postcondition yet disagrees with what the caller actually wanted.

All data is fictional and offline. Standard library only; no keys, no live
services, nothing is contacted or changed.

## Run it

```bash
python3 scripts/demo.py
python3 scripts/eval_gate.py
uv run --with pytest python -m pytest -q
```

## Layout

- `spec_quality/core.py` — spec model, checklist scoring, ambiguity scan,
  counterexample search, review verdicts, gate
- `tests/test_core.py` — the test suite
- `scripts/demo.py` — runnable demonstration
- `scripts/eval_gate.py` — evaluation gate (prints PASS only when every check holds)

## Honest limits

A deterministic teaching simulation, not Rattle and not a prover. It checks
hand-written Python predicates over a small candidate set; a real verified
language proves properties for all inputs against a formal specification.
The checklist and vague-word list are review heuristics, not a completeness
theorem: a spec can score 100 here and still miss the rule that matters.
That residual risk — specification quality — is exactly the lesson.
