"""paired_files.py: which sides of a rules.paired_files group a diff touched."""
import unittest

from helpers import RepoTestCase

import paired_files

README = """\
# Demo

Intro text.

## Skills

| Skill | Use |
| :--- | :--- |
| `a` | first |

### Notes on skills

Nested text.

## Install

```bash
# not a heading
npm install
```

## License

MIT
"""

GROUP = {"name": "Catalog", "files": [{"path": "README.md", "section": "## Skills"}, "SKILL.md"]}


class SectionRangeTest(unittest.TestCase):
    def test_section_runs_to_next_heading_of_same_level(self):
        self.assertEqual(paired_files.section_range(README, "## Skills"), (5, 14))

    def test_heading_inside_a_fence_is_ignored(self):
        self.assertEqual(paired_files.section_range(README, "## Install"), (15, 21))
        self.assertIsNone(paired_files.section_range(README, "# not a heading"))

    def test_last_section_runs_to_end_of_file(self):
        self.assertEqual(paired_files.section_range(README, "## License"), (22, 24))

    def test_missing_heading_and_missing_file(self):
        self.assertIsNone(paired_files.section_range(README, "## Nope"))
        self.assertIsNone(paired_files.section_range(None, "## Skills"))


class SidesAndHunksTest(unittest.TestCase):
    def test_sides_accept_strings_and_mappings(self):
        self.assertEqual(paired_files.sides(GROUP), [("README.md", "## Skills"), ("SKILL.md", None)])

    def test_hunks_parse_counts(self):
        diff = ("diff --git a/README.md b/README.md\n--- a/README.md\n+++ b/README.md\n"
                "@@ -3 +3 @@\n-x\n+y\n@@ -10,0 +11,2 @@\n+a\n+b\n")
        self.assertEqual(paired_files.hunks(diff), {"README.md": [(3, 1, 3, 1), (10, 0, 11, 2)]})


class TouchedSidesTest(unittest.TestCase):
    def touched(self, hunk_list, old=README, new=README, changed=("README.md",)):
        return paired_files.touched_sides(GROUP, changed, {"README.md": hunk_list},
                                          lambda p: old, lambda p: new)

    def test_whole_file_side(self):
        touched, _ = paired_files.touched_sides(GROUP, ["SKILL.md"], {}, lambda p: None, lambda p: "x")
        self.assertEqual(touched, ["SKILL.md"])

    def test_edit_inside_section(self):
        self.assertEqual(self.touched([(9, 1, 9, 1)])[0], ["README.md"])

    def test_edit_in_nested_heading_stays_inside(self):
        self.assertEqual(self.touched([(13, 1, 13, 1)])[0], ["README.md"])

    def test_edit_outside_section(self):
        touched, notes = self.touched([(3, 1, 3, 1), (20, 1, 20, 1)])
        self.assertEqual(touched, [])
        self.assertIn('`README.md` changed outside "## Skills"', notes)

    def test_removed_line_counts_against_old_version(self):
        new = README.replace("| `a` | first |\n", "")
        self.assertEqual(self.touched([(9, 1, 8, 0)], new=new)[0], ["README.md"])

    def test_renamed_heading_fails_closed(self):
        new = README.replace("## Skills", "## Skill list")
        touched, notes = self.touched([(5, 1, 5, 1)], new=new)
        self.assertEqual(touched, ["README.md"])
        self.assertIn("not found", notes[0])

    def test_missing_heading_fails_closed_even_for_far_edit(self):
        old = README.replace("## Skills", "## Other")
        self.assertEqual(self.touched([(23, 1, 23, 1)], old=old, new=old)[0], ["README.md"])

    def test_new_file_without_old_version(self):
        self.assertEqual(self.touched([(0, 0, 1, 24)], old=None)[0], ["README.md"])

    def test_unchanged_file_is_not_touched(self):
        self.assertEqual(self.touched([(9, 1, 9, 1)], changed=())[0], [])


class TouchedInRepoTest(RepoTestCase):
    def test_reads_git(self):
        self.write("README.md", README)
        self.commit("base")
        self.git("checkout", "-q", "-b", "feature")
        self.write("README.md", README.replace("MIT", "Apache-2.0"))
        self.commit()
        group = {"files": [{"path": "README.md", "section": "## Skills"}]}
        touched, notes = paired_files.touched_in_repo(self.repo, "main", "HEAD", group, ["README.md"])
        self.assertEqual(touched, [])
        self.write("README.md", README.replace("| `a` | first |", "| `a` | changed |"))
        self.commit()
        touched, _ = paired_files.touched_in_repo(self.repo, "main", "HEAD", group, ["README.md"])
        self.assertEqual(touched, ["README.md"])


if __name__ == "__main__":
    unittest.main()
