"""Produce the offline teaching page. Recalculate the two control slices from the full grid."""
from pathlib import Path
import json
import sys
from collections import Counter

HERE = Path(__file__).resolve().parent
def read(name):
    return json.loads((HERE / "data" / (name+".json")).read_bytes())


def build():
    g, counts, calls = map(read, ["grid", "counts", "calls"])
    unique = {}
    for i, ctx in enumerate(g["inputs"]):
        unique.setdefault(tuple(ctx), i)
    data = dict(prompts=g["prompts"],epochs=g["epochs"],stages={})
    for name, study in g["stages"].items():
        rates = {}
        for key, slots in [("all",range(126)),("distinct",list(unique.values()))]:
            def total(axis):
                return sum(n*(n-1)//2 for j in slots
                           for n in Counter(study["votes"][i][j] for i in axis).values())
            rates[key] = [total(range(0,400,20)),total(range(360,380))]
        data["stages"][name] = dict(grid=study["grid"],hits=study["hits"],
            groups=rates,slices=study["slices"],samples=calls[name],reversals=counts[name]["reversals"])
    template=(HERE/"radio.html.in").read_text(encoding="utf8")
    if template.count("@@RECORDS@@") != 1:
        raise ValueError("Unexpected template")
    raw=json.dumps(data, allow_nan=False, separators=(",",":")).replace("<",r"\u003c")
    return template.replace("@@RECORDS@@",raw).encode()


if __name__=="__main__":
    out=build()
    if sys.argv[1:]==["--check"]:
        if out!=(HERE/"index.html").read_bytes():
            raise SystemExit("Rebuilt panel differs")
        print("Matched all panel data and page bytes.")
    elif len(sys.argv)==1:
        sys.stdout.buffer.write(out)
    else:
        raise SystemExit("Use --check or redirect output to a new HTML file.")
