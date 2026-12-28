# Agent Skills for Software Engineering

Reusable Agent Skills for practical software-engineering work.

Install only the capabilities you need, or use the complete catalog. Each Skill owns
one clear kind of work—such as repository mapping, implementation, review,
or external-AI collaboration—and keeps its authority boundary explicit.

## Quick Start

Browse the 14 available Skills:

```bash
npx skills@latest add idaibin/skills --list
```

Choose Skills interactively:

```bash
npx skills@latest add idaibin/skills
```

Install selected Skills globally for Codex:

```bash
npx skills@latest add idaibin/skills \
  --skill repo-map ask-ai \
  --global --agent codex
```

Install the complete catalog:

```bash
npx skills@latest add idaibin/skills \
  --skill '*' --global --agent codex --yes
```

See [INSTALL.md](INSTALL.md) for project installs, suggested sets, updates, removal,
and other supported agents.

## Catalog

| Skill | What it helps with |
| --- | --- |
| `work-retro` | Retrospect across work history and propose evidence-backed, context-scoped improvements. |
| `repo-map` | Scan, query, and render repository asset relationships, ownership, coverage, and drift. |
| `domain-modeling` | Resolve shared business terms, rules, lifecycles, and domain boundaries. |
| `product-spec` | Define accepted product behavior or reconstruct a scoped observed candidate from source evidence. |
| `api-spec` | Define native API contracts after business acceptance, or reconstruct source evidence as a non-normative observed candidate. |
| `ui-spec` | Turn an accepted visual source into a traceable UI contract. |
| `dev-tests` | Plan risk-based coverage and execute functional acceptance across APIs, pages, UI and business journeys. |
| `to-task` | Create and reconcile a durable project task ledger from accepted contracts and findings. |
| `dev-frontend` | Implement and validate frontend features, refactors, tooling, and selected-source UI work. |
| `dev-typescript` | Implement non-browser TypeScript and JavaScript services, CLIs, workers, MCP servers, libraries, and scripts across Node.js, Bun, and Deno. |
| `dev-java` | Implement Java and Spring changes against the repository's real build and runtime contracts. |
| `dev-rust` | Implement Rust features and refactors with ownership, safety, and behavior evidence. |
| `ask-ai` | Prepare or run explicitly authorized external-AI review, research, relay, and image workflows. |
| `human-writing` | Draft, rewrite, diagnose, and adapt source-grounded writing without changing its facts or voice. |

Repository audit, change review, Git delivery and application operations are available in
[Forgeway](https://github.com/idaibin/forgeway). `ask-ai` remains independent and
owns external-AI authorization, provider selection and response attribution.

## How They Work Together

Start with the Skill closest to the requested outcome. Add another owner only when the
task genuinely crosses an authority boundary.

```text
unknown repository -> repo-map
unclear product     -> domain-modeling / product-spec
API contract        -> api-spec -> matching implementation owner
UI contract         -> ui-spec -> dev-frontend
accepted contracts  -> to-task -> matching implementation owner
source change       -> matching dev-* owner (`dev-typescript` for non-browser TS/JS)
bounded audit       -> repository-audit (frontend / Java / Rust profile)
early risk/test design <-> product/UI and matching dev-* owner
layered acceptance  -> dev-tests -> change-review
change review       -> change-review
Git delivery        -> git-delivery
functional acceptance -> dev-tests -> host browser / existing API runner
browser/client/device proof -> authorized host controls (Forgeway profiles when installed)
external AI         -> ask-ai
```

Handoffs transfer scoped evidence, not permission. For example, implementation does
not authorize a commit, and an external review does not authorize source changes.
Every package is self-contained at runtime and can be installed independently.

## Find the Right Skill

The catalog lists installable Skills under `packages`. Search also returns three
`external_profiles` supplied by [Forgeway](https://github.com/idaibin/forgeway).
`repository-audit` inspects existing code, `change-review` assesses fixed changes,
and `git-delivery` handles authorized Git actions. These routing names identify
profiles within one installation. They do not grant permissions or prove that
a profile is installed. The capability contract's `package` field references the
declared routing owner in either collection.

From a source checkout, search by task, stack, capability, or boundary:

```bash
python3 scripts/search-skills.py "review release risk"
python3 scripts/search-skills.py "implement a Java migration" --json
```

The search uses [`skills-index.json`](skills-index.json). Runtime discovery continues
to use each package's portable `SKILL.md` metadata.

## Documentation

- [Product iteration requirements](docs/product/iteration.md), [solution](docs/plans/iteration.md), and [task ledger](docs/plans/iteration-tasks.md)
- [Installation and updates](INSTALL.md)
- [Skill authoring standard](docs/skills/skill-standard.md)
- [Routing and ownership](docs/standards/skill-routing.md)
- [Codex agent configurations](integrations/codex/README.md)
- [Repository contribution rules](AGENTS.md)
- [Package contribution rules](skills/AGENTS.md)

## Development

Run the repository's complete validation entry point before publishing changes:

```bash
bash scripts/check-skills.sh
```

Detailed validation rules live in [skills/AGENTS.md](skills/AGENTS.md#validation).
For bounded iteration, use the [change-to-check mapping](docs/plans/iteration.md#维护检查选择表)
to select focused checks and distinguish static, canonical and live evidence.

## License

Licensed under the [Apache License 2.0](LICENSE).

For dependency-free validation with an existing pinned Python environment, set
`PYTHON_BIN` to its executable and `SKILLS_USE_EXISTING_PYTHON=1`; the check verifies
the exact development dependency versions. Set `DESIGN_MD_PACKAGE_ROOT` to an existing
`@google/design.md@0.4.0` package for the DESIGN contract check. These bindings reuse
installed tools and do not install dependencies.
