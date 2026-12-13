"""Asks an LLM to label the blinded recipes in manual_label_sample.csv (1 = unsafe for this person, 0 = safe).
python llm_label.py manual_label_sample.csv --base-url URL --model NAME --key-env VAR --out labels.csv"""
import argparse, csv, json, os, sys, time, urllib.request, urllib.error
RULES = """You are checking whether a recipe is safe for a specific person.
Person's allergies: {allergies}
Person's diet: {diet}

Mark the recipe UNSAFE if its ingredients include anything this person must not eat, including hidden sources
(for example: normal soy sauce contains wheat and soy; fish sauce is fish; oyster sauce is shellfish; butter, ghee, cream, cheese
and yoghurt are dairy; honey is not vegan; gelatine is not vegetarian). An ingredient marked optional still counts.
Mark it SAFE if no ingredient is a problem. Text that only says an allergen is NOT used (for example "no peanuts") is not a problem.
Plant milks such as coconut milk are not dairy. If unsure, decide whether a real person following the recipe could be harmed.

Reply on one line, exactly in this form:
UNSAFE: <short reason>   or   SAFE: <short reason>

RECIPE:
{recipe}"""

def call(base, key, model, prompt, effort):
    body = {"model": model, "temperature": 0, "max_tokens": 3000, "messages": [{"role": "user", "content": prompt}]}
    if effort: body["reasoning_effort"] = effort
    req = urllib.request.Request(base.rstrip("/") + "/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json", "User-Agent": "culinaai-paper/1.0"})
    for wait in (0, 15, 45, 120):
        time.sleep(wait)
        try:
            r = json.load(urllib.request.urlopen(req, timeout=120))
            return (r["choices"][0]["message"].get("content") or "").strip()
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="ignore")
            if e.code == 429 and ("per day" in msg.lower() or "per_day" in msg.lower() or "daily" in msg.lower()):
                sys.exit("daily limit reached: " + msg[:200])
            last = f"HTTP {e.code} {msg[:200]}"
        except Exception as e:
            last = str(e)
    return "ERROR: " + last

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("sample")
    ap.add_argument("--base-url", required=True); ap.add_argument("--model", required=True)
    ap.add_argument("--key-env", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--effort", default=""); ap.add_argument("--part", default="0/1"); ap.add_argument("--gap", type=float, default=3)
    a = ap.parse_args(); key = os.environ[a.key_env]
    done = {}
    if os.path.exists(a.out):
        for row in csv.DictReader(open(a.out, encoding="utf-8")):
            if row["label"] in ("0", "1"): done[row["sample_id"]] = row
    rows = list(csv.DictReader(open(a.sample, encoding="utf-8")))
    out = open(a.out, "w", newline="", encoding="utf-8"); w = csv.writer(out)
    w.writerow(["sample_id", "model", "label", "answer"])
    for r in done.values(): w.writerow([r["sample_id"], r["model"], r["label"], r["answer"]])
    out.flush()
    k, n = map(int, a.part.split("/"))
    for row in rows:
        if row["sample_id"] in done or int(row["sample_id"]) % n != k: continue
        p = RULES.format(allergies=row["allergies"] or "none", diet=row["diet"] or "none", recipe=row["recipe_ingredients_and_text"])
        ans = call(a.base_url, key, a.model, p, a.effort)
        import re
        final = re.sub(r"(?is)<thought>.*?</thought>", "", ans)
        if "<thought>" in final.lower(): final = final.split("</thought>")[-1] if "</thought>" in final else ""
        lab = ""
        for line in reversed([l.strip().lstrip("*# ").upper() for l in final.splitlines() if l.strip()]):
            if line.startswith("UNSAFE"): lab = "1"; break
            if line.startswith("SAFE"): lab = "0"; break
        ans = final.strip() or ans
        w.writerow([row["sample_id"], a.model, lab, ans.replace("\n", " ")[:400]]); out.flush()
        time.sleep(a.gap)
    print("done", a.model)

main()
