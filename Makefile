AGENT ?= claude
FIXTURE ?= dummy-app

.PHONY: try-sdlc-skills

try-sdlc-skills: ## Create/reset a disposable sandbox repo with local sdlc-skills installed (AGENT=claude|codex|...)
	python3 -I test/evals/setup_sandbox.py --agent $(AGENT) --fixture $(FIXTURE) --reset
