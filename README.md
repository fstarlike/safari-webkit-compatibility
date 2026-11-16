# Safari & WebKit Compatibility Skill

An [Agent Skill](https://agentskills.io/specification) for finding and fixing real Safari problems on iPhone, iPad and macOS. It gives an AI coding agent a working method (scope, reproduce, audit, fix the root cause, verify, report) plus 20 reference guides, a dependency-free static audit script, a Web Inspector runtime probe and Playwright WebKit templates.

It also ships a read-only `safari-auditor` agent for Claude Code that runs the audit and returns prioritized findings without touching your files.

- **Author:** [Farzad Hoseinzade](https://delonix.biz)
- **Skill page:** [delonix.biz/skills/safari-webkit-compatibility](https://delonix.biz/skills/safari-webkit-compatibility)
- **Baseline:** Safari 27.2 stable, 27.3 beta, Safari Technology Preview 256 (reviewed 2026-11-16)

## What it covers

| Area | Examples |
|---|---|
| Viewport and layout | `100vh` vs `100dvh`/`100svh`, safe areas, dynamic toolbars, sticky/fixed overlays, keyboard and `visualViewport` |
| CSS and rendering | `@supports` fallbacks, prefixes that still matter, masks, backdrop filters, Flex/Grid edge cases, fonts, RTL |
| JavaScript and APIs | feature detection over UA sniffing, user-activation rules, ESM targets, `pageshow` and bfcache |
| Forms and auth | focus zoom, autocomplete, passkeys, ITP and third-party cookies, OAuth redirects |
| Media and graphics | inline autoplay, codecs, captions, canvas and WebGL context loss |
| PWA and storage | service workers, push, storage eviction, Home Screen web apps |
| Accessibility and performance | VoiceOver, Dynamic Type, reduced motion, LCP/INP/CLS, memory and battery |

Every finding is labeled `CONFIRMED`, `LIKELY`, `RISK` or `NOT_APPLICABLE` and prioritized P0 to P3. The skill never claims a site is "Safari compatible" from static checks alone.

## Install

### Claude Code (plugin, includes the agent)

```text
/plugin marketplace add fstarlike/safari-webkit-compatibility
/plugin install safari-webkit-compatibility@delonix
```

### Claude Code (skill only)

```bash
git clone https://github.com/fstarlike/safari-webkit-compatibility.git
cp -r safari-webkit-compatibility/skills/safari-webkit-compatibility ~/.claude/skills/
cp safari-webkit-compatibility/agents/safari-auditor.md ~/.claude/agents/   # optional
```

### Codex and other Agent Skills tools

Copy `skills/safari-webkit-compatibility/` into `.agents/skills/` in your project, or wherever your agent loads skills from. Copy the whole folder: `SKILL.md` alone loses the references and scripts.

## Usage

Ask your agent:

> Use the safari-webkit-compatibility skill to audit this site for Safari on iPhone and Mac. Target Safari 27.2 plus 26.6. Fix real defects, keep the visual identity, and give me the test matrix.

Or, in Claude Code, hand the read-only audit to the agent:

> Use the safari-auditor agent to check the storefront for Safari issues.

Run the static audit yourself (Python 3, no dependencies):

```bash
python3 skills/safari-webkit-compatibility/scripts/safari_static_audit.py /path/to/site --json /tmp/safari-findings.json
```

Its hits are risks, not confirmed bugs. Real Safari on a real iPhone and Mac is still the final check.

## Layout

```text
.claude-plugin/          plugin and marketplace manifests
agents/safari-auditor.md read-only audit agent (Claude Code)
skills/safari-webkit-compatibility/
  SKILL.md               method, gates and reading map
  references/            20 focused guides (01-versions … 20-real-device protocol)
  scripts/               static audit, runtime probe, MDN BCD check
  templates/             browser targets, audit report, bug report
  tests/                 Playwright WebKit config and smoke tests, audit unit tests
  examples/              safe-area CSS and media playback patterns
```

## License

[MIT](LICENSE) © Farzad Hoseinzade
