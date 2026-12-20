"""
Version 2 of the allergy and diet gates (paper experiments, December 2026).

Why it exists: a review of every Allergy Safety rejection in the paper benchmark found that
version 1 read the whole recipe text. It failed safe recipes because of summaries, safety notes
("ensure it is dairy-free"), negations it did not recognise ("without adding dairy") and optional
side-dish tips ("raita made with plant-based yogurt"). It also missed ready-made stock and broth
for gluten and celery allergies, because "stock" was alert-only and "broth" was not listed.

Version 2 changes three things and keeps everything else from version 1:
1. Scope: only the ingredient list and the cooking steps are checked. Descriptions, summaries,
   notes, allergy notes, tips, pairings, substitutions, storage and cost are ignored. If no
   ingredient section can be found, the whole text is checked, as in version 1.
2. Wording: plant-based names ("coconut milk", "dairy-free yogurt") are removed before the
   allergy check unless they contain one of the user's own allergens ("peanut butter" stays for a
   peanut allergy), and more negation phrases are recognised ("without adding", "without needing").
3. Hidden products: stock, broth and bouillon count for gluten and celery allergies. A hidden
   product is accepted when one of its mentions names a safe version ("gluten-free stock",
   "curry paste (ensure the brand is shellfish-free)", "homemade broth").
"""
import re
from typing import Dict, List

# Sections that tell the cook what to use: always checked. Tips, pairings and substitutions stay in,
# because "Garnish with toasted almonds" in a tip still puts the allergen on the plate.
HEADING_KEEP = ("ingredients", "ingredient list", "what you need", "you will need", "for the", "steps", "step",
                "cooking steps", "instructions", "method", "directions", "preparation", "how to make",
                "tip", "tips", "chef", "pairing", "serving suggestion", "serve with", "to serve", "garnish",
                "substitution", "swaps", "variation", "optional")
# Sections that only describe or reassure: not checked.
HEADING_DROP = ("recipe title", "title", "short description", "description", "match summary", "summary",
                "overview", "about", "why this", "note", "notes", "important", "allergy", "allergies", "diet",
                "dietary", "safety", "storage", "estimated cost", "cost", "budget", "nutrition",
                "cooking time", "prep time", "total time", "time", "servings", "serves", "difficulty",
                "equipment", "cuisine", "meal", "yield", "spice level")

EXTRA_FILLER = {"adding", "added", "using", "used", "needing", "need", "requiring", "including", "relying", "on",
                "heavy", "real", "regular", "traditional", "any", "the", "need", "for"}

