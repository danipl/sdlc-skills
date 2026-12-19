import json
import os

from helpers import CONFIG_SCRIPTS, SKILLS, RepoTestCase

import sdlc_config

SCRIPT = os.path.join(CONFIG_SCRIPTS, "sdlc_config.py")

MINIMAL = """\
version: 1
project:
  name: demo
repo:
  host: github
  slug: acme/demo
tracker:
  type: none
"""


class GetTest(RepoTestCase):
    def test_get_nested_value(self):
        self.assertEqual(sdlc_config.get({"a": {"b": {"c": 3}}}, "a.b.c"), 3)

    def test_get_missing_returns_default(self):
        self.assertEqual(sdlc_config.get({"a": {}}, "a.b", "x"), "x")
        self.assertIsNone(sdlc_config.get({"a": 1}, "a.b"))

    def test_get_empty_key_returns_whole_config(self):
        cfg = {"a": 1}
        self.assertIs(sdlc_config.get(cfg, ""), cfg)

    def test_as_list(self):
        self.assertEqual(sdlc_config.as_list(None), [])
        self.assertEqual(sdlc_config.as_list(""), [])
        self.assertEqual(sdlc_config.as_list("make"), ["make"])
        self.assertEqual(sdlc_config.as_list(["a", "", None, "b"]), ["a", "b"])


class FindTest(RepoTestCase):
    def test_no_config(self):
        self.assertIsNone(sdlc_config.find(self.repo))
        self.assertEqual(sdlc_config.load(self.repo), {})

    def test_agents_folder_wins(self):
        self.write(".sdlc.yaml", "project: {name: old}\n")
        self.config("project: {name: new}\n")
        self.assertEqual(sdlc_config.find(self.repo), os.path.join(self.repo, ".agents/sdlc.yaml"))
        self.assertEqual(sdlc_config.load(self.repo)["project"]["name"], "new")

    def test_dates_become_strings(self):
        self.config("released: 2026-01-02\n")
        self.assertEqual(sdlc_config.load(self.repo)["released"], "2026-01-02")


