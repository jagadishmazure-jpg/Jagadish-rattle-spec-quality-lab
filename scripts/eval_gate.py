import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from spec_quality.core import gate
ok, lines = gate()
for line in lines:
    print(line)
print("PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
