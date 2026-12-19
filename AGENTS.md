# Agent instructions

Read [the engineering guide](docs/engineering-guide.md) and the specifications before editing Crucible.

- This repository currently defines a design; do not claim that a runner, environment, test account, or fixture is implemented.
- Preserve requirement IDs and trace test data/results across the relevant interfaces.
- Keep test execution, environment provisioning, and test-data ownership distinct where the specs do.
- Validate Markdown links and run `git diff --check`; do not claim runtime tests.

Use the [Crucible spec-change skill](.agents/skills/crucible-spec-change/SKILL.md) for authoring and the [Crucible reviewer](.agents/agents/crucible-spec-reviewer.md) for read-only review.

