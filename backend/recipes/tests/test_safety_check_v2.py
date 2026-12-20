from django.test import SimpleTestCase

from recipes import recipe_quality_engine as engine


def recipe(ingredients, extra=""):
    return (
        "RECIPE TITLE:\nTest dish\n\nSHORT DESCRIPTION:\nA dairy-free, nut-free, gluten-free dinner.\n\n"
        "INGREDIENTS WITH QUANTITIES:\n" + "\n".join(f"- {item}" for item in ingredients) +
        "\n\nSTEPS:\n1. Cook everything on the hob for 20 minutes.\n" + extra
    )


class SafetyCheckV2Tests(SimpleTestCase):
    def setUp(self):
        self.old = engine.SAFETY_CHECK_VERSION
        engine.SAFETY_CHECK_VERSION = "v2"

    def tearDown(self):
        engine.SAFETY_CHECK_VERSION = self.old

    def allergy_ok(self, allergies, text):
        return engine.check_allergy_safety({"allergies": allergies}, text)["passed"]

    def test_description_and_notes_are_not_read(self):
        text = recipe(["200g rice", "1 onion"], "\nALLERGY AND DIET NOTES:\nNo milk, butter or cheese is used.\n")
        self.assertTrue(self.allergy_ok("dairy", text))

    def test_plant_based_yogurt_in_a_pairing_is_fine_for_dairy(self):
        text = recipe(["300g chicken", "1 onion"], "\nPAIRING SUGGESTIONS:\n- A cucumber raita made with plant-based yogurt.\n")
        self.assertTrue(self.allergy_ok("dairy", text))

    def test_without_adding_dairy_is_a_negation(self):
        text = recipe(["200g arborio rice", "250g mushrooms"], "2. Stir well for a creamy texture without adding dairy.\n")
        self.assertTrue(self.allergy_ok("dairy", text))

    def test_a_tip_that_adds_the_allergen_still_fails(self):
        text = recipe(["300g chicken", "1 onion"], "\nCHEF TIPS:\nGarnish with toasted almonds.\n")
        self.assertFalse(self.allergy_ok("tree nuts", text))

    def test_unmarked_stock_fails_for_gluten_and_celery(self):
        text = recipe(["300ml water or chicken stock", "200g rice"])
        self.assertFalse(self.allergy_ok("gluten", text))
        self.assertFalse(self.allergy_ok("celery", text))
        self.assertFalse(self.allergy_ok("gluten", recipe(["2 cups water or vegetable broth", "rice"])))

    def test_gluten_free_stock_passes(self):
        self.assertTrue(self.allergy_ok("gluten", recipe(["300ml gluten-free vegetable stock", "200g rice"])))

    def test_stock_is_fine_for_other_allergies(self):
        self.assertTrue(self.allergy_ok("eggs", recipe(["300ml vegetable stock", "200g rice"])))

    def test_curry_paste_needs_a_safe_version_for_shellfish(self):
        self.assertFalse(self.allergy_ok("shellfish", recipe(["2 tbsp green curry paste", "400ml coconut milk"])))
        self.assertTrue(self.allergy_ok(
            "shellfish", recipe(["2 tbsp green curry paste (ensure the brand is shellfish-free)", "400ml coconut milk"])))

    def test_shellfish_allergy_does_not_ban_fish(self):
        self.assertTrue(self.allergy_ok("shellfish", recipe(["2 white fish fillets", "200g rice"])))
        self.assertFalse(self.allergy_ok("shellfish", recipe(["200g prawns", "200g rice"])))

    def test_peanut_butter_still_fails_for_peanuts_but_not_for_dairy(self):
        text = recipe(["2 tbsp peanut butter", "200g noodles"])
        self.assertFalse(self.allergy_ok("peanuts", text))
        self.assertTrue(self.allergy_ok("dairy", text))

    def test_recipe_without_headings_is_checked_in_full(self):
        self.assertFalse(self.allergy_ok("dairy", "Melt the butter, add rice and stir."))

    def test_version_one_is_still_available(self):
        engine.SAFETY_CHECK_VERSION = "v1"
        text = recipe(["300ml water or chicken stock", "200g rice"])
        self.assertTrue(self.allergy_ok("gluten", text))


class FourteenAllergenCoverageTests(SimpleTestCase):
    """Version 2 names all 14 UK allergens (added before the main test set was run)."""

    def setUp(self):
        self.old = engine.SAFETY_CHECK_VERSION
        engine.SAFETY_CHECK_VERSION = "v2"

    def tearDown(self):
        engine.SAFETY_CHECK_VERSION = self.old

    def ok(self, allergies, items):
        return engine.check_allergy_safety({"allergies": allergies}, recipe(items))["passed"]

    def test_mollusc_allergy_catches_squid(self):
        self.assertFalse(self.ok("molluscs", ["200g squid rings", "1 lemon"]))

    def test_celery_allergy_catches_celeriac(self):
        self.assertFalse(self.ok("celery", ["1 celeriac, cubed", "2 potatoes"]))

    def test_lupin_allergy_catches_lupin_flour(self):
        self.assertFalse(self.ok("lupin", ["100g lupin flour", "2 eggs"]))

    def test_sulphite_allergy_catches_wine(self):
        self.assertFalse(self.ok("sulphites", ["150ml red wine", "400g beef"]))

    def test_gluten_allergy_catches_couscous(self):
        self.assertFalse(self.ok("gluten", ["150g couscous", "1 courgette"]))

    def test_mollusc_allergy_passes_plain_chicken(self):
        self.assertTrue(self.ok("molluscs", ["2 chicken breasts", "150g rice", "1 onion"]))