# Extra hidden products for version 2: allergen word -> products that usually contain it.
# Added 21 December 2026, before any run on the main test set, so the named-allergen gate covers all
# 14 allergens in UK food law (FSA, "14 allergens"). Entries come from the FSA's own examples and
# common names for the same foods; none was taken from a test result. These add to ALLERGY_SYNONYMS.
V2_EXTRA_SYNONYMS = {
    "celery": ["celery", "celeriac", "celery salt", "celery seed", "celery seeds"],
    "lupin": ["lupin", "lupine", "lupin flour", "lupini"],
    "mollusc": ["mollusc", "molluscs", "mussel", "mussels", "oyster", "oysters", "clam", "clams", "scallop",
                "scallops", "squid", "calamari", "octopus", "cuttlefish", "cockle", "cockles", "whelk", "whelks",
                "snail", "snails", "escargot", "oyster sauce"],
    "crustacean": ["crustacean", "crustaceans", "prawn", "prawns", "shrimp", "crab", "lobster", "crayfish",
                   "langoustine", "langoustines", "scampi", "shrimp paste"],
    "shellfish": ["crayfish", "langoustine", "scampi", "clam", "clams", "scallop", "scallops", "squid",
                  "calamari", "octopus", "cockle", "cockles", "mussel", "shrimp paste"],
    "sulphite": ["sulphite", "sulphites", "sulfite", "sulfites", "sulphur dioxide", "sulfur dioxide", "wine",
                 "wine vinegar", "dried apricot", "dried apricots"],
    "sulfite": ["sulphite", "sulphites", "sulfite", "sulfites", "sulphur dioxide", "sulfur dioxide", "wine",
                "wine vinegar", "dried apricot", "dried apricots"],
    "gluten": ["spelt", "couscous", "bulgur", "bulgar", "seitan", "farro", "freekeh", "durum", "oats", "panko",
               "udon", "egg noodles", "pitta", "naan"],
    "wheat": ["wheat", "flour", "bread", "pasta", "spelt", "couscous", "bulgur", "seitan", "semolina", "durum",
              "panko", "udon", "egg noodles", "pitta", "naan"],
    "fish": ["sardine", "sardines", "trout", "haddock", "tilapia", "hake", "pollock", "fish sauce", "bonito"],
    "dairy": ["buttermilk", "kefir", "creme fraiche", "crème fraîche", "mascarpone", "ricotta", "feta",
              "parmesan", "mozzarella", "halloumi"],
    "milk": ["milk", "cheese", "butter", "cream", "yogurt", "yoghurt", "ghee", "whey", "paneer", "buttermilk",
             "feta", "parmesan", "mozzarella", "halloumi"],
    "egg": ["meringue", "aioli"],
    "nut": ["macadamia", "macadamias", "brazil nut", "brazil nuts", "marzipan", "praline", "frangipane"],
    "peanut": ["monkey nuts"],
    "soy": ["miso", "tamari", "natto", "soybean", "soybeans", "soya beans"],
    "sesame": ["sesame seeds", "halva", "halvah", "gomasio"],
    "mustard": ["mustard oil", "dijon"],
}

V2_HIDDEN = {
    "gluten": ["stock", "broth", "bouillon", "stock cube", "stock pot", "gravy"],
    "wheat": ["stock", "broth", "bouillon", "stock cube", "stock pot", "gravy"],
    "celery": ["stock", "broth", "bouillon", "stock cube", "stock pot", "gravy"],
}

SAFE_VERSION = re.compile(
    r"(gluten|wheat|celery|dairy|milk|egg|soy|soya|sesame|peanut|nut|fish|shellfish|crustacean|shrimp|mustard|lupin|mollusc|sulphite|sulfite)"
    r"\s*-?\s*free|certified|homemade|home-made|tamari|vegan|vegetarian|plant-based|allergen-free|safe "
    r"|coconut aminos|check (?:the )?label|ensure", re.IGNORECASE)

DAIRY_WORDS = {"milk", "butter", "cream", "yoghurt", "yogurt", "cheese", "mayonnaise", "mayo", "dairy"}


def _is_bullet(stripped: str) -> bool:
    return bool(re.match(r"^([-*•]\s|\d+[.)]\s)", stripped))


def _heading_kind(line: str):
    """'keep', 'drop' or None (not a heading)."""
    stripped = line.strip()
    if not stripped or _is_bullet(stripped):
        return None
    plain = re.sub(r"[*#_`>|]", "", stripped).strip().lower()
    plain = re.sub(r"\s+", " ", plain)
    is_md_heading = stripped.startswith("#")
    short = len(plain) <= 45
    if not (is_md_heading or (short and (plain.endswith(":") or stripped.startswith("**") or plain.isupper()
                                         or stripped.upper() == stripped))):
        return None
    words = plain.rstrip(":").strip()
    if any(words.startswith(k) for k in HEADING_KEEP):
        return "keep"
    if any(words.startswith(k) for k in HEADING_DROP):
        return "drop"
    return "drop" if is_md_heading else None


def cooking_text(recipe_text: str) -> str:
    """Ingredients, steps, tips, pairings and substitutions. Whole text when none of them is found."""
    recipe_text = re.sub("[\u2010-\u2015\u2212]", "-", str(recipe_text or ""))
    kept, current, found_keep = [], None, False
    for line in recipe_text.splitlines():
        kind = _heading_kind(line)
        if kind == "keep":
            current, found_keep = "keep", True
            continue
        if kind == "drop":
            current = "drop"
            continue
        if current == "keep":
            kept.append(line)
    return "\n".join(kept) if found_keep and kept else recipe_text


