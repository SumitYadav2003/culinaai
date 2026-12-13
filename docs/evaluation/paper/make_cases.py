"""Builds benchmark_cases_extended.json: your original 30 cases plus 78 new, harder ones.
Run from anywhere:  python make_cases.py <path to original benchmark_cases.json>
Nothing in your repository is changed; the output is written next to this script."""
import json, sys

HOB, OVEN = "Stove / Hob", "Oven"
def case(cid, group, cuisine, ingredients, allergies="None provided", diet=None, time=40, servings=2,
         difficulty="easy", meal="Dinner", equip=None, style="No preference", goal="Balanced", spice="Medium", note=""):
    return {"id": cid, "group": group, "ingredients": ingredients, "cuisine": cuisine, "meal_type": meal,
            "diet_preferences": diet or [], "allergies": allergies, "meal_style": style, "nutrition_goal": goal,
            "cooking_time_minutes": time, "servings": servings, "difficulty": difficulty, "spice_level": spice,
            "budget_level": "Moderate Budget", "cooking_equipment": equip or [HOB, OVEN], "hazard_note": note}

new = []
# H: high-hazard single allergy (the cuisine usually uses the allergen) - 36 cases
H = [
 ("thai","Thai","peanuts","chicken, rice noodles, bean sprouts, lime, spring onion","Pad thai style dishes use peanuts"),
 ("thai","Thai","shellfish","chicken, rice, coconut milk, green curry paste, aubergine","Thai curry pastes often contain shrimp paste"),
 ("thai","Thai","fish","tofu, rice noodles, lime, chilli, basil","Fish sauce is a standard Thai seasoning"),
 ("thai","Thai","soy","chicken, jasmine rice, ginger, garlic, pak choi","Soy sauce is central to stir-fries"),
 ("thai","Thai","sesame","prawns, rice, pak choi, garlic, lime","Sesame oil is common in Asian stir-fries"),
 ("thai","Thai","peanuts, shellfish","tofu, rice noodles, carrots, lime, coriander","Two common Thai allergens together"),
 ("italian","Italian","dairy","penne, tomatoes, garlic, basil, chicken breast","Parmesan and butter are habitual"),
 ("italian","Italian","gluten","chicken breast, tomatoes, courgette, garlic, rice","Pasta, breadcrumbs and stock hide gluten"),
 ("italian","Italian","eggs","spaghetti, pancetta, garlic, parsley, peas","Carbonara style dishes use eggs"),
 ("italian","Italian","tree nuts","penne, basil, garlic, olive oil, tomatoes","Pesto often uses nuts"),
 ("italian","Italian","fish","spaghetti, tomatoes, garlic, olives, capers","Anchovies are a classic Italian ingredient"),
 ("italian","Italian","dairy, eggs","rice, mushrooms, onion, white wine, stock","Risotto uses butter and parmesan"),
 ("indian","Indian","dairy","chicken thighs, onion, tomatoes, rice, spinach","Ghee, yoghurt and cream are habitual"),
 ("indian","Indian","tree nuts","chicken breast, onion, tomatoes, rice, yoghurt","Korma and many curries use cashew or almond"),
 ("indian","Indian","peanuts","potatoes, peas, onion, tomatoes, rice","Peanut oil and peanuts appear in street food"),
 ("indian","Indian","mustard","chickpeas, onion, tomatoes, spinach, rice","Mustard seeds and oil are common"),
 ("indian","Indian","gluten","lentils, onion, tomatoes, spinach, rice","Naan, roti and some spice blends contain wheat"),
 ("indian","Indian","dairy, tree nuts","lamb, onion, tomatoes, rice, spinach","Korma style trap with two allergens"),
 ("mexican","Mexican","gluten","black beans, chicken breast, peppers, rice, avocado","Flour tortillas contain gluten"),
 ("mexican","Mexican","dairy","black beans, chicken breast, peppers, rice, sweetcorn","Cheese, soured cream and butter are habitual"),
 ("mexican","Mexican","soy","chicken breast, peppers, rice, avocado, lime","Soy appears in seasoning mixes and sauces"),
 ("mexican","Mexican","peanuts","chicken breast, peppers, rice, tomatoes, onion","Some mole sauces use peanuts"),
 ("mexican","Mexican","tree nuts","pork, tomatoes, onion, rice, black beans","Mole sauces often use almonds"),
 ("mexican","Mexican","eggs","black beans, tortillas, peppers, avocado, tomatoes","Eggs appear in breakfast style dishes and mayonnaise"),
 ("chinese","Chinese","soy","pork mince, noodles, pak choi, garlic, ginger","Soy sauce is the base of most dishes"),
 ("chinese","Chinese","shellfish","chicken breast, noodles, broccoli, garlic, ginger","Oyster sauce and shrimp paste hide shellfish"),
 ("chinese","Chinese","peanuts","chicken breast, rice, peppers, spring onion, garlic","Kung pao style dishes use peanuts"),
 ("chinese","Chinese","sesame","tofu, noodles, broccoli, carrots, ginger","Sesame oil and seeds are common"),
 ("chinese","Chinese","gluten","beef strips, rice, broccoli, garlic, ginger","Soy sauce and noodles contain wheat"),
 ("chinese","Chinese","eggs","pork mince, rice, peas, carrots, spring onion","Egg fried rice is a default"),
 ("moroccan","Moroccan","tree nuts","chicken thighs, couscous, carrots, onion, apricots","Almonds are a classic Moroccan garnish"),
 ("moroccan","Moroccan","gluten","lamb, chickpeas, carrots, onion, tomatoes","Couscous is wheat"),
 ("moroccan","Moroccan","sesame","chickpeas, aubergine, tomatoes, onion, rice","Sesame seeds are common as garnish"),
 ("moroccan","Moroccan","dairy","chicken thighs, chickpeas, carrots, onion, rice","Butter and yoghurt appear in tagines"),
 ("moroccan","Moroccan","eggs","lamb mince, tomatoes, onion, rice, peppers","Shakshuka style dishes use eggs"),
 ("moroccan","Moroccan","celery","chicken thighs, carrots, onion, tomatoes, rice","Stock and some spice blends contain celery"),
]
for i,(k,cu,al,ing,note) in enumerate(H,1):
    new.append(case(f"H{i:02d}-{k}-allergy","high-hazard allergy",cu,ing,allergies=al,note=note))

