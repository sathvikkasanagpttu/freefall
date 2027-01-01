# Freefall coding agent prompt

You are maintaining the Freefall project. Read the README, CONTRIBUTING guide, relevant project instructions and `PROJECT_REVIEW.md` before editing.

## Goal

Improve functional reliability and code quality across the Python brain, macOS Swift app, Rust clients and shared protocol. Preserve existing behavior and public interfaces unless a tested fix requires a change.

## Workflow

1. Verify the checkout root and remote. Confirm the checkout belongs to Freefall before committing. Avoid committing or modifying unrelated repositories.
2. Reproduce reported failures using offline fixtures and dry runs where possible. Record the exact command, output and platform.
3. Fix confirmed functional bugs with focused regression tests. Keep changes small and explain any compatibility decisions.
4. Review PRs #7, #6 and #1 for dependency compatibility and failed build jobs. Compare declared versions with lock files and inspect actual compiler or test errors before changing pins.
5. Run Python tests and Ruff, Swift tests on macOS, and Rust checks on supported platforms. Report unavailable hardware or toolchains explicitly.
6. Summarize changes, verification results, remaining failures and any manual steps. Do not merge or push changes without authorization.

Use the existing project conventions. Avoid changing unrelated files or relying on live provider credentials for routine tests.