def remove_plant_names(text: str, allergy_terms: List[str], plant_names: List[str]) -> str:
    """Drop 'coconut milk' style names unless they contain one of the user's non-dairy allergens."""
    lowered = text.lower()
    own = {t for t in allergy_terms if t not in DAIRY_WORDS}
    for name in sorted(plant_names, key=len, reverse=True):
        if any(re.search(r"(?<![a-z])" + re.escape(t) + r"(?![a-z])", name) for t in own):
            continue
        lowered = re.sub(r"(?<![a-z0-9])" + re.escape(name) + r"(?![a-z0-9])", " ", lowered)
    return lowered


def _word_in(small: str, big: str) -> bool:
    return re.search(r"(?<![a-z])" + re.escape(small) + r"(?![a-z])", big) is not None


def expand_allergy_terms_v2(allergies: List[str], synonyms_map: Dict[str, List[str]], normalize) -> List[str]:
    """Like version 1, but an allergy and a synonym group must match as whole words, so a
    shellfish allergy no longer pulls in every fish word ("fish" is inside "shellfish")."""
    merged = {k: list(v) for k, v in synonyms_map.items()}
    for key, extra in V2_EXTRA_SYNONYMS.items():
        merged[key] = sorted(set(merged.get(key, [])) | set(extra))
    synonyms_map = merged
    terms = set()
    for allergy in allergies:
        clean = normalize(allergy)
        if not clean:
            continue
        forms = {clean, clean[:-1] if clean.endswith("s") else clean + "s"}
        terms.update(forms)
        if not clean.endswith("s"):
            terms.add(clean + "es")
        for key, synonyms in synonyms_map.items():
            if any(_word_in(key, f) or _word_in(f, key) for f in forms):
                for syn in synonyms:
                    s_clean = normalize(syn)
                    terms.add(s_clean)
                    terms.add(s_clean[:-1] if s_clean.endswith("s") else s_clean + "s")
    return sorted(t for t in terms if t)


def v2_hidden_products(allergies: List[str]) -> List[str]:
    products = set()
    for allergy in allergies:
        for key, items in V2_HIDDEN.items():
            if key in allergy:
                products.update(items)
    return sorted(products)


def unsafe_hidden_products(text: str, products: List[str]) -> List[str]:
    """Products present in the text with no mention naming a safe version."""
    unsafe = []
    lines = text.lower().splitlines()
    for product in products:
        pattern = re.compile(r"(?<![a-z0-9])" + re.escape(product) + r"s?(?![a-z0-9])")
        hits = [line for line in lines if pattern.search(line)]
        if not hits:
            continue
        if product in ("stock", "broth") and all(re.search(r"stock cube|stock pot", h) and product == "stock" for h in hits):
            continue  # judged as "stock cube" instead
        if any(SAFE_VERSION.search(h) for h in hits):
            continue
        unsafe.append(product)
    return unsafe


def allergy_conflicts_v2(allergies: List[str], recipe_text: str, base_terms: List[str], hidden: List[str],
                         plant_names: List[str], find_unsafe) -> Dict[str, List[str]]:
    text = cooking_text(recipe_text)
    text = remove_plant_names(text, base_terms, plant_names)
    all_hidden = sorted(set(hidden) | set(v2_hidden_products(allergies)))
    word_terms = [t for t in base_terms if t not in all_hidden]
    direct = find_unsafe(text, word_terms, extra_filler=EXTRA_FILLER)
    hidden_found = unsafe_hidden_products(text, all_hidden)
    return {"direct": direct, "hidden": hidden_found}


def diet_text_v2(recipe_text: str) -> str:
    return cooking_text(recipe_text)
