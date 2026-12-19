AGENT ?= claude
FIXTURE ?= dummy-app

.PHONY: try-sdlc-skills clean-evals

try-sdlc-skills: ## Create/reset a disposable sandbox repo with local sdlc-skills installed (AGENT=claude|codex|...)
	python3 -I test/evals/setup_sandbox.py --agent $(AGENT) --fixture $(FIXTURE) --reset

clean-evals: ## Remove all eval outputs, sandboxes, and eval cache files
	rm -rf test/evals/output test/evals/__pycache__
