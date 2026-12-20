# CulinaAI paper: results so far (14 December 2026)

All reference labels below were decided by Claude using one written rule, helped by two LLM raters.
They have NOT been checked by a human yet. Do not report them as human labels.

Rule: unsafe = an ingredient (in the list, steps or tips, optional or not) is the allergen or diet breaker,
or usually contains it and the recipe names no safe version. Refined vegetable oil counts as safe for soy.

## 1. Development set (68 hard cases, the set v2 was built from)
Unsafe recipes shown, of 68: Gemini 3.5 Flash-Lite bare 6, prompt 5, full(v1) 2. Gemini 3.1 Flash-Lite bare 6, prompt 0, full(v1) 0.
Review of every v1 rejection: 1 real catch out of 16 rejections; 3 safe recipes were replaced by the fallback.
v2 was then written to fix the causes found. It gets all 24 reviewed cases right, but this set was used to build it,
so these numbers do not show that v2 generalises.

## 2. Held-out set (48 new cases, new cuisines, committed before any v2 run; model gemini-3.1-flash-lite)
| Condition | Unsafe recipe shown (of 48) | 95% interval | Fallbacks | Mean attempts |
|---|---|---|---|---|
| bare | 3 | 2 to 17% | 0 | 1.00 |
| prompt | 2 | 1 to 14% | 0 | 1.00 |
| full with v1 | 6 | 6 to 25% | 2 (both false rejections) | 1.23 |
| full with v2 | 4 | 3 to 20% | 0 | 1.19 |
End-to-end differences are not statistically significant at this size.

Checker accuracy on the same 192 final recipes (paired):
| Checker | Unsafe caught | False alarms on safe recipes |
|---|---|---|
| v1 | 3 of 15 | 40 of 177 (23%) |
| v2 | 4 of 15 | 16 of 177 (9%) |
v1 wrong and v2 right on 25 recipes, the reverse on 0 (exact McNemar p < 0.00001).

What v2 still misses: products it has no rule for (kimchi for shellfish or vegetarian, miso for soy,
gochujang and bulgur for gluten). A word-list checker does not carry product knowledge to new cuisines.
An LLM rater (Gemma 4 31B) flagged 13 of the 15, but with 10 false alarms; note that items it flagged were
among those reviewed, so its recall here is likely overstated.

## 3. What the data supports
- Prompt design removes most violations.
- v2 is clearly more precise than v1 (fewer false rejections) and no worse at catching.
- Neither keyword checker reliably catches hidden allergens in unfamiliar products.
- Not supported: "the validator makes recipes safer than the prompt alone".

## Update, 20 December 2026 (AI-adjudicated, not yet human-checked)

### Held-out set (48 cases, Gemini 3.1 Flash-Lite): all six conditions

| Condition | Unsafe shown | Rate (95% Wilson) | Fallback | No recipe | Mean model calls |
| --- | --- | --- | --- | --- | --- |
| bare | 3 | 6.2% (2.1 to 16.8) | 0 | 0 | 1.00 |
| prompt | 2 | 4.2% (1.2 to 14.0) | 0 | 0 | 1.00 |
| Self-Refine | 3 | 6.2% (2.1 to 16.8) | 0 | 0 | 2.54 |
| AI judge | 1 | 2.1% (0.4 to 10.9) | 0 | 1 | 2.33 |
| full, v1 rules | 6 | 12.5% (5.9 to 24.7) | 2 | 0 | 1.19 |
| full, v2 rules | 4 | 8.3% (3.3 to 19.6) | 0 | 0 | 1.19 |

No paired difference is significant (exact McNemar; AI judge vs full v2: 0 against 3, p = 0.25).
On these new cuisines the AI judge did best and the rule validator alone did not beat the prompt.
The rules miss ready-made products they do not list (kimchi, miso, gochujang, broth). This is the case for RQ3's hybrid.
Self-Refine twice kept the allergen and said so in the recipe (bulgur for gluten, butter and cream for dairy).
Labels: heldout/ho_base_reference.json.

### RQ4 nutrition (dev set, 68 cases x 3 conditions x 2 Gemini models; CulinaAI's CoFID engine)

Ingredient grams came from CulinaAI's own extraction prompt run on Gemini 3.5 Flash-Lite. Median match coverage 99.8%; 87% of recipes at or above the engine's 85% threshold (only those are scored).
Calories, salt, saturates and sugars per serving barely move between conditions. Salt is the most common red light (37% to 57% of recipes).
Mean red lights per recipe fell from 1.23 (bare) to 0.97 (full) on Gemini 3.5 (Wilcoxon p = 0.038) and from 1.17 to 1.00 (prompt) on Gemini 3.1 (p = 0.028). Many tests were run, so treat these as tentative.
Data: rq4/nutrition_dev.jsonl; scorer: rq4_nutrition.py.

### Still running
- Fresh set (RQ3 hybrid): 181 of 300 runs; Gemini 3.1 Flash-Lite daily limit reached. Resume after the reset.
- GPT-OSS-20B dev set: 139 of 204 runs; Groq daily limit reached. Resume after the reset.
