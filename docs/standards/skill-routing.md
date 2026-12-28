# Skill Routing And Design Standard

A public Skill represents a stable user intent and execution owner. Technology names
and checklist categories remain profiles when they share the same authority, workflow,
and output.

## Current Owners

The catalog lists installable Skills under `packages`. Search also returns five
`external_profiles` supplied by [Forgeway](https://github.com/idaibin/forgeway).
`ui-spec` defines visual contracts, `dev-frontend` implements them,
`repository-audit` inspects existing code, `change-review` assesses fixed changes,
and `git-delivery` handles authorized Git actions. These routing names identify
profiles within one installation. They do not grant permissions or prove that
a profile is installed. The capability contract's `package` field references the
declared routing owner in either collection.

This table is the human navigation view. `skills-index.json` v3 is the
machine-readable Capability Registry authority: `packages[]` owns routing and maximum
mutation boundaries, while `capabilities[]` provides stable IDs/versions and typed
input/output, precondition, failure, evidence, and runtime adapter contracts. Portable
activation remains in each `SKILL.md` description. A composed owner
plan never transfers authorization: for example, `dev-frontend -> git-delivery`
means implementation finishes before separately authorized Git delivery.

Capability selection is not permission. Runtime must intersect the explicit user scope,
host policy, and selected capability maximum (`user ∩ host ∩ maximum`), resolve symbolic
roots safely, and stop on missing authorization, incompatible versions, unavailable
adapters, or scope escape. Search output may expose the declared capability contract and
an `effective_scope` calculation marker, but static registry data cannot claim runtime
identity, installed adapters, or completed evidence.

| Skill | Owns | Mutation |
| --- | --- | --- |
| `work-retro` | bounded personal/cross-project work-history retrospectives and scoped improvement proposals | requested retrospective artifact only; never persistent rules or task execution |
| `repo-map` | repository asset scans, bounded graph queries, coverage/drift checks, and derived navigation views | isolated graph snapshots, run-local cache, and explicitly requested derived map artifacts only; never repository guidance |
| `domain-modeling` | shared business terms, rules, and ambiguity | named fact source only |
| `product-spec` | feature behavior, scope, states, and acceptance | named product artifact only |
| `api-spec` | native API wire contracts and OpenAPI authoring or validation after business decisions | named native contract artifacts only |
| `ui-spec` | traceable selected-source UI specification, source/current/target deltas, with project-declared shared design/token/component owners and per-slice Feature Specs | specification artifacts only |
| `dev-tests` | risk-based coverage, authorized functional acceptance, correlated API/UI/business evidence and existing checks | scoped test artifacts; no source/test implementation, browser/client mechanics or Git |
| `to-task` | durable task-ledger creation and reconciliation from accepted contracts, findings, and evidence | named task artifact only |
| `change-review` | current Worktree/index or fixed revision review, including conditional selected-source visual completion and documentation-authority review | read-only |
| `dev-frontend` | requested frontend implementation and project-native UI guidance, plus selected-source mapping and risk-matched visual closure | source files |
| `dev-typescript` | requested non-browser TypeScript/JavaScript implementation for Node.js, Bun, or Deno | source files |
| `dev-java` | requested Java/Spring implementation and migration | source files |
| `dev-rust` | requested Rust implementation | source files |
| `repository-audit` | bounded existing frontend, Java, and Rust audit profiles, including selected-source visual fidelity | read-only |
| `git-delivery` | authorized execution-durability commits plus final history normalization, review-branch publication, integration, push, and cleanup | Git |
| `ask-ai` | local request packages and authorized named external-AI collaboration | local artifact or authorized external action |
| `human-writing` | source-grounded drafting, rewriting, diagnosis, and adaptation | requested writing output |

## Split Or Profile

Create a new Skill only when all are materially distinct:

1. user intent;
2. authority or mutation boundary;
3. workflow and stop condition;
4. independently useful output.

Otherwise add a focused reference/profile to the existing owner. React and Vue remain
inside frontend Skills; Node.js, Bun, and Deno remain runtime profiles inside
`dev-typescript`; Java/Spring and Rust subsystem checks remain inside their language
Skills. A future Python Skill should appear only after repeated real
implementation work shows that its workflow and domain knowledge justify an
independently maintained package. Java reached that threshold through repeated Maven
and Gradle work across legacy Java 8/Spring Boot 2 and modern Java 17+/Spring Boot 3+
services with distinct security, transaction, persistence, integration, and migration gates.

For runtime evidence use authorized host controls, including the matching Forgeway
profile when available. Select the operator by the required result. The browser
operator owns page, DOM and network evidence, including pages in mobile browsers.
The desktop client operator owns desktop applications and their embedded WebViews.
The device operator owns mobile device and app lifecycle, native UI and embedded WebViews.
A cross-surface flow may hand off a bounded observation while preserving the original
device, app, browser context and authorization. Native computer controls, browser
protocols and device CLIs remain adapter options when the current host can bind the
exact target and verify the required result. Their availability is not authority.

## Shared Code Quality Model

Cross-language quality principles live in one synchronized protocol rather than
being redeclared by every Skill. Language/framework references refine
reachability and semantics; owner Skills apply the stage meaning:

| Owner | Quality question |
| --- | --- |
| `change-review` | Did the fixed basis introduce, expand, expose, or directly depend on the issue? |
| `repository-audit` | What currently exists inside the declared language profile and path scope? |
| `dev-frontend` / `dev-typescript` / `dev-java` / `dev-rust` | How does the authorized change avoid the issue and remove only what it makes obsolete? |

Duplication, dead/unused code, over-design, pass-through layers, and hidden
coupling are findings only after reachability, concrete impact, precise owner,
stage attribution, and falsifiable verification are established. React, Vue,
Vite/Rolldown, Java/Spring/Maven/Gradle, Rust/Clippy, async, FFI, and similar details stay in their domain
profiles. They do not create a new public Skill or an unconstrained whole-repo
scan inside `change-review`.

## Composition

Start with the closest owner. Add a handoff only when the user's requested outcome
actually needs another owner to act now. Handoffs transfer bounded context, never
authorization. Ephemeral planning and diagnosis use host capabilities and repository
instructions. Durable task decomposition and ledger reconciliation use `to-task`.

A phase boundary does not revoke authority already supplied by the user. The
coordinator continues the remaining authorized steps through their owners without
reconfirmation. A missing evidence layer blocks only dependent claims or actions;
it neither grants new permissions nor makes the whole requested outcome complete.

Illustrative owner handoffs, not a waterfall or a required sequence:

```text
repo-map -> domain-modeling/product-spec -> api-spec/ui-spec -> to-task -> dev-* -> dev-tests -> change-review -> git-delivery
```

`dev-tests` also participates during product/UI design and implementation: early risk,
testability and example design feed back to their owners. Unsettled assumptions remain
provisional; final acceptance uses agreed oracles and current evidence. Each iteration
selects applicable checks by actual risk, not by completing stage names. Iteration uses
focused checks; final submission and authorized integration require the complete
applicable project gate on their actual assembled basis, with justified evidence reuse
where project rules permit. A blocked required gate stays open.

For an explicitly authorized `ask-ai` sequential relay, keep the frozen basis and
external-action boundary intact: all configured providers must approve the same
candidate for success, `changes-requested` may continue only within the configured
turn cap, and provider-authored replacement text remains a proposal unless explicit
promotion authority plus local frozen-constraint verification exists. Route/evidence
failure, malformed verdicts, basis drift, semantically destructive required redaction,
and turn exhaustion remain `incomplete`; turn exhaustion occurs only when the next
required provider has no legal turn, and a simultaneous unauthorized replacement remains
`changes-required`. Source changes still route to the relevant `dev-*` owner under
separate authorization. A relay creates a conversation for a provider only when that
provider's first turn has no authorized verified conversation and a new session is
required; later turns reuse that verified conversation, with operation IDs only for
actual attach/submit/capture side effects and original-ID reconciliation after an
interrupted creation.

For design-collaboration sources, keep extraction and specification authority
separate. The browser operator inventories a fixed Axure version's pages, requirements,
interactions, states, and coverage before `product-spec` classifies product facts and
writes an authorized product artifact. The browser operator extracts selected-element Lanhu
measurements and assets before `ui-spec` preserves raw evidence, applies any accepted
spacing normalization, and writes the visual contract. Axure visual styling may also
feed `ui-spec`, but product documents never absorb colors, typography, spacing, or
geometry merely because the prototype displays them.

For a large task, exact per-action authority or one bounded task-level commit plan may
temporarily hand completed semantic slices, targeted fixups, or permitted exceptional
safety checkpoints from the implementation owner to `git-delivery` before final
review. Matching plan events do not require repeated confirmation. This preserves work
but does not transfer implementation ownership or imply review, merge, release, push,
or remote-backup status. Completed branch history is normalized only with separate
rewrite authority; the normalized immutable basis then returns to fixed-basis review
before final integration.

When an explicitly authorized external review needs a GitHub repository URL, branch,
and immutable SHA, `ask-ai` may hand a locally reviewed basis to
`git-delivery` for review publication. This exception is limited to a verified
GitHub-backed non-default, non-protected branch and separately authorized commit and
push actions. Without those conditions, the external-review owner supplies only the
necessary files or review package. Review publication never creates a pull request,
updates `main`, force-pushes, or counts as reviewer approval.

`dev-tests` owns cross-layer acceptance evidence, not another task ledger.
Missing tests route to the implementation owner, runtime mechanics to operations, and
contract ambiguity to Product/UI/API owners. Existing implementation checks stay with
implementation; compose `dev-tests` when a separate layered acceptance result is needed.
Listing the capability does not certify any project or unobserved runtime layer.

This is not mandatory ceremony. A known non-browser TypeScript/JavaScript, Java, or Rust implementation can start directly
with `dev-typescript`, `dev-java`, or `dev-rust`. `change-review` evaluates correctness, security, performance, and
maintainability together on its selected basis. Security risk does not create a new
catalog Skill or mandatory external dependency.

For security-sensitive review, keep three levels distinct:

- ordinary change review stays inside `change-review`;
- `repository-audit` supplies bounded domain evidence only when its language/framework
  semantics are independently necessary;
- a security-only Git-backed review, vulnerability scan, complete security coverage,
  attack-path analysis, or PoC validation uses an available host security provider.

The provider owns scan execution and its native artifacts; do not embed or partially
recreate that workflow inside `change-review`. When a broader review consumes a completed
provider result, `change-review` verifies its basis, maps evidence status, deduplicates
findings, and owns only the broader review's P0-P3 readiness verdict. Provider absence
or an unrun dynamic check is a named proof gap, not permission to claim equivalent
coverage.

For a frontend surface with applicable contracts, `dev-frontend` reads the effective
instructions, product requirements or product Feature Spec, selected-source UI
Feature Spec, project-declared shared design/token/component owners, any existing
repo-map only for navigation, then live source/config before editing. The two Feature Spec types have separate authorities;
when both apply they are both read, while missing optional artifacts remain separate
`Not verified` gaps only when they affect behavior or acceptance. Use resolved
`DESIGN.md` when it is the adopted shared owner; its filename alone does not establish
Google format or an extra approval policy. Require Google format checks only when
that format is explicitly adopted, and `ui-spec-design-completeness/1` plus its trusted
approval binding only when that additional policy or an established consumer requires
it. Preserve those requirements for adopted projects. Actual theme/token sources own
values and references; component source/types own public APIs. A
Component/Layout `repository-audit` frontend profile may trace that contract to adapters,
components/consumers, and runtime evidence. `change-review` keeps the sole
change-basis gateway and adds this check only for visual or UI-contract changes.

For authoritative documentation rebuilds, `product-spec` and `ui-spec` write only
their owned current terminal contracts. `repo-map` may index those authorities but
never authors repository guidance or product/design contracts. Git retains formal history;
verified ignored `.codex/` locations own task reviews, handoffs, captures, comparison
passes, and environment snapshots. `change-review` activates its conditional
Documentation Authority Review to verify index/link/deletion closure, authority
separation, structured-artifact lifecycle, source-owner/runtime-identity separation,
and absence of Skill-development reports from the product repository.

## Deterministic Matcher Boundaries

The routing eval matrix measures the deterministic `search-skills.py` matcher against
authored case phrasing; it does not measure raw real-world input directly. Two known
boundaries keep results honest:

- Symptom-only phrasing (for example an issue title such as "library throws
  RangeError for invalid values") carries no task action or owner vocabulary and may
  return no match. The requesting host or agent is expected to restate the symptom as
  a task before deterministic routing; raw symptom classification is not a matcher
  goal.
- Phrasings that mix weak evidence for two owners (for example "capture performance
  measurements") resolve by their strongest anchor and may land in a weak-score
  partition. Anchored boundary cases pin the discriminator; mixed phrasing is not
  promoted to a case until its intended owner is unambiguous.

Directly negated stack-word occurrences ("non-browser", "without css") are excluded
from affirmative stack hints before owner selection. A separate affirmative occurrence
of the same word remains a hint; focused regressions cover both directions. This
token rule does not claim general natural-language negation understanding.

## Review Checklist

- The description clearly says what the Skill owns and when it triggers; when a real
  nearest neighbor is ambiguous, it also names the shortest negative or rerouting
  condition without copying the full non-trigger list.
- `skills-index.json` reflects the same owner, user intents, capability keywords,
  exclusions, and nearest related owners without replacing portable description-based
  activation.
- The nearest similar request is routed elsewhere in `Do Not Use For` or eval cases.
- OpenAI metadata matches the same owner and action boundary.
- References are loaded selectively and linked directly from `SKILL.md`.
- Read-only, source-write, Git-write, browser, and external-action boundaries remain
  distinct.
- The affected trigger, non-trigger, and edge scenarios still behave as intended.

## Existing-implementation reconstruction

Explicit product/API reverse-documentation uses the evidence profile of product-spec
or api-spec, with separate product.evidence.reconstruct / api.evidence.reconstruct
capabilities and observed-projection outputs. These do not relax the normal accepted
business semantics or Ready gates. repo-map still owns source navigation, domain-modeling
shared meaning, and human-writing source-grounded prose. No new public Skill, workflow
Stage or mandatory project-side structured format is introduced.

An explicit capability-ID critical-stop case for missing evidence also checks that the selected capability declares EVIDENCE_INCOMPLETE with a recovery; a package-level stop label cannot substitute for its failure contract.
