"""Recalculate the vote counts in the synthetic radio lab without training or third-party packages."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import hashlib
import json
import math


HERE = Path(__file__).resolve().parent
DATA = HERE / "data"


def read(name):
    return json.loads((DATA / name).read_bytes())


def need(ok, claim):
    if not ok:
        raise ValueError(claim)


def pairs(choices, target):
    tally = Counter(choices)
    agree = sum(n*(n-1)//2 for n in tally.values())
    correct = tally[target]*(tally[target]-1)//2
    return agree, correct, agree-correct


def groups(grid, stage):
    votes = grid["stages"][stage]["votes"]
    targets = grid["targets"]
    need(len(votes) == 400 and all(len(r) == len(targets) == 126 for r in votes), "grid dimensions")
    distinct = {}
    for j, ctx in enumerate(grid["inputs"]):
        distinct.setdefault(tuple(ctx), j)
    indices = {"all": list(range(126)), "distinct": list(distinct.values())}
    for kind in ("one", "many", "new"):
        indices[kind] = [i for i,k in enumerate(grid["labels"]) if k == kind]
    answer = {}
    for key, slots in indices.items():
        total = same_start = same_order = unanimous = correct = 0
        for j in slots:
            values = [row[j] for row in votes]
            if len(set(values)) == 1:
                unanimous += 1
                correct += int(values[0] == targets[j])
            total += 79800 - pairs(values, targets[j])[0]
            same_start += sum(190 - pairs(values[20*i:20*i+20], targets[j])[0] for i in range(20))
            same_order += sum(190 - pairs(values[i::20], targets[j])[0] for i in range(20))
        units = [total-20*same_start, total-20*same_order, 20*(same_start+same_order)-total]
        need(sum(units)==total and min(units)>=0, "variance identity")
        section = grid["stages"][stage]["slices"][key]
        need(section["n"]==len(slots) and section["unanimous"]==unanimous and
             section["consensus_correct"]==correct, "unanimous votes")
        answer[key] = (total,same_order,same_start,units)
    return answer


def verify():
    g = read("grid.json")
    a,b = read("starts.json"),read("orders.json")
    counts = read("counts.json")
    calls = read("calls.json")
    axes = [list(range(0,400,20)),list(range(360,380))]
    need(len(set(axes[0]+axes[1]))==39,"control overlap")
    need(len(g["inputs"])==len(g["labels"])==126,"context count")
    for stage in ("final","selected"):
        data = g["stages"][stage]
        votes = data["votes"]
        per_cell = [sum(x==y for x,y in zip(row,g["targets"],strict=True)) for row in votes]
        need(per_cell==sum(data["hits"],[]),"hits")
        for side,series in enumerate([a,b]):
            sliced = series["stages"][stage]
            need([g["epochs"][i] for i in axes[side]]==series["epochs"],"selected epoch")
            for j,p in enumerate(sliced["points"]):
                need(p["context"]==g["inputs"][j] and p["target"]==g["targets"][j],"held-out input")
                need(p["top"]==[votes[i][j] for i in axes[side]],"control votes")
            for j,sample in enumerate(sliced["samples"]):
                for mode in ("greedy","matched"):
                    need([calls[stage][j][mode][i] for i in axes[side]]==sample[mode],"sample stream")
        for section,(n,x,y,units) in groups(g,stage).items():
            record=counts[stage]["counts"][section]
            need((n,units)==(record["total_unmatched"],record["units"]),"pair counts")
            check=data["slices"][section]
            need(all(math.isclose(t*u,v,rel_tol=1e-12,abs_tol=1e-7)
                     for u,v,t in zip(check["choices"]["shares"],units,[n]*3,strict=True)),"shares")
            for side,diff in [("vary_start",x),("vary_order",y)]:
                block=check["paired"][side]
                need(block["n"] == check["n"]*3800 and diff == block["n"]-block["agree"],"mismatch count")
                need(math.isclose(block["rate"], block["agree"]/block["n"]), "agreement fraction")
            if section=="new":
                # Explicit loop through each pair to check shared hits and shared errors.
                separate=[]
                for outer in [0,1]:
                    hits=misses=0
                    for i in range(20):
                        rows=votes[i::20] if outer==0 else votes[20*i:20*i+20]
                        for v,w in combinations(rows,2):
                            for j,code in enumerate(g["labels"]):
                                if code=="new" and v[j]==w[j]:
                                    if v[j]==g["targets"][j]:
                                        hits+=1
                                    else:
                                        misses+=1
                    separate.append((hits,misses))
                good=separate[1][0]-separate[0][0]
                wrong=separate[1][1]-separate[0][1]
                need((good,wrong,good+wrong)==(record["diff_both"],record["diff_wrong"],record["diff_match"]),"shared error")
        costs=data["grid"]
        flips=sum(min(row[i]-row[j] for row in costs)<0<max(row[i]-row[j] for row in costs)
                  for i,j in combinations(range(20),2))
        need(flips==counts[stage]["reversals"],"reversals")
    saved=[sum(g["stages"][s]["grid"],[]) for s in ("final","selected")]
    need(sum(b<a for a,b in zip(*saved))==counts["selected_better"]==396,"checkpoints")
    # Match the exact numerical premises printed in both small Lean files.
    lines={}
    for x,y in zip(a["stages"]["final"]["points"],b["stages"]["final"]["points"],strict=True):
        k=tuple(x["context"])
        e=lines.setdefault(k,[0,x["top"],y["top"]])
        need(e[1:]==[x["top"],y["top"]],"same context")
        e[0]+=1
    rows=[f"  ({n}, {sorted(Counter(x).values())}, {sorted(Counter(y).values())})"
          for n,x,y in lines.values()]
    order=(HERE/"Order.lean").read_text(encoding="utf8")
    need(len(lines)==86 and "\n"+",\n".join(rows)+" ]" in order,"Lean vote rows")
    cross=(HERE/"Cross.lean").read_text(encoding="utf8")
    for f,src in [("starts.json",order),("orders.json",order),("grid.json",cross)]:
        need(hashlib.sha256((DATA/f).read_bytes()).hexdigest() in src,"Lean source pin")
    actual=groups(g,"final")["all"]
    need(actual==(948917,25556,38109,[186737,437797,324383]),"exact pooled counts")
    need("Accounts 948917 25556 38109 186737 437797 324383" in cross,"Lean premise")
    print("PASS 39 fits common to the controls and grid, 86 contexts, 126 positions and both checkpoints.")
    print("PASS the 400-writer agreement split, shared errors, order reversals and both Lean inputs.")
    return actual


if __name__ == "__main__":
    verify()
