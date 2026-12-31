# Agent instructions

Read [the engineering guide](docs/engineering-guide.md) and the specifications before editing Crucible.

- Code lives in `src/crucible/`, tests in `tests/`. The specs describe a wider target; the README section "Grenzen" lists what is missing. Keep it truthful.
- Preserve requirement IDs and trace test data/results across the relevant interfaces.
- Keep test execution, environment provisioning, and test-data ownership distinct where the specs do.
- Run `pytest`, `python demo/run_demo.py` and `git diff --check`; validate Markdown links.

Use the [Crucible spec-change skill](.agents/skills/crucible-spec-change/SKILL.md) for authoring and the [Crucible reviewer](.agents/agents/crucible-spec-reviewer.md) for read-only review.

## Agents and skills for this code

Read the matching file before you start; Claude Code loads them by itself.

| File | Use for |
|---|---|
| [`crucible-kriterium-beleg`](.claude/skills/crucible-kriterium-beleg/SKILL.md) | Skill: Akzeptanzkriterien und Testbelege in Crucible |
| [`crucible-teststufe`](.claude/skills/crucible-teststufe/SKILL.md) | Skill: Teststufe, Wiederholung oder Quarantäne in Crucible ändern |
| [`crucible-testdaten`](.claude/skills/crucible-testdaten/SKILL.md) | Skill: Erkennung personenbezogener Testdaten in Crucible anpassen |
| [`crucible-beleg-reviewer`](.claude/agents/crucible-beleg-reviewer.md) | Agent: Prüft Crucible-Änderungen darauf, ob ein Testlauf oder Kriterium zu Unrecht als belegt gilt |
