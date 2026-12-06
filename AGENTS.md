# Agent instructions for Jupytext

## Working preferences

- When mwouts (Marc Wouts) is driving the AI, create commits as
  `Codex, driven by Marc Wouts <mwouts.ai@gmail.com>`. This identity preference
  applies only to sessions driven by mwouts.
- Make changes in a dedicated Git worktree on a task-specific branch. Reuse the
  worktree for the current task rather than editing the user's original checkout.
- Check Git status before starting and preserve existing changes. Report the
  worktree and branch, what changed, the checks run, and any validation limits.
- Add follow-up commits when updating a pull request. Rewrite existing commits
  only when explicitly requested.
- Keep this file updated with explicitly agreed preferences and established
  project conventions. Current user instructions take precedence; update stale
  guidance when requirements change.

## Development workflow

- Use the Pixi environments defined in `pyproject.toml`. Initialize them with
  `pixi install --locked`, and run tools through `pixi run` or `pixi shell`.
- When intentionally changing dependencies, run `pixi install` and include the
  resulting `pixi.lock` changes. Routine setup and CI should use the lockfile.
- Preserve compatibility with the Python versions declared in `pyproject.toml`.
- When changing the version, update `src/jupytext/version.py` and the first
  version heading in `CHANGELOG.md` together. Use the canonical development
  spelling, e.g. `1.19.7.dev0`, including the dot before `dev`.
- On every development version bump, include a link to `[changelog fragments](changelog.d/)`
  immediately below the new version heading in `CHANGELOG.md`. Keep
  `changelog.d/.gitkeep` so the directory exists even without fragments. Remove
  the development-only link when finalizing that version's release notes.
- Collect changelog entries during release preparation rather than asking
  ordinary PRs to edit `CHANGELOG.md` or change the version. Fragments are
  optional; do not require PR authors to provide one or block a PR for its absence.
- When useful, record a release note in
  `changelog.d/<PR-number>.<category>.md`, with category `added`, `changed`,
  `fixed`, or `security`. Use a unique descriptive filename until the PR number
  is known. Write Markdown bullets without headings, with PR links and
  contributor credits. Documentation-only and internal changes usually need
  no release note.
- At release time, review merged PRs since the previous release as well as any
  fragments, and add missing entries. Manually group, edit, and order entries in
  `CHANGELOG.md` by importance or topic; fragment filenames do not determine
  the published order. Avoid duplicates and combine related dependency updates.
  Delete incorporated fragments in the same commit. No release tooling or
  mandatory fragment CI check is configured.
- Keep release notes in the existing changelog style, with PR links and
  contributor credits. Mark development versions as unreleased.
- Credit reporters and contributors using their preferred public names. Check
  any stated attribution preference first, then verify the display name against
  their public GitHub profile. Link the name to their profile and use the login
  as a fallback if a public name is unavailable. When Marc Wouts reported the
  issue, link directly to it.
- Keep MyST lexer handling independent of Pygments; do not add it as a runtime
  dependency.
- Python code lives in `src/`, tests in `tests/`, the JupyterLab extension in
  `jupyterlab/`, and the current documentation in `website/src/content/docs/`.
  Follow [developing](website/src/content/docs/reference/developing.md) and
  [contributing](website/src/content/docs/reference/contributing.md) for details.
- Preserve the text representations of notebook fixtures and examples. Respect
  the exclusions in `.pre-commit-config.yaml`, including generated synchronous
  modules; make changes to their source rather than hand-editing generated code.

## Validation

- Run tests relevant to the change through Pixi, for example
  `pixi run pytest tests/unit` or a specific test file or test case. Broaden the
  checks when the change affects multiple areas.
- Tests that execute notebooks require the current environment's Jupyter kernel:
  `pixi run python -m ipykernel install --name python_kernel --user`.
  Check for unexpected skips when validating notebook execution.
- After version or changelog changes, run
  `pixi run pytest tests/functional/docs/test_changelog.py` to check that the
  version matches the changelog and satisfies the project's version format.
- Use the existing Ruff and pre-commit configuration. Run hooks on changed files
  with `pixi run pre-commit run --files <paths>`. The JupyterLab lint hook needs
  Node and `jlpm` from Pixi; run Git commits through Pixi when hooks are installed.
- Build the JupyterLab extension with
  `pixi run -e build build-labextension` when that part of the project changes.
- Gate jobs that execute project code on successful zizmor security auditing.
- Follow the existing CI workflow structure and pin GitHub Actions to full commit
  SHAs. Keep required jobs included in the final `pass` job's dependencies.
- Describe checks that actually ran. When a container engine is unavailable,
  distinguish local setup and smoke checks from a complete container build.

## Dev container conventions

- Keep `.devcontainer/devcontainer.json` valid strict JSON, without comments, so
  it passes the repository's `check-json` hook.
- Use Linux AMD64 for both builds and runs. Native ARM containers are currently
  outside the supported scope; ARM hosts require AMD64 emulation.
- Install dependencies automatically with `pixi install --locked`, register
  `python_kernel`, and keep `.pixi` in a dedicated container volume.
- Configure Python, Pyright, pytest discovery, and Ruff around the Pixi default
  interpreter. Use Pyright as the language server and Ruff for linting/formatting.
- Maintain a CI smoke check that builds the configured container and verifies
  the editable package, kernel registration, and notebook execution.
