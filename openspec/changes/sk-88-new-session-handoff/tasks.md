# Tasks: [SK-88] New session handoff after ticket creation

## 1. SKILL — handoff and audit guidance

- [ ] 1.1 Update `skills/sdlc-ticket-create/SKILL.md` and `references/templates-and-reports.md` to remove immediate post-creation audit recommendations and propose a new first-subtask kickoff or epic-delivery session; verify with `output_lint.py --kind artifact --template` on both files and confirm no automatic stage or implementation change.
- [ ] 1.2 Update `skills/sdlc-grill/SKILL.md` and `references/checklist-and-record.md` to clarify the implementation handoff while keeping audit for pre-work sizing; verify with `output_lint.py --kind artifact --template` on both files.
- [ ] 1.3 Clarify `skills/sdlc-ticket-audit/SKILL.md` as existing-ticket review and preserve its research, read-only, and confirmed-decision guards; verify with `output_lint.py --kind artifact --template` and `python3 -I test/check_skills.py`.
- [ ] 1.4 Update `skills/sdlc-config/SKILL.md` `## Skill family` if the audit description changes; verify paired catalog synchronization with `python3 -I test/check_skills.py`.

## 2. TEST — focused static checks

- [ ] 2.1 Add focused handoff-text and paired-catalog checks to `test/check_skills.py` with unit coverage in `test/python/test_check_skills.py`; verify with `python3 -I test/check_skills.py` and `python3 -m unittest discover -s test/python`.
- [ ] 2.2 Reuse `test/python/test_paired_files.py` for paired-section behavior without changing runtime code; verify with `python3 -m unittest test.python.test_paired_files`.

## 3. DOCS — paired catalog and conditional diagram

- [ ] 3.1 Synchronize `README.md` `## Skills` and `skills/sdlc-config/SKILL.md` `## Skill family` if summaries change, preserving SK-86 and SK-87 shared-file edits; verify with `output_lint.py --kind artifact --template` on both files.
- [ ] 3.2 Update the README Define diagram only if it contains a post-creation audit recommendation; otherwise leave it unchanged and verify the conditional decision with a focused text check.

## 4. Verification — full project gate

- [ ] 4.1 Run the lint loop in `.agents/sdlc.yaml` and `python3 -I test/check_skills.py`; verify every lint and static check passes.
- [ ] 4.2 Run `python3 -m py_compile skills/*/scripts/*.py`, `npm test`, and `python3 -m unittest discover -s test/python`; verify all commands pass.
