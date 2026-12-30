# Tasks: [SK-98] Fix five live test scenarios that do not pass on GitHub

- [x] 1.1 State the ready-or-draft stop in `sdlc-epic-delivery`; verify with `python3 -I test/check_skills.py`
- [x] 1.2 State the lowercase id in `sdlc-ticket-kickoff` and the first line of a reply in `sdlc-config` and `sdlc-pr-review`; verify with `python3 -I test/check_skills.py`
- [x] 2.1 Correct the setup of the two scenarios; verify that `sdlc_config.py ready` accepts both workspaces
- [x] 2.2 Remove the CI variables and the provider key from agent commands; verify with a unit test in `test/python/test_evals.py`
- [x] 2.3 Write each agent step to `stderr` as it happens; verify with a unit test in `test/python/test_evals.py`
- [x] 3.1 Run the five scenarios with a live agent and record the pass counts
- [x] 3.2 Run every command in `commands.lint`, `commands.typecheck`, and `commands.test`
