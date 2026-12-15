import unittest

from refkit.core import clean_list, parse_entry, parse_text, to_bibtex, validate

SAMPLE = """[1] 张三, 李四. 示例论文题名[J]. 示例学报, 2024, 10(2): 1-5.
[2] 王五. 示例学位论文题名[D]. 北京: 示例大学, 2023.
[3] 张三, 李四. 示例论文题名[J]. 示例学报, 2024, 10(2): 1-5.
[5] 赵六. 缺页码的示例文章[J]. 示例期刊, 2025, 3(1).
"""


class ParseTest(unittest.TestCase):
    def test_parse_journal_entry(self):
        ref = parse_entry("[1] 张三, 李四. 示例论文题名[J]. 示例学报, 2024, 10(2): 1-5. DOI:10.1234/example.2024.001.")
        self.assertEqual(ref.number, 1)
        self.assertEqual(ref.authors, "张三, 李四")
        self.assertEqual(ref.title, "示例论文题名")
        self.assertEqual(ref.type_code, "J")
        self.assertEqual(ref.source, "示例学报")
        self.assertEqual(ref.year, "2024")
        self.assertEqual(ref.volume, "10")
        self.assertEqual(ref.issue, "2")
        self.assertEqual(ref.pages, "1-5")
        self.assertEqual(ref.doi, "10.1234/example.2024.001")

    def test_parse_wrapped_lines(self):
        refs = parse_text("[1] 张三. 很长的示例\n题名[J]. 示例学报, 2024, 1(1): 1-2.\n[2] 李四. 另一篇[J]. 示例学报, 2024, 1(2): 3-4.\n")
        self.assertEqual(len(refs), 2)
        self.assertIn("题名", refs[0].title)


class ValidateTest(unittest.TestCase):
    def test_detects_duplicate_gap_and_missing_pages(self):
        issues = validate(parse_text(SAMPLE))
        messages = " | ".join(str(i) for i in issues)
        self.assertIn("duplicate title", messages)
        self.assertIn("numbering gap", messages)
        self.assertIn("without page range", messages)

    def test_year_issue_without_volume_is_fine(self):
        # Common Chinese-journal form: year(issue):pages, no volume.
        refs = parse_text("[1] 舒云,郭远盘. 示例题名[J]. 青少年体育,2026(6):48-51.\n")
        self.assertEqual(refs[0].issue, "6")
        self.assertEqual(validate(refs), [])

    def test_supplement_issue_and_empty_pages(self):
        refs = parse_text("[1] Silván M D ,Johnson A . Example title[J]. Orthopaedic Journal of Sports Medicine,2018,6(6_suppl3):.\n")
        self.assertEqual((refs[0].volume, refs[0].issue), ("6", "6_suppl3"))
        messages = " | ".join(str(i) for i in validate(refs))
        self.assertIn("empty page field", messages)
        self.assertNotIn("without volume", messages)

    def test_garbled_author_names_flagged(self):
        refs = parse_text("[1]A. A M ,A. S L ,A. G M .Example title[J]. Sports Medicine,2017,7(3):51-56.\n")
        messages = " | ".join(str(i) for i in validate(refs))
        self.assertIn("garbled", messages)

    def test_clean_list_is_quiet(self):
        refs = parse_text("[1] 张三. 示例题名[J]. 示例学报, 2024, 10(2): 1-5.\n")
        self.assertEqual(validate(refs), [])


class CleanAndConvertTest(unittest.TestCase):
    def test_clean_strips_doi_and_renumbers(self):
        refs = parse_text("[7] 张三. 示例题名[J]. 示例学报, 2024, 10(2): 1-5. DOI:10.1234/example.001.\n")
        cleaned = clean_list(refs)
        self.assertTrue(cleaned.startswith("[1] "))
        self.assertNotIn("10.1234", cleaned)

    def test_bibtex_output(self):
        refs = parse_text("[1] 张三. 示例题名[J]. 示例学报, 2024, 10(2): 1-5.\n")
        bib = to_bibtex(refs)
        self.assertIn("@article{ref1,", bib)
        self.assertIn("journal = {示例学报}", bib)
        self.assertIn("pages = {1--5}", bib)


if __name__ == "__main__":
    unittest.main()
