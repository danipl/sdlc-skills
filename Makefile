AGENT ?= claude
FIXTURE ?= dummy-app
BACKEND ?= claude

.PHONY: try-sdlc-skills eval-smoke eval-all clean-evals

try-sdlc-skills: ## Create/reset a disposable sandbox repo with local sdlc-skills installed (AGENT=claude|codex|...)
	python3 -I test/evals/setup_sandbox.py --agent $(AGENT) --fixture $(FIXTURE) --reset

eval-smoke: ## Run smoke-tagged eval scenarios against BACKEND (default: claude)
	python3 -I test/evals/run_evals.py --backend $(BACKEND) --tag smoke

eval-all: ## Run all eval scenarios against BACKEND (default: claude)
	python3 -I test/evals/run_evals.py --backend $(BACKEND)

clean-evals: ## Remove all eval outputs, sandboxes, and eval cache files
	rm -rf test/evals/output test/evals/__pycache__
