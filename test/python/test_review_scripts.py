import os

from helpers import REVIEW_SCRIPTS, RepoTestCase

import i18n_audit

CHECKS = os.path.join(REVIEW_SCRIPTS, "pr_review_checks.py")
I18N = os.path.join(REVIEW_SCRIPTS, "i18n_audit.py")


class BranchTestCase(RepoTestCase):
    """A repository with a base commit on main and a feature branch checked out."""

    def setUp(self):
        super().setUp()
        self.write("README.md", "demo\n")
        self.commit("base")
        self.git("checkout", "-q", "-b", "feature")

    def row(self, out, name):
        for line in out.splitlines():
            if line.startswith("| %s |" % name):
                return [c.strip() for c in line.strip("|").split("|")]
        self.fail("no row %r in:\n%s" % (name, out))


class PrReviewChecksTest(BranchTestCase):
    def test_no_changes(self):
        code, out = self.run_script(CHECKS, "main")
        self.assertEqual(code, 0)
        self.assertIn("No changed files against `main`", out)

    def test_clean_branch(self):
        self.write("src/app.js", "export const a = 1;\n")
        self.commit()
        code, out = self.run_script(CHECKS, "main")
        self.assertEqual(code, 0)
        self.assertEqual(self.row(out, "TODO / FIXME")[1], "PASS")
        self.assertEqual(self.row(out, "Secrets")[1], "PASS")

    def test_markers_and_secrets(self):
        self.write("src/app.js", "// TODO remove\nconst api_key = 'abcd1234efgh';\n")
        self.write("openspec/changes/x/tasks.md", "TODO later\n")
        self.commit()
        code, out = self.run_script(CHECKS, "main")
        self.assertEqual(code, 0)
        todo = self.row(out, "TODO / FIXME")
        self.assertEqual(todo[1], "WARN")
        self.assertIn("1 new marker", todo[3])
        self.assertEqual(self.row(out, "Secrets")[1:3], ["FAIL", "BLOCKER"])

    def test_paired_files_and_commit_groups(self):
        self.config("""\
            rules:
              paired_files:
                - name: API contract
                  files: [api/schema.json, web/client.ts]
              commit_groups:
                - {name: api, paths: "^api/"}
                - {name: web, paths: "^web/"}
            """)
        self.write("api/schema.json", "{}\n")
        self.write("web/other.ts", "x\n")
        self.commit("mixed")
        code, out = self.run_script(CHECKS, "main")
        self.assertEqual(code, 0)
        paired = self.row(out, "API contract")
        self.assertEqual(paired[1], "FAIL")
        self.assertIn("must change with `web/client.ts`", paired[3])
        self.assertEqual(self.row(out, "Commit groups")[1], "WARN")

    def test_paired_files_scoped_to_a_section(self):
        self.git("checkout", "-q", "main")
        self.config("""\
            rules:
              paired_files:
                - name: Skill catalog
                  files:
                    - {path: README.md, section: "## Skills"}
                    - SKILL.md
            """)
        self.write("README.md", "# Demo\n\n## Skills\n\n| a |\n\n## Install\n\nnpm i\n")
        self.write("SKILL.md", "skills\n")
        self.commit("base with sections")
        self.git("checkout", "-q", "-B", "feature")
        self.write("README.md", "# Demo\n\n## Skills\n\n| a |\n\n## Install\n\nnpx i\n")
        self.commit("install only")
        code, out = self.run_script(CHECKS, "main")
        self.assertEqual(code, 0)
        paired = self.row(out, "Skill catalog")
        self.assertEqual(paired[1], "PASS")
        self.assertIn('changed outside "## Skills"', paired[3])
        self.write("README.md", "# Demo\n\n## Skills\n\n| a |\n| b |\n\n## Install\n\nnpx i\n")
        self.commit("new skill row")
        code, out = self.run_script(CHECKS, "main")
        paired = self.row(out, "Skill catalog")
        self.assertEqual(paired[1], "FAIL")
        self.assertIn("must change with `SKILL.md`", paired[3])

    def test_project_static_check_and_report_file(self):
        self.config("""\
            review:
              static_checks:
                - {name: No console.log, pattern: "console\\\\.log", paths: "^src/", severity: blocker}
            """)
        self.write("src/a.js", "console.log(1)\n")
        self.write("scripts/b.js", "console.log(2)\n")
        self.commit()
        code, out = self.run_script(CHECKS, "main", "out/report.md")
        self.assertEqual(code, 0)
        rowv = self.row(out, "No console.log")
        self.assertEqual(rowv[1:3], ["FAIL", "BLOCKER"])
        self.assertIn("src/a.js", rowv[3])
        self.assertNotIn("scripts/b.js", rowv[3])
        with open(os.path.join(self.repo, "out/report.md"), encoding="utf-8") as fh:
            self.assertIn("No console.log", fh.read())


class I18nAuditTest(BranchTestCase):
    CONFIG = """\
        i18n:
          enabled: true
          locales: [en, es]
          locale_file: "locales/{locale}.json"
          source_dir: src
        """

    def test_disabled(self):
        code, out = self.run_script(I18N, "main")
        self.assertEqual(code, 0)
        self.assertIn("skipped", out)
        self.assertTrue(out.strip().endswith("RESULT PASS"))

    def test_missing_keys(self):
        self.config(self.CONFIG)
        self.write("locales/en.json", '{"home": {"title": "Home", "cta": "Go"}}\n')
        self.write("locales/es.json", '{"home": {"title": "Inicio"}}\n')
        self.write("src/page.tsx", 't("home.title"); t("home.cta"); t(`home.${x}`);\n')
        self.commit()
        code, out = self.run_script(I18N, "main")
        self.assertEqual(code, 0)
        self.assertIn("[en] locales/en.json: 0 unresolved", out)
        self.assertIn("[es] locales/es.json: 1 unresolved", out)
        self.assertIn("    home.cta", out)
        self.assertTrue(out.strip().endswith("RESULT FAIL"))

    def test_missing_dictionary(self):
        self.config(self.CONFIG)
        self.write("locales/en.json", "{}\n")
        self.write("src/page.tsx", "x\n")
        self.commit()
        code, out = self.run_script(I18N, "main")
        self.assertIn("[es] dictionary not found", out)
        self.assertTrue(out.strip().endswith("RESULT FAIL"))

    def test_keys_from_source_file(self):
        keys = i18n_audit.keys_from_source(
            "export default {\n  home: {\n    title: 'Home',\n    nav: { a: 1 },\n  },\n  'footer.text': 'x',\n}\n")
        self.assertIn("home.title", keys)
        self.assertIn("home.nav", keys)
        self.assertIn("footer.text", keys)
        self.assertNotIn("title", keys)

    def test_dict_keys(self):
        self.assertEqual(i18n_audit.dict_keys('{"a": {"b": 1}}', "x.json"), {"a", "a.b"})
        self.assertEqual(i18n_audit.dict_keys("not json", "x.json"), set())
        self.assertEqual(i18n_audit.dict_keys("", "x.ts"), set())
