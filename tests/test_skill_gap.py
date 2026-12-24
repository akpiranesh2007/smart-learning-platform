"""Unit tests for modules.skill_gap.analyze_skill_gaps."""

import importlib
import inspect
import unittest

from examples.job_roles import JOB_ROLES
from modules.skill_gap import analyze_skill_gaps


class TestAnalyzeSkillGaps(unittest.TestCase):
    """Test suite covering normal, edge, and contract cases."""

    def test_01_normal_comparison(self):
        """Standard case with partial skill overlap."""
        current = ["Python", "SQL"]
        required = ["Python", "SQL", "Statistics", "Power BI"]

        result = analyze_skill_gaps(current, required)

        self.assertEqual(
            result,
            {
                "matched_skills": ["Python", "SQL"],
                "missing_skills": ["Statistics", "Power BI"],
                "required_skills": ["Python", "SQL", "Statistics", "Power BI"],
            },
        )

    def test_02_case_insensitive_comparison(self):
        """Matches skills regardless of letter casing and keeps required casing."""
        current = ["python", "sql"]
        required = ["Python", "SQL", "Java"]

        result = analyze_skill_gaps(current, required)

        self.assertEqual(result["matched_skills"], ["Python", "SQL"])
        self.assertEqual(result["missing_skills"], ["Java"])
        self.assertEqual(result["required_skills"], ["Python", "SQL", "Java"])

    def test_03_duplicate_skills(self):
        """Removes duplicates in both current and required skill lists."""
        current = ["Python", "Python", "SQL"]
        required = ["Python", "SQL", "SQL", "Java"]

        result = analyze_skill_gaps(current, required)

        self.assertEqual(result["required_skills"], ["Python", "SQL", "Java"])
        self.assertEqual(result["matched_skills"], ["Python", "SQL"])
        self.assertEqual(result["missing_skills"], ["Java"])

    def test_04_empty_current_skills(self):
        """When student has no skills, all required skills are missing."""
        current = []
        required = ["Python", "SQL"]

        result = analyze_skill_gaps(current, required)

        self.assertEqual(result["matched_skills"], [])
        self.assertEqual(result["missing_skills"], ["Python", "SQL"])
        self.assertEqual(result["required_skills"], ["Python", "SQL"])

    def test_05_empty_required_skills(self):
        """When no skills are required, all returned lists are empty."""
        current = ["Python", "SQL"]
        required = []

        result = analyze_skill_gaps(current, required)

        self.assertEqual(result["matched_skills"], [])
        self.assertEqual(result["missing_skills"], [])
        self.assertEqual(result["required_skills"], [])

    def test_06_all_skills_matched(self):
        """When student has every required skill, missing_skills is empty."""
        current = ["Python", "SQL", "Java"]
        required = ["Python", "SQL"]

        result = analyze_skill_gaps(current, required)

        self.assertEqual(result["matched_skills"], ["Python", "SQL"])
        self.assertEqual(result["missing_skills"], [])
        self.assertEqual(result["required_skills"], ["Python", "SQL"])

    def test_07_no_skills_available(self):
        """When both input lists are empty, all three output lists are empty."""
        result = analyze_skill_gaps([], [])

        self.assertEqual(
            result,
            {
                "matched_skills": [],
                "missing_skills": [],
                "required_skills": [],
            },
        )

    def test_08_none_inputs(self):
        """Handles None for current_skills, required_skills, or both safely."""
        result_current_none = analyze_skill_gaps(None, ["Python", "SQL"])
        self.assertEqual(
            result_current_none,
            {
                "matched_skills": [],
                "missing_skills": ["Python", "SQL"],
                "required_skills": ["Python", "SQL"],
            },
        )

        result_required_none = analyze_skill_gaps(["Python", "SQL"], None)
        self.assertEqual(
            result_required_none,
            {
                "matched_skills": [],
                "missing_skills": [],
                "required_skills": [],
            },
        )

        result_both_none = analyze_skill_gaps(None, None)
        self.assertEqual(
            result_both_none,
            {
                "matched_skills": [],
                "missing_skills": [],
                "required_skills": [],
            },
        )

    def test_09_extra_student_skills(self):
        """Extra student skills not in required_skills are excluded from results."""
        current = ["Python", "SQL", "Java", "C++"]
        required = ["Python", "SQL"]

        result = analyze_skill_gaps(current, required)

        self.assertEqual(result["matched_skills"], ["Python", "SQL"])
        self.assertEqual(result["missing_skills"], [])
        self.assertEqual(result["required_skills"], ["Python", "SQL"])

    def test_10_spaces_and_duplicate_variations(self):
        """Trims surrounding whitespace and deduplicates case/space variants."""
        current = [" Python ", "SQL"]
        required = ["Python", " python ", " SQL "]

        result = analyze_skill_gaps(current, required)

        self.assertEqual(result["required_skills"], ["Python", "SQL"])
        self.assertEqual(result["matched_skills"], ["Python", "SQL"])
        self.assertEqual(result["missing_skills"], [])

    def test_11_preserves_first_occurrence_spelling_and_order(self):
        """Keeps trimmed spelling and original order of the first occurrence."""
        current = ["POWER BI", "sql"]
        required = ["Statistics", "SQL", "Power BI", "statistics", " sql ", "Excel"]

        result = analyze_skill_gaps(current, required)

        self.assertEqual(
            result["required_skills"],
            ["Statistics", "SQL", "Power BI", "Excel"],
        )
        self.assertEqual(result["matched_skills"], ["SQL", "Power BI"])
        self.assertEqual(result["missing_skills"], ["Statistics", "Excel"])

    def test_12_ignores_empty_and_invalid_entries(self):
        """Skips blank strings, whitespace-only strings, and non-string items."""
        current = ["", "   ", None, 123, 4.5, True, ["SQL"], "Python"]
        required = ["", "  ", None, 42, {"name": "SQL"}, "Python", "SQL", "   "]

        result = analyze_skill_gaps(current, required)

        self.assertEqual(result["required_skills"], ["Python", "SQL"])
        self.assertEqual(result["matched_skills"], ["Python"])
        self.assertEqual(result["missing_skills"], ["SQL"])

    def test_13_exact_return_structure_and_signature(self):
        """Verifies function signature and exact dictionary return contract."""
        signature = inspect.signature(analyze_skill_gaps)
        self.assertEqual(
            list(signature.parameters.keys()),
            ["current_skills", "required_skills"],
        )

        result = analyze_skill_gaps(["Python"], ["Python", "SQL"])
        self.assertIsInstance(result, dict)
        self.assertEqual(
            set(result.keys()),
            {"matched_skills", "missing_skills", "required_skills"},
        )
        self.assertIsInstance(result["matched_skills"], list)
        self.assertIsInstance(result["missing_skills"], list)
        self.assertIsInstance(result["required_skills"], list)

    def test_14_no_matching_skills(self):
        """When student skills have zero overlap, matched_skills is empty."""
        current = ["Java", "C++"]
        required = ["Python", "SQL"]

        result = analyze_skill_gaps(current, required)

        self.assertEqual(result["matched_skills"], [])
        self.assertEqual(result["missing_skills"], ["Python", "SQL"])
        self.assertEqual(result["required_skills"], ["Python", "SQL"])

    def test_15_non_collection_inputs_handled_safely(self):
        """Bare strings or non-collection arguments do not crash or split chars."""
        result_string_inputs = analyze_skill_gaps("Python", "SQL")
        self.assertEqual(
            result_string_inputs,
            {
                "matched_skills": [],
                "missing_skills": [],
                "required_skills": [],
            },
        )

        result_int_inputs = analyze_skill_gaps(123, 456)
        self.assertEqual(
            result_int_inputs,
            {
                "matched_skills": [],
                "missing_skills": [],
                "required_skills": [],
            },
        )

    def test_16_does_not_mutate_input_lists(self):
        """Input lists remain unchanged after calling analyze_skill_gaps."""
        current = [" python ", "Python", "SQL"]
        required = ["Python", " sql ", "Power BI"]
        current_copy = list(current)
        required_copy = list(required)

        analyze_skill_gaps(current, required)

        self.assertEqual(current, current_copy)
        self.assertEqual(required, required_copy)

    def test_17_example_job_roles_integration(self):
        """Ensures core function works cleanly with all example job roles."""
        self.assertEqual(
            set(JOB_ROLES.keys()),
            {
                "Data Analyst",
                "Python Developer",
                "Java Developer",
                "Web Developer",
                "Machine Learning Engineer",
            },
        )

        result = analyze_skill_gaps(["Python", "SQL"], JOB_ROLES["Data Analyst"])
        self.assertEqual(
            result,
            {
                "matched_skills": ["Python", "SQL"],
                "missing_skills": ["Statistics", "Power BI", "Excel"],
                "required_skills": [
                    "Python",
                    "SQL",
                    "Statistics",
                    "Power BI",
                    "Excel",
                ],
            },
        )

    def test_18_multiple_internal_spaces_preserved(self):
        """Internal whitespace is not collapsed; matching stays exact after strip()."""
        current = ["Power  BI", "Spring Boot"]
        required = ["Power BI", "Spring  Boot", "  Power  BI  "]

        result = analyze_skill_gaps(current, required)

        self.assertEqual(
            result["required_skills"],
            ["Power BI", "Spring  Boot", "Power  BI"],
        )
        self.assertEqual(result["matched_skills"], ["Power  BI"])
        self.assertEqual(result["missing_skills"], ["Power BI", "Spring  Boot"])

    def test_19_empty_and_whitespace_only_strings(self):
        """Ignores empty strings, spaces, tabs, and newlines in both lists."""
        current = ["", "   ", "\t", "\n", " \t\n ", "Python"]
        required = ["", "  ", "\t\n", "Python", "SQL", "   "]

        result = analyze_skill_gaps(current, required)

        self.assertEqual(
            result,
            {
                "matched_skills": ["Python"],
                "missing_skills": ["SQL"],
                "required_skills": ["Python", "SQL"],
            },
        )

    def test_20_duplicate_skills_different_casing(self):
        """Deduplicates case variants across all three returned lists."""
        current = ["python", "PYTHON", "PyThOn"]
        required = ["Python", "python", "PYTHON", "SQL", "sql", "Sql"]

        result = analyze_skill_gaps(current, required)

        self.assertEqual(result["required_skills"], ["Python", "SQL"])
        self.assertEqual(result["matched_skills"], ["Python"])
        self.assertEqual(result["missing_skills"], ["SQL"])

    def test_21_unsupported_input_types(self):
        """Unsupported top-level types (dict, bytes, float, bool, object) are safe."""
        unsupported_values = [
            {"Python": True},
            b"Python",
            3.14,
            True,
            False,
            object(),
        ]

        for bad_value in unsupported_values:
            with self.subTest(bad_value=bad_value):
                self.assertEqual(
                    analyze_skill_gaps(bad_value, ["Python"]),
                    {
                        "matched_skills": [],
                        "missing_skills": ["Python"],
                        "required_skills": ["Python"],
                    },
                )
                self.assertEqual(
                    analyze_skill_gaps(["Python"], bad_value),
                    {
                        "matched_skills": [],
                        "missing_skills": [],
                        "required_skills": [],
                    },
                )

    def test_22_output_element_types_and_exact_keys(self):
        """Exact three keys exist and every returned list contains only strings."""
        result = analyze_skill_gaps(
            ["Python", None, 123],
            ["Python", "SQL", "Statistics", "", 99],
        )

        self.assertIsInstance(result, dict)
        self.assertEqual(
            list(result.keys()),
            ["matched_skills", "missing_skills", "required_skills"],
        )
        for key in ("matched_skills", "missing_skills", "required_skills"):
            self.assertIsInstance(result[key], list)
            for item in result[key]:
                self.assertIsInstance(item, str)

    def test_23_import_from_expected_module_path(self):
        """Verifies the function can be imported from modules.skill_gap."""
        module = importlib.import_module("modules.skill_gap")
        self.assertTrue(hasattr(module, "analyze_skill_gaps"))
        self.assertIs(module.analyze_skill_gaps, analyze_skill_gaps)
        self.assertEqual(analyze_skill_gaps.__module__, "modules.skill_gap")


if __name__ == "__main__":
    unittest.main()
