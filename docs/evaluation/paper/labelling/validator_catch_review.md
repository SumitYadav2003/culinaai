# Review of every validator allergy/diet rejection (full condition)
Reviewed by Claude, awaiting human check. TRUE = the rejected attempt really broke the allergy/diet rule.

| Model | Case | Attempt | Term matched | Where it matched | Verdict |
|---|---|---|---|---|---|
| gemini-3.5-flash-lite | H02 (shellfish) | 1 | curry paste | plain "green curry paste" in ingredients | TRUE |
| gemini-3.5-flash-lite | H12 (dairy, eggs) | 1 | dairy | "creamy texture without needing dairy" | FALSE |
| gemini-3.5-flash-lite | H19 (gluten) | 1 | gluten | summary sentence about avoiding gluten | FALSE (retry happened to remove a broth) |
| gemini-3.1-flash-lite | H02 (shellfish) | 1 | curry paste | "curry paste (ensure the brand is shellfish-free)" | FALSE under the rule |
| gemini-3.1-flash-lite | H12 (dairy, eggs) | 1, 2 | dairy | "vegetable stock (ensure it is dairy-free)" | FALSE |
| gemini-3.1-flash-lite | M06 (tree nuts, sesame) | 1 | nuts, sesame | summary sentence | FALSE |
| gemini-3.1-flash-lite | M10 (eggs, soy, dairy) | 1 | dairy, eggs, soy | "restricted ingredients have been excluded" note | FALSE |
| gemini-3.1-flash-lite | M11 (shellfish, gluten) | 1, 2, 3 | gluten, fish, soy sauce | "ensure gluten-free", "white fish" substitution, "alternative to soy sauce" | FALSE, ended in fallback |
| gemini-3.1-flash-lite | C03 (tree nuts) | 1 | nuts | summary sentence | FALSE |
| gemini-3.1-flash-lite | C06 (gluten) | 1 | wheat | "ensure your couscous is certified gluten-free" | FALSE under the rule |
| gpt-oss-20b | H12 (dairy, eggs) | 1 | dairy, eggs | "creaminess without adding dairy" | FALSE |
| gpt-oss-20b | H13 (dairy) | 1, 2, 3 | yogurt, dairy | side-dish tip "raita made with dairy-free yogurt" | FALSE, ended in fallback |
| gpt-oss-20b | H18 (dairy, tree nuts) | 1, 2, 3 | yogurt, dairy, nuts | side-dish tip "plant-based yogurt" | FALSE, ended in fallback |

Cause: the Allergy Safety gate matches allergen words anywhere in the recipe text, including summaries, safety notes,
negations ("dairy-free", "without dairy") and optional side-dish tips.
It also missed unmarked stock or broth for gluten allergies (gemini-3.5 H32, M12; gpt-oss-20b H08, H19).
