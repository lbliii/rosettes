# Security Policy

Rosettes has no separate security guide in docs/. This file records a short threat model for contributors and coding agents, based on observed behavior and the existing tests. It does not change any security contract.

## Reporting a vulnerability

Do not open a public GitHub issue for a suspected vulnerability. Contact the maintainers privately through the repository owner, and allow time for a fix before public disclosure. TODO(lawrence): confirm the preferred private reporting channel for Rosettes.

## Threat model for contributors and agent autonomy boundaries

### Assets

- The integrity and safety of HTML pages that include highlighted code, especially when the code comes from untrusted users.
- Availability of services that highlight untrusted code (CPU use).
- Release artifacts published to PyPI as rosettes.

### Trust boundaries and attacker capabilities

- **Untrusted source code.** Attackers control code that an application highlights and embeds in HTML. The HTML formatter escapes source text (src/rosettes/_escape.py). Observed on dded9bd: for all 60 languages, hostile markup such as <script> and <img onerror=...> in code was emitted only as escaped text, with no new tags or event-handler attributes.
- **Pathological inputs.** Lexers are state machines intended to run in linear time. Observed on dded9bd: across all languages, the slowest pathological inputs (deep parentheses, nested comments, long lines, unclosed strings, angle brackets) highlighted in under 0.35 s locally. tests/security/test_redos.py::test_lexer_linear_scaling compares wall-clock times and failed intermittently on a loaded local machine.
- **Terminal output.** The terminal formatter emits ANSI escapes; applications that print untrusted code to terminals should consider escape handling.
- **Supply chain.** Releases publish from GitHub releases (python-publish.yml). Treat dependency and workflow changes as security-relevant.

### What coding agents may do freely

- Read repository files; run make lint, make ty, the test suite, and make verify-personas.
- Create isolated worktrees and branches, and commit locally.
- Create detached temporary worktrees of downstream checkouts for the downstream persona.

### What requires explicit owner approval

- Pushing to main, force-pushing, merging, tagging, publishing to PyPI, or changing repository or ruleset settings.
- Changing HTML escaping, token output contracts, CSS class names, or a public security contract.
- Sending external messages, issues, or PRs, including vulnerability reports.
