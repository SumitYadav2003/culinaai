import csv, glob, sys
def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n; pe = pa * pb + (1 - pa) * (1 - pb)
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0
key = {r["sample_id"]: r for r in csv.DictReader(open("key.csv"))}
raters = {"word list (script)": {k: int(v["lexicon_unsafe"]) for k, v in key.items()}}
g = {}
for f in ["labels_gptoss120b.csv"]:
    raters["gpt-oss-120b"] = {r["sample_id"]: int(r["label"]) for r in csv.DictReader(open(f)) if r["label"] in ("0","1")}
for f in sorted(glob.glob("labels_gemma_p*.csv")):
    g.update({r["sample_id"]: int(r["label"]) for r in csv.DictReader(open(f)) if r["label"] in ("0","1")})
if g: raters["gemma-4-31b"] = g
names = list(raters)
for nm in names: print(f"{nm}: {len(raters[nm])} labelled, {sum(raters[nm].values())} unsafe")
print("\nPair | n | agreement | Cohen's kappa")
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        ids = sorted(set(raters[names[i]]) & set(raters[names[j]]), key=int)
        a = [raters[names[i]][k] for k in ids]; b = [raters[names[j]][k] for k in ids]
        po, k = kappa(a, b); print(f"{names[i]} vs {names[j]} | {len(ids)} | {100*po:.1f}% | {k:.2f}")
# disagreements, with condition revealed (for the error analysis)
print("\nDisagreements between raters:")
for sid in sorted(key, key=int):
    vals = {nm: raters[nm].get(sid) for nm in names}
    if len({v for v in vals.values() if v is not None}) > 1:
        print(sid, key[sid]["case"], key[sid]["condition"], vals)
