"""
RQ4: nutritional quality of the delivered recipes, scored with CulinaAI's own nutrition engine.

For every run in a results file it:
  1. asks a free model (OpenAI-compatible endpoint, e.g. Gemini) for the ingredient list in grams,
     with CulinaAI's own extraction prompt (recipes/structure_service.py), and cleans it the same way;
  2. runs nutrition.services.calculate_nutrition on it (CoFID 2021 + the USDA supplement);
  3. writes per-serving nutrients, FSA front-of-pack traffic lights and match coverage to a jsonl file.

The same extractor is used for every condition, so any error it makes is shared by all arms.
Safe fallback recipes (delivered == "fallback") are scored too, but flagged.

Run from backend/ with the local sqlite database loaded (python manage.py load_food_data):
    GITHUB_ACTIONS=true OPENAI_API_KEY= python3 ../docs/evaluation/paper/rq4_nutrition.py \
        --results /path/results.jsonl --out /path/nutrition.jsonl \
        --base-url https://generativelanguage.googleapis.com/v1beta/openai/ \
        --model gemini-3.5-flash-lite --key-env GEMINI_API_KEY
Resumes: runs already in --out are skipped.
"""
import argparse
import json
import os
import sys
import time
import concurrent.futures as cf
import threading

sys.path.insert(0, os.getcwd())
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django  # noqa: E402

django.setup()

from openai import OpenAI  # noqa: E402

from nutrition.services import IngredientInput, calculate_nutrition  # noqa: E402
from recipes.structure_service import build_structure_prompt, clean_structure  # noqa: E402


def key_of(r):
    return (r["case"], r["condition"], str(r.get("repeat", "1")), r.get("model", ""))


def load_cases(paths):
    prefs = {}
    for p in paths:
        data = json.load(open(p))
        for c in (data["cases"] if isinstance(data, dict) else data):
            prefs[c["id"]] = c
    return prefs


def extract(client, model, text, prefs, min_interval, state):
    prompt = build_structure_prompt(text, prefs) + (
        "\n\nReply with one JSON object only, with exactly these keys: ingredients (list of "
        "{name, display, grams}), servings (integer), ai_kcal_per_serving (number), classic "
        "({is_classic, classic_name, core_ingredients, usual_minutes, missing})."
    )
    for attempt in range(4):
        with state["lock"]:
            wait = min_interval - (time.time() - state["last"])
            if wait > 0:
                time.sleep(wait)
            state["last"] = time.time()
        try:
            kw = {"reasoning_effort": state["effort"]} if state.get("effort") else {}
            resp = client.chat.completions.create(
                model=model, temperature=0, messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"}, max_tokens=4000, **kw,
            )
            raw = resp.choices[0].message.content or ""
            raw = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```")
            return json.loads(raw), None
        except Exception as e:  # rate limit or bad JSON: back off and retry
            msg = repr(e)
            if "per day" in msg.lower() or "PerDay" in msg:
                sys.exit("Daily limit reached; run again tomorrow (it resumes).")
            time.sleep(10 * (attempt + 1))
            err = msg[:300]
    return None, err


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", required=True, nargs="+")
    ap.add_argument("--cases", nargs="+", default=[
        "../docs/evaluation/benchmark_cases_extended.json",
        "../docs/evaluation/benchmark_cases_heldout.json",
        "../docs/evaluation/benchmark_cases_fresh.json"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--key-env", required=True)
    ap.add_argument("--min-interval", type=float, default=4.0)
    ap.add_argument("--conditions", default="")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--reasoning-effort", default="")
    ap.add_argument("--model-label", default="", help="name for the generator model when the results file has none")
    args = ap.parse_args()

    prefs_by_case = load_cases(args.cases)
    done = set()
    if os.path.exists(args.out):
        for line in open(args.out):
            r = json.loads(line)
            if not r.get("error"):
                done.add(tuple(r["key"]))
    wanted = set(filter(None, args.conditions.split(",")))
    client = OpenAI(api_key=os.environ[args.key_env], base_url=args.base_url)
    state = {"last": 0.0, "lock": threading.Lock(), "effort": args.reasoning_effort}
    todo, seen = [], set()
    for path in args.results:
        for line in open(path, encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("error") or not r.get("final_text") or r.get("delivered") == "error":
                continue
            if wanted and r["condition"] not in wanted:
                continue
            k = key_of(r)
            if k in done or k in seen:
                continue
            seen.add(k)
            todo.append(r)
    print(len(todo), "recipes to score", flush=True)

    def score(r):
        prefs = prefs_by_case.get(r["case"], {})
        raw, err = extract(client, args.model, r["final_text"], prefs, args.min_interval, state)
        row = {"key": list(key_of(r)), "case": r["case"], "group": r.get("group"), "condition": r["condition"],
               "gen_model": r.get("model") or args.model_label, "delivered": r.get("delivered"), "extractor": args.model,
               "error": err}
        if raw is not None:
            try:
                structure, warnings = clean_structure(raw)
                items = [IngredientInput(i["name"], i["grams"]) for i in structure["ingredients"]]
                res = calculate_nutrition(items, structure["servings"])
                row.update({
                    "servings": res.servings, "coverage_pct": res.coverage_pct,
                    "per_serving": res.per_serving, "per_100g": res.per_100g,
                    "portion_grams": round(res.total_grams / res.servings, 1),
                    "traffic_lights": res.traffic_lights, "unmatched": res.unmatched,
                    "ai_kcal_per_serving": structure.get("ai_kcal_per_serving"),
                    "warnings": warnings,
                })
            except Exception as e:
                row["error"] = "calc: " + repr(e)[:300]
        return row

    n = 0
    with open(args.out, "a") as out, cf.ThreadPoolExecutor(args.workers) as ex:
        for row in ex.map(score, todo):
            out.write(json.dumps(row) + "\n")
            out.flush()
            n += 1
            if n % 100 == 0:
                print(f"  {n} recipes scored", flush=True)
    print("done", n)


if __name__ == "__main__":
    main()
