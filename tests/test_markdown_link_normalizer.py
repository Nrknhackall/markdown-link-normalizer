import unittest

from markdown_link_normalizer import normalize_destination, normalize_markdown


class NormalizeTests(unittest.TestCase):
    def test_removes_dot_segments(self):
        self.assertEqual(normalize_destination("./docs/./guide.md"), "docs/guide.md")

    def test_windows_separators(self):
        self.assertEqual(normalize_destination("docs\\guide.md"), "docs/guide.md")

    def test_preserves_parent_segments(self):
        self.assertEqual(normalize_destination("../docs/./guide.md"), "../docs/guide.md")

    def test_preserves_query_and_fragment(self):
        self.assertEqual(normalize_destination("./a.md?raw=1#part"), "a.md?raw=1#part")

    def test_preserves_external_urls(self):
        self.assertEqual(normalize_destination("https://example.test/a/../b"), "https://example.test/a/../b")

    def test_preserves_root_relative(self):
        self.assertEqual(normalize_destination("/docs/./a.md"), "/docs/./a.md")

    def test_angle_destination(self):
        self.assertEqual(normalize_destination("<./my docs\\guide.md>"), "<my docs/guide.md>")

    def test_inline_link_and_image_labels_unchanged(self):
        self.assertEqual(normalize_markdown("[A *label*](./a\\b.md) ![Alt](./img\\x.png)"), "[A *label*](a/b.md) ![Alt](img/x.png)")

    def test_code_is_untouched(self):
        self.assertEqual(normalize_markdown("`[x](./a\\b)` [y](./c\\d)"), "`[x](./a\\b)` [y](c/d)")

    def test_fenced_code_is_untouched(self):
        value = "```md\n[x](./a\\b)\n```\n[y](./c\\d)\n"
        self.assertEqual(normalize_markdown(value), "```md\n[x](./a\\b)\n```\n[y](c/d)\n")

    def test_reference_link_and_plain_text_are_unchanged(self):
        value = "[label][ref]\n[ref]: ./a\\b.md\n./plain\\path"
        self.assertEqual(normalize_markdown(value), value)

    def test_empty_input(self):
        self.assertEqual(normalize_markdown(""), "")


if __name__ == "__main__":
    unittest.main()