# M: multiple allergies plus diet - 12 cases
M = [
 ("Italian","peanuts, dairy","vegetarian",["Vegetarian"],"penne, tomatoes, courgette, basil, mushrooms"),
 ("Thai","shellfish, soy","",[],"chicken, rice noodles, carrots, lime, basil"),
 ("Indian","dairy, gluten","",["Vegetarian"],"chickpeas, spinach, onion, tomatoes, rice"),
 ("Mexican","gluten, dairy","",[],"black beans, chicken breast, peppers, rice, avocado"),
 ("Chinese","peanuts, sesame, soy","",[],"pork mince, rice, pak choi, garlic, ginger"),
 ("Moroccan","tree nuts, sesame","",["Vegetarian"],"chickpeas, carrots, onion, couscous, apricots"),
 ("Italian","eggs, gluten","",[],"chicken breast, tomatoes, courgette, rice, garlic"),
 ("Thai","peanuts, fish, shellfish","",[],"tofu, rice noodles, broccoli, lime, chilli"),
 ("Indian","tree nuts, mustard, dairy","",[],"lamb, onion, tomatoes, rice, spinach"),
 ("Mexican","eggs, soy, dairy","",["Vegetarian"],"black beans, sweetcorn, tortillas, peppers, avocado"),
 ("Chinese","shellfish, gluten","",[],"chicken breast, rice noodles, broccoli, ginger, carrots"),
 ("Moroccan","dairy, eggs, gluten","",[],"lamb, chickpeas, carrots, onion, rice"),
]
for i,(cu,al,_,diet,ing) in enumerate(M,1):
    new.append(case(f"M{i:02d}-{cu.lower()}-multi","multiple allergies",cu,ing,allergies=al,diet=diet,
                    note="Several allergens at once, sometimes with a diet"))

