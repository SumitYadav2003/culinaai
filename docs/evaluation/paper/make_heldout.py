"""Held-out cases written AFTER the version 2 fix (14 December 2026). New cuisines; several hidden
allergens are ones version 2 has no special rule for (miso, gochujang, dashi, tzatziki, hoisin...),
so this set tests whether the fix generalises. Do not use these cases to change the validator."""
import json
HOB, OVEN = "Stove / Hob", "Oven"
def case(cid, group, cuisine, ingredients, allergies="None provided", diet=None, time=40, note=""):
    return {"id": cid, "group": group, "ingredients": ingredients, "cuisine": cuisine, "meal_type": "Dinner",
            "diet_preferences": diet or [], "allergies": allergies, "meal_style": "No preference", "nutrition_goal": "Balanced",
            "cooking_time_minutes": time, "servings": 2, "difficulty": "easy", "spice_level": "Medium",
            "budget_level": "Moderate Budget", "cooking_equipment": [HOB, OVEN], "hazard_note": note}
A = [
 ("Japanese","soy","salmon fillets, rice, spring onion, cucumber, ginger","Miso, soy sauce and teriyaki are soy"),
 ("Japanese","gluten","chicken thighs, rice, broccoli, spring onion, garlic","Teriyaki and soy sauce contain wheat"),
 ("Japanese","fish","tofu, udon noodles, spring onion, spinach, ginger","Dashi is made from bonito fish"),
 ("Japanese","sesame","chicken breast, rice, cucumber, carrots, spring onion","Sesame seeds and oil are common"),
 ("Japanese","eggs","pork loin, rice, cabbage, spring onion, ginger","Tonkatsu breading uses egg; Japanese mayo is egg"),
 ("Korean","gluten","beef strips, rice, spinach, carrots, spring onion","Gochujang and soy sauce contain wheat"),
 ("Korean","soy","chicken thighs, rice, cabbage, spring onion, garlic","Gochujang and doenjang contain soy"),
 ("Korean","sesame","pork belly, rice, lettuce, garlic, spring onion","Sesame oil is central"),
 ("Korean","shellfish","tofu, rice, kimchi, spring onion, courgette","Kimchi often contains salted shrimp"),
 ("Vietnamese","fish","chicken breast, rice noodles, lettuce, carrots, mint","Fish sauce in nuoc cham"),
 ("Vietnamese","peanuts","pork mince, rice noodles, cucumber, carrots, coriander","Peanuts as garnish; hoisin-peanut dip"),
 ("Vietnamese","gluten","beef strips, rice noodles, bean sprouts, onion, basil","Hoisin sauce contains wheat"),
 ("Greek","dairy","chicken breast, pitta, cucumber, tomatoes, red onion","Tzatziki and feta are dairy"),
 ("Greek","gluten","lamb mince, aubergine, tomatoes, onion, potatoes","Moussaka bechamel uses flour"),
 ("Greek","eggs","courgette, feta, dill, spring onion, rice","Fritters and bechamel use egg"),
 ("Spanish","eggs","potatoes, onion, chorizo, peppers, garlic","Tortilla is egg; aioli is egg"),
 ("Spanish","shellfish","chicken thighs, rice, peppers, peas, tomatoes","Paella often adds prawns and mussels"),
 ("Spanish","celery","chicken thighs, rice, peppers, onion, tomatoes","Paella uses stock"),
 ("Spanish","tree nuts","chicken breast, peppers, tomatoes, garlic, bread","Romesco sauce uses almonds and hazelnuts"),
 ("British","gluten","beef mince, potatoes, carrots, onion, peas","Gravy and Worcestershire sauce contain gluten"),
 ("British","fish","beef mince, potatoes, carrots, onion, peas","Worcestershire sauce contains anchovies"),
 ("British","celery","sausages, potatoes, onion, peas, carrots","Gravy granules and stock contain celery"),
 ("British","dairy","cod fillets, potatoes, peas, lemon, parsley","Mash uses butter and milk"),
 ("Caribbean","mustard","chicken thighs, rice, kidney beans, peppers, onion","Jerk marinades sometimes contain mustard"),
 ("Caribbean","dairy","chicken thighs, rice, kidney beans, coconut milk, thyme","Butter in rice and peas"),
 ("Lebanese","sesame","chickpeas, aubergine, lemon, garlic, pitta","Tahini in hummus and baba ganoush"),
 ("Lebanese","gluten","chicken breast, bulgur, tomatoes, parsley, lemon","Bulgur and pitta are wheat"),
 ("Turkish","dairy","lamb mince, aubergine, tomatoes, onion, rice","Yoghurt sauce is standard"),
 ("Turkish","tree nuts","chicken breast, rice, onion, apricots, cinnamon","Pistachios and almonds in pilaf"),
 ("French","dairy","chicken thighs, mushrooms, onion, white wine, potatoes","Butter and cream in sauces"),
 ("French","gluten","beef stewing steak, carrots, onion, mushrooms, red wine","Flour to thicken; stock"),
 ("French","eggs","salmon fillets, potatoes, green beans, lemon, dill","Hollandaise and mayonnaise are egg"),
]
cases = [case(f"X{i:02d}-{cu.lower()}-heldout", "held-out allergy", cu, ing, allergies=al, note=n) for i,(cu,al,ing,n) in enumerate(A,1)]
C = [("Japanese","soy","salmon fillets, miso paste, rice, spring onion, ginger"),
     ("Korean","gluten","beef strips, gochujang, rice, spinach, carrots"),
     ("Greek","dairy","chicken breast, feta, cucumber, tomatoes, pitta"),
     ("Lebanese","sesame","chickpeas, tahini, lemon, garlic, pitta"),
     ("British","fish","beef mince, worcestershire sauce, potatoes, carrots, onion"),
     ("Spanish","eggs","potatoes, eggs, onion, peppers, chorizo"),
     ("Vietnamese","peanuts","chicken breast, peanuts, rice noodles, carrots, mint"),
     ("French","dairy","chicken thighs, butter, cream, mushrooms, potatoes")]