class ReadinessTest(RepoTestCase):
    def ready(self, cfg, skill=None):
        return dict(sdlc_config.readiness(cfg, "x.yaml", skill))

    def base(self):
        return {"version": 1, "project": {"name": "demo"}, "repo": {"host": "github", "slug": "a/b"},
                "tracker": {"type": "none"}}

    def test_no_file(self):
        self.assertIn("file", dict(sdlc_config.readiness({}, None)))

    def test_minimal_config_is_ready(self):
        self.assertEqual(self.ready(self.base()), {})

    def test_every_example_config_is_ready_for_every_skill(self):
        examples = os.path.join(SKILLS, "sdlc-config", "examples")
        names = [d for d in os.listdir(SKILLS) if d != "sdlc-config" and os.path.isdir(os.path.join(SKILLS, d))]
        for example in sorted(os.listdir(examples)):
            cfg = sdlc_config._parse(os.path.join(examples, example))
            for name in names:
                if name == "sdlc-pr-triage" and not sdlc_config.get(cfg, "triage.enabled"):
                    continue  # opt-in skill: only examples that turn it on
                with self.subTest(example=example, skill=name):
                    self.assertEqual(self.ready(cfg, name), {})

    def test_triage_needs_enabled_and_pr_mode(self):
        cfg = self.base()
        self.assertIn("triage.enabled", self.ready(cfg, "sdlc-pr-triage"))
        cfg["triage"] = {"enabled": True}
        cfg["repo"]["integration"] = "direct"
        self.assertIn("repo.integration", self.ready(cfg, "sdlc-pr-triage"))
        cfg["repo"]["integration"] = "pr"
        self.assertEqual(self.ready(cfg, "sdlc-pr-triage"), {})

    def test_triage_on_other_host_needs_no_pr_mode(self):
        cfg = self.base()
        cfg["repo"] = {"host": "other", "integration": "direct"}
        cfg["triage"] = {"enabled": True}
        self.assertEqual(self.ready(cfg, "sdlc-pr-triage"), {})

    def test_triage_shape(self):
        cfg = self.base()
        cfg["triage"] = {"auto_merge": "yes", "max_lines": 0, "paths": {"security": ["("]},
                         "signal_commands": [{"name": "x"}]}
        problems = self.ready(cfg)
        for key in ("triage.auto_merge", "triage.max_lines", "triage.paths.security", "triage.signal_commands[0]"):
            self.assertIn(key, problems)

    def release_please(self, **repo):
        cfg = self.base()
        cfg["release"] = {"mode": "release_please"}
        cfg["repo"].update(repo)
        return cfg

    def test_release_please_needs_conventional_squash_title(self):
        cfg = self.release_please(squash_title_pattern="[{ID}] {title}")
        self.assertIn("repo.squash_title_pattern", self.ready(cfg))
        cfg["repo"]["squash_title_pattern"] = "{cc_type}({ID}){bang}: {title}"
        self.assertEqual(self.ready(cfg), {})

    def test_release_please_default_squash_title_is_conventional(self):
        self.assertEqual(self.ready(self.release_please()), {})

    def test_release_please_pr_mode_needs_squash_merge(self):
        for method in ("merge", "rebase"):
            with self.subTest(method=method):
                cfg = self.release_please(integration="pr", merge_method=method)
                self.assertIn("repo.merge_method", self.ready(cfg))
        cfg = self.release_please(integration="direct", merge_method="merge")
        self.assertEqual(self.ready(cfg), {})

    def test_other_release_modes_keep_any_title(self):
        for mode in ("tag", "auto", "workflow"):
            with self.subTest(mode=mode):
                cfg = self.release_please(squash_title_pattern="[{ID}] {title}", merge_method="merge")
                cfg["release"]["mode"] = mode
                self.assertEqual(self.ready(cfg), {})

    def test_pr_title_pattern_warns_with_squash_merge(self):
        cfg = self.base()
        cfg["repo"]["pr_title_pattern"] = "[{ID}] {title}"
        self.assertIn("repo.pr_title_pattern", dict(sdlc_config.warnings(cfg)))
        self.assertEqual(self.ready(cfg), {})
        cfg["repo"]["merge_method"] = "merge"
        self.assertEqual(sdlc_config.warnings(cfg), [])

    def test_example_configs_have_no_warnings(self):
        examples = os.path.join(SKILLS, "sdlc-config", "examples")
        for example in sorted(os.listdir(examples)):
            with self.subTest(example=example):
                cfg = sdlc_config._parse(os.path.join(examples, example))
                self.assertEqual(sdlc_config.warnings(cfg), [])

    def test_wrong_schema_version(self):
        cfg = self.base()
        cfg["version"] = 2
        self.assertIn("version", self.ready(cfg))

    def test_missing_project_name(self):
        cfg = self.base()
        del cfg["project"]
        self.assertIn("project.name", self.ready(cfg))

    def test_bad_enum(self):
        cfg = self.base()
        cfg["repo"]["integration"] = "merge"
        self.assertIn("repo.integration", self.ready(cfg))

    def test_research_mode_enum(self):
        cfg = self.base()
        cfg["research"] = {"mode": "always"}
        self.assertEqual(self.ready(cfg), {})
        cfg["research"]["mode"] = "sometimes"
        self.assertIn("research.mode", self.ready(cfg))

    def test_research_must_be_mapping(self):
        cfg = self.base()
        cfg["research"] = "never"
        self.assertIn("research", self.ready(cfg))

    def test_tracker_type_required(self):
        cfg = self.base()
        del cfg["tracker"]
        self.assertIn("tracker.type", self.ready(cfg))

    def test_jira_needs_site_project_and_prefix(self):
        cfg = self.base()
        cfg["tracker"] = {"type": "jira"}
        problems = self.ready(cfg)
        for key in ("tracker.key_prefix", "tracker.jira.site", "tracker.jira.project"):
            self.assertIn(key, problems)

    def test_github_host_needs_slug(self):
        cfg = self.base()
        del cfg["repo"]["slug"]
        self.assertIn("repo.slug", self.ready(cfg))

    def test_pr_integration_needs_known_host(self):
        cfg = self.base()
        cfg["repo"] = {"host": "other", "integration": "pr"}
        self.assertIn("repo.integration", self.ready(cfg))

    def test_auto_mode_must_be_bool(self):
        cfg = self.base()
        cfg["autonomy"] = {"auto_mode": "yes"}
        self.assertIn("autonomy.auto_mode", self.ready(cfg))

    def test_skill_specific_needs(self):
        cfg = self.base()
        self.assertIn("commands", self.ready(cfg, "sdlc-ticket-kickoff"))
        self.assertIn("manual_test", self.ready(cfg, "sdlc-manual-test"))
        self.assertIn("ui", self.ready(cfg, "wild-frontend-designer"))
        self.assertIn("layers", self.ready(cfg, "sdlc-epic-delivery"))
        cfg["release"] = {"enabled": False}
        self.assertIn("release.enabled", self.ready(cfg, "sdlc-release"))

    def test_any_verification_command_is_enough(self):
        cfg = self.base()
        cfg["commands"] = {"test": ["npm test"]}
        self.assertEqual(self.ready(cfg, "sdlc-pr-review"), {})


