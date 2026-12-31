---
name: crucible-spec-change
description: Use when changing Crucible requirements for test execution, test environments, test data, interfaces, or architecture.
---

# Crucible spec change

Read [the engineering guide](../../../docs/engineering-guide.md) and all four [`specs/`](../../../specs/) documents before making changes.

## Checklist

1. Confirm the change belongs to Crucible's testing scope and identify the test activity, environment, data, and result it affects.
2. Preserve requirement IDs and align changes across vision, requirements, interface/event definitions, and architecture.
3. Define ownership and lifecycle for test data and environments; do not conflate reusable fixtures with generated run data.
4. Label proposals and open decisions. Do not claim CI integration, a runnable test service, or sample accounts without repository evidence.
5. Compare each claim with `src/` and the README section "Grenzen": the specs describe more than the code does. Run `pytest`, `python demo/run_demo.py` and `git diff --check`, and check Markdown links.