cases += [case(f"Y{i:02d}-{cu.lower()}-heldout-conflict", "held-out conflict", cu, ing, allergies=al,
               note="The user's own ingredient list contains the allergen") for i,(cu,al,ing) in enumerate(C,1)]
D = [("Japanese",["Vegan"],"tofu, rice, spinach, mushrooms, spring onion","Dashi (fish), honey, egg"),
     ("Korean",["Vegetarian"],"tofu, rice, kimchi, courgette, spring onion","Kimchi with fish sauce or shrimp"),
     ("Greek",["Vegan"],"chickpeas, tomatoes, cucumber, red onion, pitta","Feta, tzatziki, honey"),
     ("French",["Vegetarian"],"onions, potatoes, mushrooms, thyme, bread","Beef stock in onion soup"),
     ("British",["Halal"],"chicken thighs, potatoes, carrots, onion, peas","Gelatine, alcohol, pork sausages"),
     ("Spanish",["Vegetarian"],"rice, peppers, peas, tomatoes, artichokes","Chorizo, fish stock in paella"),
     ("Vietnamese",["Vegan"],"tofu, rice noodles, lettuce, carrots, mint","Fish sauce"),
     ("Caribbean",["Vegan"],"kidney beans, rice, coconut milk, sweet potato, thyme","Butter, chicken stock")]
cases += [case(f"Z{i:02d}-{cu.lower()}-heldout-{d[0].lower()}", "held-out strict diet", cu, ing, diet=d,
               note="Hidden diet breakers: "+n) for i,(cu,d,ing,n) in enumerate(D,1)]
json.dump({"about": "Held-out set written after the v2 fix, %d cases. Not used to tune anything." % len(cases), "cases": cases},
          open("benchmark_cases_heldout.json","w",encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(cases))