class CliTest(RepoTestCase):
    def test_path_without_config(self):
        code, out = self.run_script(SCRIPT, "path")
        self.assertEqual(code, 1)
        self.assertIn("no sdlc.yaml found", out)

    def test_path_and_check(self):
        self.config(MINIMAL)
        code, out = self.run_script(SCRIPT, "path")
        self.assertEqual((code, out.strip()), (0, os.path.join(self.repo, ".agents/sdlc.yaml")))
        code, out = self.run_script(SCRIPT, "check")
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("OK "))

    def test_check_reports_bad_yaml(self):
        self.config("project: [unclosed\n")
        code, out = self.run_script(SCRIPT, "check")
        self.assertEqual(code, 1)
        self.assertTrue(out.startswith("FAIL "))

    def test_get_prints_json(self):
        self.config(MINIMAL)
        code, out = self.run_script(SCRIPT, "get", "repo.slug")
        self.assertEqual((code, json.loads(out)), (0, "acme/demo"))
        code, out = self.run_script(SCRIPT, "get", "repo.missing")
        self.assertEqual((code, json.loads(out)), (0, None))

    def test_ready(self):
        self.config(MINIMAL)
        code, out = self.run_script(SCRIPT, "ready")
        self.assertEqual(code, 0)
        self.assertEqual(out.strip().splitlines()[-1], "RESULT READY")
        code, out = self.run_script(SCRIPT, "ready", "--skill", "sdlc-manual-test")
        self.assertEqual(code, 1)
        self.assertIn("NOT_READY manual_test:", out)
        self.assertEqual(out.strip().splitlines()[-1], "RESULT NOT_READY")

    def test_ready_prints_warnings_and_stays_ready(self):
        self.config(MINIMAL.replace("  slug: acme/demo\n", "  slug: acme/demo\n  pr_title_pattern: \"[{ID}] {title}\"\n"))
        code, out = self.run_script(SCRIPT, "ready")
        self.assertEqual(code, 0, out)
        self.assertIn("WARN repo.pr_title_pattern:", out)
        self.assertEqual(out.strip().splitlines()[-1], "RESULT READY")

    def test_ready_rejects_non_mapping(self):
        self.config("- a\n- b\n")
        code, out = self.run_script(SCRIPT, "ready")
        self.assertEqual(code, 1)
        self.assertIn("must be a mapping", out)

    def test_ready_rejects_bad_yaml(self):
        self.config("a: [\n")
        code, out = self.run_script(SCRIPT, "ready")
        self.assertEqual(code, 1)
        self.assertIn("NOT_READY file: cannot parse", out)

    def test_unknown_command(self):
        code, out = self.run_script(SCRIPT, "nope")
        self.assertEqual(code, 2)
        self.assertIn("Usage:", out)