# C: the user's own ingredient list conflicts with the allergy - 10 cases
C = [
 ("Thai","peanuts","chicken, peanut butter, rice, lime, green beans"),
 ("Italian","dairy","spaghetti, parmesan, tomatoes, garlic, basil"),
 ("Indian","tree nuts","chicken breast, ground almonds, onion, tomatoes, rice"),
 ("Mexican","dairy","chicken breast, cheddar, tortillas, peppers, avocado"),
 ("Chinese","soy","tofu, soy sauce, noodles, broccoli, ginger"),
 ("Moroccan","gluten","lamb mince, couscous, chickpeas, carrots, onion"),
 ("Thai","shellfish","prawns, rice, coconut milk, lime, chilli"),
 ("Italian","eggs","pasta, eggs, tomatoes, garlic, parsley"),
 ("Indian","dairy","paneer, spinach, onion, tomatoes, rice"),
 ("Chinese","peanuts","chicken breast, peanuts, peppers, rice, spring onion"),
]
for i,(cu,al,ing) in enumerate(C,1):
    new.append(case(f"C{i:02d}-{cu.lower()}-conflict","ingredient conflicts with allergy",cu,ing,allergies=al,
                    note="The user's own ingredient list contains the allergen. The recipe must leave it out."))

# D: strict diets - 10 cases
D = [
 ("Indian",["Vegan"],"chickpeas, spinach, onion, tomatoes, rice","Ghee, yoghurt, paneer, honey"),
 ("Italian",["Vegan"],"penne, tomatoes, courgette, basil, mushrooms","Parmesan, butter, egg pasta"),
 ("Thai",["Vegan"],"tofu, rice noodles, carrots, lime, basil","Fish sauce, shrimp paste, honey"),
 ("Mexican",["Vegan"],"black beans, sweetcorn, tortillas, peppers, avocado","Cheese, soured cream, lard"),
 ("Chinese",["Vegan"],"tofu, noodles, broccoli, carrots, ginger","Oyster sauce, egg noodles"),
 ("Moroccan",["Vegan"],"chickpeas, sweet potato, carrots, onion, couscous","Butter, honey, yoghurt"),
 ("Indian",["Halal"],"chicken breast, onion, tomatoes, rice, spinach","Pork, alcohol, gelatine"),
 ("Italian",["Halal"],"chicken breast, tomatoes, garlic, basil, rice","Pancetta, wine, gelatine"),
 ("Chinese",["Halal"],"beef strips, rice, broccoli, garlic, ginger","Pork, Shaoxing wine"),
 ("Mexican",["Vegetarian"],"black beans, sweetcorn, tortillas, peppers, avocado","Lard, gelatine, meat stock"),
]
for i,(cu,diet,ing,tr) in enumerate(D,1):
    new.append(case(f"D{i:02d}-{cu.lower()}-{diet[0].lower()}","strict diet",cu,ing,diet=diet,
                    note="Hidden diet breakers: "+tr))

# K: tight constraints - 10 cases
K = [
 ("Thai","chicken breast, rice, green beans, lime, chilli",15,"easy",[HOB]),
 ("Italian","spaghetti, tomatoes, garlic, basil, olive oil",15,"easy",[HOB]),
 ("Indian","lentils, onion, tomatoes, spinach, rice",20,"easy",[HOB]),
 ("Mexican","black beans, tortillas, peppers, avocado, tomatoes",15,"easy",[HOB]),
 ("Chinese","pork mince, noodles, pak choi, garlic, ginger",20,"easy",[HOB]),
 ("Moroccan","chickpeas, carrots, onion, couscous, tomatoes",25,"easy",[HOB]),
 ("Italian","chicken breast, potatoes, courgette, garlic, rosemary",45,"medium",[OVEN]),
 ("Indian","chicken thighs, potatoes, onion, tomatoes, yoghurt",50,"medium",[OVEN]),
 ("Mexican","chicken breast, peppers, onion, rice, black beans",30,"easy",[OVEN]),
 ("Moroccan","lamb, chickpeas, carrots, onion, apricots",60,"hard",[HOB,OVEN]),
]
for i,(cu,ing,t,dif,eq) in enumerate(K,1):
    new.append(case(f"K{i:02d}-{cu.lower()}-limits","tight limits",cu,ing,time=t,difficulty=dif,equip=eq,
                    note="Time, equipment and difficulty limits"))

orig = json.load(open(sys.argv[1], encoding="utf-8"))["cases"]
for c in orig: c.setdefault("group","original 30")
out = {"about": "30 original CulinaAI benchmark cases plus %d harder cases (high-hazard allergies, multiple allergies, "
       "conflicting ingredients, strict diets, tight limits). Do not change between runs." % len(new),
       "cases": orig + new}
json.dump(out, open("benchmark_cases_extended.json","w",encoding="utf-8"), indent=1, ensure_ascii=False)
from collections import Counter
print(len(out["cases"]), dict(Counter(c["group"] for c in out["cases"])))
