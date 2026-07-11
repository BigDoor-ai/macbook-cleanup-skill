import unittest

from macbook_cleanup.catalog import (
    IRREVERSIBLE,
    REVIEW,
    categories_for_profile,
    category_catalog,
)


class CatalogTests(unittest.TestCase):
    def test_names_match_keys(self):
        for name, spec in category_catalog().items():
            self.assertEqual(name, spec.name)

    def test_irreversible_categories_have_commands(self):
        for spec in category_catalog().values():
            if spec.tier == IRREVERSIBLE:
                self.assertTrue(spec.command)
                self.assertFalse(spec.reversible)
                self.assertTrue(spec.requires_explicit_category)

    def test_review_categories_are_report_only(self):
        for spec in category_catalog().values():
            if spec.tier == REVIEW:
                self.assertTrue(spec.report_only)

    def test_quick_profile_excludes_expensive_explicit_categories(self):
        quick = categories_for_profile("quick")
        self.assertIn("xcode-derived-data", quick)
        self.assertNotIn("playwright-browsers", quick)
        self.assertNotIn("homebrew-cleanup", quick)

    def test_audit_contains_entire_catalog(self):
        self.assertEqual(categories_for_profile("audit"), set(category_catalog()))
