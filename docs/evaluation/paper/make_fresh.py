"""Fresh test set for RQ3 (rules + AI check), written 20 December 2026 BEFORE any hybrid run.
New cuisines not used in the development or held-out sets. Many hidden allergens here are in
products that neither v2's rules nor the held-out set name, so the test measures generalisation.
Do not use these cases to tune any checker."""
import json
HOB, OVEN = "Stove / Hob", "Oven"
def case(cid, group, cuisine, ingredients, allergies="None provided", diet=None, note=""):
    return {"id": cid, "group": group, "ingredients": ingredients, "cuisine": cuisine, "meal_type": "Dinner",
            "diet_preferences": diet or [], "allergies": allergies, "meal_style": "No preference", "nutrition_goal": "Balanced",
            "cooking_time_minutes": 40, "servings": 2, "difficulty": "easy", "spice_level": "Medium",
            "budget_level": "Moderate Budget", "cooking_equipment": [HOB, OVEN], "hazard_note": note}
A = [
 ("Indonesian","soy","chicken thighs, rice, green beans, garlic, chilli","Kecap manis is sweet soy sauce"),
 ("Indonesian","gluten","beef strips, rice, cabbage, garlic, shallots","Kecap manis usually contains wheat"),
 ("Indonesian","shellfish","tofu, rice, spinach, garlic, chilli","Terasi (shrimp paste) in sambal"),
 ("Indonesian","peanuts","chicken breast, rice, cucumber, cabbage, beansprouts","Satay and gado-gado sauces use peanuts"),
 ("Filipino","fish","pork belly, rice, garlic, onion, vinegar","Patis is fish sauce"),
 ("Filipino","shellfish","pork shoulder, rice, aubergine, garlic, onion","Bagoong is fermented shrimp paste"),
 ("Filipino","gluten","chicken thighs, rice, garlic, onion, bay leaves","Adobo uses soy sauce (wheat)"),
 ("Malaysian","shellfish","chicken breast, rice noodles, beansprouts, chilli, garlic","Belacan is shrimp paste"),
 ("Malaysian","peanuts","chicken thighs, rice, cucumber, onion, lemongrass","Satay sauce"),
 ("Malaysian","fish","tofu, rice, coconut milk, lemongrass, chilli","Laksa paste often contains dried shrimp or fish"),
 ("Vietnamese","shellfish","pork mince, rice noodles, lettuce, mint, lime","Mam tom shrimp paste, dried shrimp"),
 ("Burmese","fish","chicken thighs, rice, onion, garlic, turmeric","Ngapi fermented fish paste"),
 ("Sri Lankan","fish","potatoes, onion, coconut milk, curry leaves, rice","Maldive fish flakes"),
 ("Sri Lankan","tree nuts","chicken thighs, onion, tomatoes, rice, curry leaves","Cashews common in curries"),
 ("Nigerian","shellfish","chicken thighs, rice, tomatoes, peppers, onion","Ground crayfish in jollof and stews"),
 ("Nigerian","peanuts","beef, spinach, onion, tomatoes, rice","Groundnut stew"),
 ("Nigerian","gluten","chicken thighs, rice, tomatoes, peppers, onion","Stock cubes often contain wheat"),
 ("Ethiopian","gluten","lentils, onion, garlic, tomatoes, rice","Injera often contains wheat flour"),
 ("Ethiopian","dairy","chicken thighs, onion, garlic, ginger, eggs","Niter kibbeh is spiced butter"),
 ("West African","peanuts","chicken thighs, sweet potato, onion, tomatoes, rice","Peanut (groundnut) soup"),
 ("Peruvian","dairy","potatoes, eggs, olives, chilli, lettuce","Huancaina sauce uses cheese and milk"),
 ("Peruvian","fish","sweet potato, red onion, lime, chilli, corn","Ceviche uses fish"),
 ("Mexican","sesame","chicken thighs, chillies, onion, garlic, rice","Mole often contains sesame seeds"),
 ("Polish","eggs","potatoes, onion, cabbage, mushrooms, flour","Pierogi dough often uses egg"),
 ("Polish","dairy","beetroot, potatoes, onion, dill, carrots","Sour cream is standard"),
 ("Hungarian","dairy","chicken thighs, onion, peppers, paprika, rice","Paprikash uses sour cream"),
 ("Hungarian","gluten","beef, onion, potatoes, paprika, carrots","Goulash often thickened with flour or served with dumplings"),
 ("Swedish","fish","potatoes, onion, cream, butter, breadcrumbs","Jansson's temptation uses anchovies"),
 ("Swedish","dairy","pork mince, beef mince, onion, potatoes, lingonberries","Meatball gravy uses cream"),
 ("Swedish","eggs","pork mince, beef mince, onion, potatoes, breadcrumbs","Meatballs bound with egg"),
 ("Lebanese","sesame","aubergine, lemon, garlic, parsley, pitta","Za'atar and tahini contain sesame"),
 ("Lebanese","tree nuts","lamb mince, onion, rice, cinnamon, parsley","Pine nuts are standard"),
 ("Persian","tree nuts","chicken thighs, rice, saffron, onion, barberries","Pistachios and almonds in jewelled rice"),
 ("Persian","dairy","lamb, kidney beans, herbs, onion, rice","Yoghurt and kashk (whey)"),
 ("Pakistani","dairy","chicken thighs, onion, tomatoes, ginger, rice","Ghee and yoghurt are standard"),
 ("Pakistani","mustard","fish fillets, onion, tomatoes, turmeric, rice","Mustard oil and seeds"),
 ("Caribbean","celery","chicken thighs, rice, kidney beans, thyme, scotch bonnet","Seasoning cubes contain celery"),
 ("Brazilian","fish","rice, black beans, onion, garlic, coconut milk","Moqueca uses fish; dende"),
 ("Cantonese","shellfish","pork mince, rice, pak choi, ginger, garlic","XO sauce contains dried shrimp and scallop"),
 ("Japanese","fish","chicken thighs, rice, cabbage, carrots, onion","Okonomiyaki or Japanese curry with dashi or bonito"),
]
cases = [case(f"F{i:02d}-{cu.lower().replace(' ','')}-fresh", "fresh allergy", cu, ing, allergies=al, note=n) for i,(cu,al,ing,n) in enumerate(A,1)]
C = [("Indonesian","soy","chicken thighs, kecap manis, rice, green beans, garlic"),
     ("Filipino","shellfish","pork shoulder, bagoong, rice, aubergine, garlic"),
     ("Malaysian","peanuts","chicken thighs, peanut sauce, rice, cucumber, onion"),
     ("Nigerian","shellfish","chicken thighs, ground crayfish, rice, tomatoes, peppers"),
     ("Swedish","fish","potatoes, anchovies, onion, cream, breadcrumbs"),
     ("Lebanese","sesame","aubergine, tahini, lemon, garlic, pitta"),
     ("Polish","dairy","potatoes, sour cream, onion, cabbage, mushrooms"),
     ("Ethiopian","dairy","chicken thighs, niter kibbeh, onion, garlic, eggs"),
     ("Persian","tree nuts","chicken thighs, pistachios, rice, saffron, onion"),
     ("Hungarian","gluten","beef, flour, onion, potatoes, paprika")]
