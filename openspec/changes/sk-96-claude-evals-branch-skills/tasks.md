# Tasks: [SK-96] Make Claude live tests use the branch's own skills

- [x] 1.1 Update the `claude` preset in `test/evals/run_evals.py`; verify with task 1.2
- [x] 1.2 Update the preset unit test in `test/python/test_evals.py`; verify with `python3 -m unittest discover -s test/python`
- [x] 2.1 Explain the preset in `test/evals/README.md`; verify with `output_lint.py --kind artifact`
- [x] 3.1 Run the preset live and check which skill copy the agent loads
- [x] 3.2 Run every command in `commands.lint`, `commands.typecheck`, and `commands.test`
