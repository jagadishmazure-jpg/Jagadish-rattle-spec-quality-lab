"""Demo: a proved program that still does the wrong thing."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from spec_quality.core import Spec, review_spec

weak = Spec(name="maximum (weak)",
            intent="Return the larger value quickly and properly.",
            postconditions=("result >= first argument",),
            postcondition_fn=lambda i, o: o >= i[0])
lazy = lambda a, b: a
intent = lambda a, b: a if a >= b else b
r = review_spec(weak, lazy, intent, [(2, 9), (9, 2), (5, 5)])
print("Weak specification review")
print(f"  score:         {r['score']}")
print(f"  missing:       {', '.join(r['missing'])}")
print(f"  vague words:   {', '.join(r['ambiguity'])}")
print(f"  counterexample:{r['counterexample']}")
print(f"  verdict:       {r['verdict']}")
print("Lesson: the lazy implementation satisfies every written rule,")
print("so a proof would succeed -- and still return 2 for maximum(2, 9).")
print("Proof quality can never exceed specification quality.")
