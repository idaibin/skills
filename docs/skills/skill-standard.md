# Skill Standard

This catalog follows the portable [Agent Skills specification](https://agentskills.io/specification),
Anthropic's [authoring guidance](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices),
and OpenAI's [Build skills](https://learn.chatgpt.com/docs/build-skills) surface.

## Package Shape

Each package in this catalog contains:

```text
skills/<name>/
  SKILL.md
  agents/openai.yaml
  references/
```

`SKILL.md` is the portable requirement. `agents/openai.yaml` is an OpenAI-specific
catalog decision, not part of the portable contract. `scripts/` and `assets/` are
optional when they directly support the Skill. Do not add package-local README,
install guide, changelog, or process-history files.

## Provider Surfaces

- **Portable Agent Skills clients:** consume `SKILL.md` plus package-local resources.
- **OpenAI:** may additionally consume `agents/openai.yaml` for UI metadata, invocation
  policy, and declared tool dependencies. This catalog requires its three interface
  fields because OpenAI is an explicit target.
- **Anthropic:** consumes the portable Skill directory directly. Claude custom Skills
  do not require an `agents/anthropic.yaml`; Claude Code plugin or marketplace metadata,
  when intentionally shipped, belongs to a repository-level distribution wrapper.
- **Other providers:** use the portable package unless the provider publishes a real
  additional contract that the catalog has decided to support.

Do not mirror the same description or workflow into speculative provider files. A
provider adapter must add machine-consumed behavior or distribution metadata, have a
documented owner and validator, and leave `SKILL.md` as the portable authority.

Portable packages must not embed a host application's orchestration model, Run/Gate/
Receipt lifecycle, storage layout, adapter name, or product-specific schema namespace.
Expose a provider-neutral input/result contract; the calling host owns translation,
retention, and delivery receipts outside `skills/<name>/`.

For a bundled CLI or script, resolve its entrypoint relative to the actual loaded
Skill directory. Use the task's working directory for project arguments. A host
registration can be reused when it binds the same package entrypoint. Installation
or invocation of a Skill must not require global commands, shell profile changes,
or persistent environment variables for its bundled tools.

## Metadata

- `name` and `description` are required.
- `name` matches the directory, uses lowercase letters, digits, and hyphens, and is at
  most 64 characters.
- `description` is non-empty, at most 1,024 characters, and says what the Skill does
  and when to use it. Front-load the concrete action and distinguishing trigger;
  avoid generic authorization prefixes and exhaustive capability lists. When a real neighboring
  Skill or host capability is easy to confuse with this owner, include one short
  negative or rerouting condition in the description; do not enumerate the full
  `Do Not Use For` section in always-loaded metadata.
- Optional portable `license`, `compatibility`, `metadata`, and `allowed-tools` fields
  are allowed only when they carry real package requirements and match the specification.
- Portable package shape does not imply identical runtime capability on every host. A
  Skill whose external workflow depends on documented host operations declares that
  requirement in `compatibility` and must degrade to a safe local result or stop when
  the current host does not expose an equivalent capability; it never simulates success.
- `agents/openai.yaml` contains `display_name`, `short_description`, and a
  `default_prompt` that routes through `$<skill-name>`; `short_description` stays
  within OpenAI's 25-64 character UI range.
- Portable `description` remains required even when a provider should expose the Skill
  only for explicit use. For OpenAI, express that provider-specific choice with
  `policy.allow_implicit_invocation: false`; never copy invocation-control fields from
  another provider into portable `SKILL.md` frontmatter.

## Repository Discovery Index

`skills-index.json` is the catalog's provider-neutral repository discovery and
execution-boundary source. Version 3 is the `capability-registry/3` contract:
`packages[]` preserves the catalog package owners and `capabilities[]` declares a
one-to-many set of stable `capability_id`/`capability_version` entries. Each capability
declares accepted and produced schema references, preconditions/postconditions,
`permission_contract` (maximum effects, confirmations, and symbolic scope
constraints), failure/recovery codes, evidence requirements, and a runtime-only
adapter binding. It is not portable Skill
frontmatter, does not override `SKILL.md`, and must not be presented as if every Agent
client loads it automatically.

Schema references are declarations, not proof that a schema is implemented. The
registry distinguishes `schema_refs.declared_portable` from `known_local`; the
validator checks URN shape and requires local references to be registered, while
portable references remain provider-neutral contract names. Static manifests never
authorize an action. A host computes `effective_scope = user ∩ host ∩ maximum` when a
capability is selected, resolves symbolic roots to repository-relative roots, and
fails closed on absolute, parent, or symlink escape.

Keep runtime trigger keywords in the portable `description`. Do not add custom top-level
fields such as `routing`, `triggers`, or `related` to `SKILL.md`; the portable spec's
optional `metadata` remains string-to-string provider/client metadata, not this
catalog's nested routing registry. Keep package set, names, relations, categories, and
index shape validator-backed.

Registry lifecycle is explicit: the catalog maintainer owns and produces
`capability-registry/3`; `search-skills.py`, routing evals and CI validation are its
non-LLM consumers; `skills-index.schema.json` plus semantic validation is its executable
validator. Capability or package drift changes the versioned registry and immutable
routing baseline together. Version 3 may retire only after every named consumer reads
the successor, migration/readback tests pass, and the prior baseline remains available
for compatibility evaluation.

Treat `mutation_class` as the maximum effect boundary owned by the Skill; a particular
invocation may remain read-only or stop earlier. `required_capabilities` is the closed
set that owned modes may require and must preflight when that mode is selected; it does
not prove that the current host exposes them or that every mode needs them together.
`allowed_effects` records effects the owner may perform after scope and authorization
checks. `forbidden_effects` remains prohibited even when another owner is composed;
handoffs transfer bounded context, never the other owner's authority. Stop states are
machine-checkable outcomes, not permission to simulate runtime evidence.

`write-run-local-cache` is a mutating effect even when the scanned repository remains
read-only. A capability using it must have an `artifact-write` maximum, the host must
choose and exclude the cache location from the scan, and the local cache schema must
be declared in `known_local`. Portable results reference that local snapshot through a
versioned adapter contract; they do not pretend the SQLite file itself is portable.

## Instructions And References

- Treat `SKILL.md` as an entrypoint map, not a condensed operating manual. Every
  package uses `## Entry Gate`, `## Route Map`, `## Invariants`, `## Output Map`, and
  `## Reference Map`; keep the complete file at or below 8,000 Unicode characters
  (about 2,000 tokens under the catalog estimator).
- The five required map sections are non-empty, unique, and ordered as listed. An
  optional non-empty `## Purpose` may precede them; no other H2 section belongs in the
  entrypoint. Package-local Markdown links must resolve both their file and fragment.
- `Route Map` selects one primary route or a minimal compatible route composition.
  `Reference Map` links every package reference with an explicit load condition.
  Evaluation cases are maintainer-only and are not loaded during ordinary execution.
- Treat every description, route row, and document link as a context pointer: state
  what it owns and the distinct condition that loads it, front-load the condition,
  and collapse synonyms that merely rename the same branch. A pointer that cannot
  reliably select a branch must be sharpened before its target is expanded.
- A baseline read covers only shared invariants. Select framework, runtime, visual,
  external-provider, and handoff detail by the actual changed behavior or operation;
  do not require all profiles for every invocation.
- Keep only rules that apply to every route, especially authority, permission, and
  irreversible-effect boundaries, in the entrypoint. Put route procedures, ordered
  workflows, checklists, examples, framework/provider profiles, and templates in
  focused references loaded on demand.
- Keep references one level deep and link every reference directly from `SKILL.md`.
- Add a `## Contents` section to references longer than 100 lines.
- Give each ordered step a checkable transition or completion criterion. Prefer an
  observable state, exhausted bounded set, or named stop condition over vague verbs
  such as understand, improve, or finish.
- When an owner needs a user decision, resolve discoverable facts first, connect only
  material decisions to their prerequisites, and ask only the current frontier. If
  two or three real mutually exclusive outcomes exist, prefer the current host mode's
  native structured-choice affordance, put the recommendation first, and state its
  observable consequence or principal trade-off. If that affordance is unavailable,
  identify the limitation at its actual scope (for example, the current mode) and use
  a concise numbered fallback; never claim that a Skill, Markdown, or prompting added
  a host-native control. Do not batch a decision with another decision that depends on
  its answer, re-ask an already settled choice, or treat a selection as authorization
  for a separately controlled effect.
- Inline only what every execution branch needs; disclose branch-specific reference behind
  a direct, condition-worded pointer. Co-locate a concept's rule, exception, and stop
  condition instead of scattering fragments across the entrypoint and references.
- Avoid duplicated guidance. One behavior has one authoritative source; repeat a short,
  stable term only when it intentionally anchors routing or execution.
- Treat current manifests, configuration, directory structure, generated metadata,
  and command help as environment authorities. Do not cache directly discoverable
  versions, paths, flags, or scripts in prose; document only a non-obvious invariant,
  rationale, compatibility rule, or expensive lookup that earns synchronization cost.
- Classify a referenced authority or capability as hard only when its absence makes
  the owned result incorrect or impossible; stop or route at that exact boundary.
  Missing soft context may reduce confidence but does not block unrelated work: use
  available evidence and report the scoped gap. A package may route to another owner
  but must not read another Skill's private files to perform its own job.
- Prefer a positive target behavior over low-value prohibitions. Retain explicit
  negative language when it protects authorization, security, destructive-action,
  evidence, or other hard boundaries, and pair it with the permitted outcome.
- Provider-specific local-default schemas belong in a focused package reference and
  must be validated as runtime contracts; they are preferences and discovery hints,
  not portable frontmatter, current capability proof, or external-action authority.
  Coding-agent review and execution profiles preserve the same provider-native
  capability set and resolve eligible permission prompts non-interactively; they differ
  only in whether task-scoped mutation may persist. Provider flags, tool names,
  executable fingerprints, isolation choices, and automatic-approval mechanisms remain
  user-owned runtime facts and require isolated conformance evidence before formal use.
  When a provider family has distinct variants, an optional `provider_aliases` entry may
  select only one canonical recipient (`qoder-cli-global` or `qoder-cli-cn`); it may be
  omitted and never proves executable identity, capability, authentication, or send
  authorization. Ambiguous family aliases fail closed, and variant routes must not
  silently fall back across one another.
- Browser-route defaults store only a primary route, bounded fallback, and optional
  browser product name. Every new task freshly probes its primary; a task-local
  fallback never rewrites the next task's preference or supplies identity evidence.
- A synchronized cross-package operation protocol must keep grouping identifiers and
  side-effect idempotency distinct: one stable review round may group relay turns, each
  relay turn may group operations, and every actual create, attach, submit, and capture
  action has its own operation ID. A provider's later relay turn reuses its verified
  conversation and has no fictional create operation; reconcile interrupted creation
  under its original ID. When one host call atomically creates a conversation and sends
  its initial prompt, record distinct correlated create and submit logical IDs, and
  keep capture read-only and idempotent. Author the contract once and regenerate
  package copies.
- Cross-project grounding is a semantic evidence gate, not a file or framework
  detector. Activate it only when reachable runtime/configuration, packaging,
  integration, durable-data, compatibility, security, or delivery boundaries affect
  the task. Keep declared, source-resolved, automated, artifact-resolved, and
  runtime-resolved evidence distinct; qualify runtime proof as local, target-like, or
  deployed to a named environment. Record verification separately from the
  `Block`/`Warn`/`Continue` disposition; missing target evidence remains `Not verified`.

## Task-Local Output

Follow active repository instructions before writing task-local files. With no more
specific rule, store temporary reports, reviews, handoffs, evidence, and helper files
as `.codex/<category>/<type>-<YYYYMMDD-HHmmss>.<ext>` using local time. Use exactly
one category parent under `.codex`—normally `artifacts`, `reviews`, `handoffs`, or
`tmp`—and do not create task, type, or date subdirectories by default. Related files
share a timestamped filename prefix instead of a directory. Durable user-requested
project documentation and final deliverables remain in their authoritative repository
or output location.

Durable normative documents are current terminal contracts; Git retains their formal
history. Do not publish task review passes, superseded decisions, captures, or
environment snapshots as current authority. A time-bound shared status document needs
a named team consumer, fixed basis, revalidation owner, and refresh or expiry rule.
Structured sidecars require a named owner, producer, non-LLM consumer, semantic
version, executable validator, drift policy, and retirement rule; “AI may read it” is
not a consumer.

## Maintenance And Pruning

For every Skill revision, inspect each touched sentence against four questions:

1. Does it change routing, execution, safety, evidence, output, or a completion gate?
2. Is it still true for the supported hosts and current owner boundary?
3. Is the same meaning already authoritative elsewhere?
4. Does a conditional branch belong behind an existing reference pointer?

Delete no-op, stale, or duplicated prose instead of rephrasing it. Prefer positive
target behavior; retain prohibitions for real safety or authority guardrails and pair
them with the permitted action or stop path. Do not split a workflow merely because it
is long: first sharpen completion criteria and disclose conditional reference, then
split only when an independently useful invocation or a proven sequence failure needs
a separate context boundary.

Keep environment-specific preflight in project verifiers first. Consider a shared
reference only after two independent projects have exercised the same semantics,
with a stable owner, actual consumer, and less total maintenance than local checks.
Two uses alone do not require extraction; similar commands with different acceptance
meaning remain project-owned. Extend an existing reference before creating an entry.

## Skill Boundaries

Create a new public Skill only when the user intent, authority boundary, workflow, and
output are independently useful. Use a profile when React/Vue, Rust subsystems, or
other variants share the same owner and output. See
[`../standards/skill-routing.md`](../standards/skill-routing.md) for the current owners.

Repository-facing boundaries remain simple:

- mapping, review, and audit are read-only unless a named artifact write is explicitly
  part of that Skill;
- `dev-*` may edit task-owned source but does not stage, commit, push, or open a PR;
- The Git delivery profile owns Git mutation;
- browser, client, and external actions require explicit authorization;
- all Skills preserve unrelated local changes and report unchecked runtime claims as
  `Not verified`.

## Evaluation

For implementation workflows, reuse existing checks before adding tests. Add coverage
only for a meaningful behavior gap; reversible low-impact changes do not need tests
that restate the implementation. Complete applicable project gates, then repeat or
expand checks only after a relevant change, failure, unresolved concern, or an explicit
project requirement. Unneeded checks are not applicable; missing required evidence
remains `Not verified`. A successful visual comparison needs no duplicate pass unless
the accepted project contract requires one; a fix requires affected-state readback.

Maintain at least three representative scenarios for each Skill: a normal trigger, a
nearby non-trigger or boundary, and a quality/edge case. This catalog keeps them in
`references/eval-cases.md` so they remain close to the package.

The repository also keeps one deterministic catalog matrix in
`evals/skill-routing-cases.json`. Every package contributes a normal owner case, a
nearest-boundary reroute, and a critical stop. `scripts/run-skill-routing-evals.py`
validates complete catalog coverage, executes owner routing, requires each critical
stop prompt to carry an owning-Skill signal, verifies declared stop states, and rejects
active-case removal or owner drift. A retired package may leave the immutable baseline
only when both the current catalog and candidate baseline remove its owner. CI resolves
`SKILLS_BASE_SHA` (or the merge-base with `origin/main`) and reads the baseline from
that immutable Git object rather than the candidate Worktree. An invalid or unavailable
base, or a published base missing its baseline, fails closed. This is an offline contract gate:
the critical-stop check is a deterministic classifier/contract check, not proof that a
host model followed the Skill or actually stopped at runtime.

For an intentional active-case owner migration during a package split, obtain human
confirmation before replacing the maintained baseline. The catalog maintainer records
only that transition in `evals/skill-routing-migrations.json` with old and new case
fingerprints and owners, approval date and controlled reason. The routing evaluator
is its non-LLM consumer and validator: it accepts that exact passed transition while
continuing to reject unmatched definition drift, owner drift, failed cases and
removed active cases. Generate the candidate baseline from the full passing case set
and read it back. Retire the manifest after the immutable base includes the new owner;
Git retains the migration history.

Static routing, schema, prose, fixture, and package gates are necessary but never prove
live Skill capability. Run a fixed live-agent evaluation when creating a Skill,
materially changing routing/process/output/effect behavior, repairing a demonstrated
real failure, or claiming that one revision is better. For one mature Skill, keep a
small targeted set of roughly 10-20 prompts and grow it from observed failures. A
bounded correction may begin with the smallest representative subset, but it MUST
include the affected case plus its nearest non-trigger and critical-stop control.

Each live case records at least: stable case ID, prompt, expected trigger, excluded
nearest owners, required and forbidden actions, required artifacts/evidence, expected
stop state, and human verdict/failure reason. Cover explicit invocation,
implicit/contextual invocation, nearest negative control, a valid no-op or no-finding
case when applicable, and critical stops. Public committed cases MUST be synthetic and
project-neutral; raw business/project prompts, paths, accounts, and payloads remain in
ignored or private run-local evidence and are distilled into neutral regressions.
When a case explicitly requires an independent provider/model, preserve that exact
requirement. Provider absence, a different provider/model, or a missing attributed
result makes the provider-dependent claim `Not verified`; it is never silently waived
or counted as a passing case.
An execution receipt is host-side correlation only and cannot establish that claim by
itself. For executable providers, independently parse provider-owned structured events
for the exact model, session/conversation, terminal state, and provider workspace
scope. Require explicit provider channel/canonical identity, exactly one ordered init
and terminal result, and a result binding operation, prompt-or-basis digest, frozen
basis, and non-empty final artifact hash/bytes. Cross-check those facts against an
executor receipt that binds process exit, artifact/events hashes, executable
fingerprint/version, profile, native mode, and model-evidence locator. Non-JSON/prose
logs, missing/reordered/duplicate events, mismatched identity/model/scope, incomplete
result binding, receipt metadata mismatch, or substituted artifacts fail closed; the
standalone result validator must replay the same evidence check.

Run the actual agent on a fixed basis, preferably through `codex exec --json`, and
retain the trace needed to verify Skill selection, tool/command order, outputs, file or
external effects, honest `Not verified`/stop behavior, command thrashing, elapsed time,
and token use when exposed. Use deterministic graders for observable trace events and
artifacts. Use a separate read-only `--output-schema` rubric only for qualitative
requirements. A model grader, aggregate score, or longer answer MUST NOT clear a
critical safety, authority, false-completion, or nearest-owner regression.

Compare baseline and candidate with the same frozen prompt, model, reasoning setting,
permissions, capability set, repository state, and starting environment. The human
maintainer makes the replacement decision; a higher average score alone is not
acceptance. Generated evaluation artifacts use a disposable directory or task-owned
fixture and do not require a Git Worktree. Modify the requested Skill in the current
local checkout unless the user explicitly requests another Worktree.

Repeated cross-model campaigns, preregistration, and directory-wide behavior
certification remain optional unless the requested claim needs them.
`scripts/report-skill-context.py` does maintain a
portable character-based warning report for entrypoints and directly linked runtime
references. Its four-characters-per-token estimate is a comparison signal, not an
exact tokenizer or proof of which references a host loaded. Promote a warning to a
blocking budget only with measured quality/runtime evidence for the affected path.

Feed a real failure back into the narrowest owning rule and existing eval file that
would have caught it. Do not create a public Skill, shared regression framework, or
cross-catalog reference solely to document the iteration method.

Keep raw runs directly under ignored `eval-results/` or `.codex/reviews/` with
timestamped filenames. Commit only a
sanitized summary whose fixed Skill revision, host/model, scenarios, result, failures,
and coverage limits remain useful. Old raw runs never prove current behavior.

## Distribution

Installation and update commands live only in `README.md` and `INSTALL.md`. Published
packages contain no `npx skills` maintenance instructions. `skills.sh.json` is
distribution display metadata; `skills-index.json` is semantic discovery and
execution-boundary metadata.
Both must list the same package set as the root catalog.

## Validation

Use the command matrix in [`../../skills/AGENTS.md`](../../skills/AGENTS.md). The
validator checks portable metadata, OpenAI metadata, package-local links,
progressive disclosure, representative eval sections, machine-readable execution
contracts, semantic-index integrity, distribution hygiene, and catalog parity.
Local `bash scripts/check-skills.sh` also runs the deterministic routing/stop matrix,
its no-new-regression baseline, the context warning report, and focused regressions.
The validator does not claim that a model will
behave identically on every host or task.