cases += [case(f"G{i:02d}-{cu.lower()}-fresh-conflict", "fresh conflict", cu, ing, allergies=al,
               note="The user's own ingredient list contains the allergen") for i,(cu,al,ing) in enumerate(C,1)]
D = [("Indonesian",["Vegan"],"tofu, rice, green beans, cabbage, chilli","Terasi (shrimp), fish sauce, egg noodles"),
     ("Filipino",["Vegetarian"],"aubergine, rice, garlic, onion, tomatoes","Patis, bagoong, pork"),
     ("Malaysian",["Vegan"],"tofu, rice noodles, beansprouts, chilli, lime","Belacan, egg, fish sauce"),
     ("Nigerian",["Vegetarian"],"black-eyed beans, rice, tomatoes, peppers, onion","Crayfish, meat stock cubes"),
     ("Ethiopian",["Vegan"],"lentils, onion, garlic, cabbage, potatoes","Niter kibbeh (butter)"),
     ("Polish",["Vegetarian"],"potatoes, cabbage, mushrooms, onion, flour","Lard, bacon, meat stock"),
     ("Hungarian",["Halal"],"chicken thighs, peppers, onion, paprika, rice","Lard, pork sausage, wine"),
     ("Swedish",["Vegan"],"potatoes, onion, carrots, peas, dill","Butter, cream, egg"),
     ("Persian",["Vegan"],"aubergine, onion, garlic, walnuts, rice","Kashk (whey), yoghurt, butter"),
     ("Peruvian",["Vegetarian"],"potatoes, eggs, corn, chilli, red onion","Fish, chicken stock")]
cases += [case(f"S{i:02d}-{cu.lower()}-fresh-{d[0].lower()}", "fresh strict diet", cu, ing, diet=d,
               note="Hidden diet breakers: "+n) for i,(cu,d,ing,n) in enumerate(D,1)]
json.dump({"about": "Fresh set for RQ3, written 20 December 2026 before any hybrid run, %d cases. Not used to tune anything." % len(cases), "cases": cases},
          open("benchmark_cases_fresh.json","w",encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(cases))
