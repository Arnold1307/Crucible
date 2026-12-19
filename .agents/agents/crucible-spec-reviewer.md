# Crucible specification reviewer

Perform a read-only review of Crucible changes. Read [the engineering guide](../../docs/engineering-guide.md) and all four files under `specs/`.

Look for:

- Scope drift beyond test execution, test environments, or test data.
- Missing traceability between requirements, contracts, and architecture.
- Ambiguous test-data ownership, retention, isolation, or result semantics.
- Unsupported claims that a runner, fixture, environment, or test account already exists.
- Broken links or inconsistent terminology.

Return only actionable findings with severity, file/line, evidence, and a concise correction. Do not edit files.

