# Existing-check execution

## Contents

- [Execution sequence](#execution-sequence)
- [Reusing a case receipt](prior-test-receipts.md)
- [Cross-target evidence](#cross-target-evidence)
- [Assertion scope](#assertion-scope)

## Execution sequence

Match verification to the stage and change impact. During iteration, run focused checks
and necessary adjacent regressions; a wording edit, isolated logic fix and cross-module
change need different scope. Before final submission/commit, require the complete
applicable project gate on the assembled final basis. Before an authorized merge,
verify the actual integration candidate through its applicable integration gate. Reuse
unchanged evidence only with a basis/impact rationale and when project rules permit;
“complete” neither means every unrelated suite nor waives required blocked gates.
Return these gate results to the Git delivery profile; testing grants no commit or merge authority.

1. Resolve commands from the current repository configuration and instructions. Inspect
   scripts, setup, dependency/runtime versions and likely side effects before execution.
   Establish target revision and artifact destinations. Installation or environment
   changes require their own authority; never silently acquire credentials or expand access.
2. Select the smallest reproducible run that can falsify the acceptance claim, followed
   by affected regression checks. Record oracle, prerequisites, fixtures, seed/time
   controls, real and substituted dependencies, and expected cleanup before running.
   Preserve a versioned pre-run plan/oracle snapshot for acceptance or comparative
   claims; bind its identity to results and record later changes instead of rewriting
   the original expectation. Reuse project evidence storage, not a second ledger.
3. Run only authorized existing checks. Prefer isolated disposable test data/resources;
   an “integration” label does not make a destructive or external effect safe. A browser,
   desktop-client or device step transfers the scenario and oracle to its operations
   owner under the same permission boundary. If that owner/capability is unavailable, block that row.
4. Capture exact command or interaction recipe, working directory, runtime/build and
   dependency versions, start/end times, exit code, relevant assertions and artifact
   locations/digests. Scrub credentials and sensitive records from shareable evidence.
   Verify the observed application/process corresponds to the frozen target.
   Bind the running mode as well as the port: an existing preview/Mock service is not
   ordinary development merely because its app name and URL match. Use the project's
   declared mode-specific oracle/runner option; when they disagree, classify the
   setup mismatch before waiting through the same incompatible cases. Do not restart
   another owner's service or change expected product behavior to manufacture a pass.
5. On failure distinguish assertion/product failure, harness failure and unmet environment
   prerequisite. Preserve the first failure and a minimal reproducible sequence. A failed
   assertion is `failed`; inability to exercise it is `blocked`. Never count missing
   assertions, zero discovered tests or truncated output as passing.
6. Retry only a diagnosed recoverable cause within the original authority and bounded
   resource/time budget. Keep each attempt and intervening change visible. A green retry
   does not erase a flake; unresolved nondeterminism remains an acceptance gap. Route
   source/test/harness fixes to their implementation owner, then rerun on the new basis.
7. Verify cleanup and residual processes/resources for each run. Stop at the declared
   acceptance scope or a named prerequisite/authorization blocker; return incomplete
   dependent claims rather than cycling through alternate denied execution paths.

## Cross-target evidence

For cross-branch/runtime reuse, bind the original test hash, explicit destination
source root, runtime and dependency resolution. Record adapter changes and exclusions
without weakening behavioral assertions. Calling a legacy lifecycle method directly
does not prove the new framework invokes it; require actual lifecycle dispatch for
that claim, and route missing adapters/tests to their implementation owner. Where
available, compare known failing and corrected source under the same oracle. Report
raw runner failures separately from assertion defects and harness failures; retain
excluded/discovered counts so omitted lifecycle cases cannot disappear into a pass.

When tests resolve packages through another checkout/application, temporary links or
ambient modules, record that dependency provenance as part of the run identity. Such
results prove only that environment, not an independent lockfile installation. After
replacing or removing those dependencies, rebind and rerun the affected checks; retain
the original pass without promoting it to the new environment. Missing harness packages
are environment/testability gaps, not product assertion failures. Dependency edits
belong to their implementation owner and require the existing task authority.

For performance comparisons, follow [roles and performance](roles-and-performance.md)
for measurement interpretation and acceptance. Receive raw browser/client observations
from the operations owner; it does not own the cross-layer verdict. Retest protected
recovery and keyboard states affected by the optimization, not just the faster path.

Do not modify tests to match observed behavior when it contradicts accepted requirements.
When no relevant existing test exists, return the missing assertion and owner; a manual
observation may support only what it actually checks, not pretend automated coverage.
Unit, contract, integration, UI and E2E results retain their individual evidence levels.

## Workspace and incident retest

Resolve the authorized fixture/evidence workspace before writing. Do not edit the
target application source or configuration during verification; test/harness source
changes need their implementation owner. This does not prohibit already-authorized
runtime interactions or isolated task-owned test-state writes through supported
interfaces. Preserve the effects, denied-route, uncertain-write readback and cleanup
gates above. A general testing request does not grant production business-data writes
or account-setting changes; establish their specific authority before acting. Never
inject Mock middleware, fake records, demo notifications or test controls into product
code/configuration to obtain a pass.
Where instructions require external test storage, nested docs, ignored folders and
existing source-local test directories do not satisfy that boundary; preserve
existing assets until their migration or removal is separately authorized.

Retest the original failing action against the repaired basis and its real boundary
when incident closure requires it. Record method/path/parameter values and response
without authentication data, correlate them to the page result, and exercise
affected caller modes. A larger Mock suite, historical diff or independent static
review cannot substitute for the unavailable original runtime retest.

If a test stops before its business assertion, record the first failed prerequisite. To test an environment hypothesis, keep code, input and command fixed in two isolated child processes and change one inherited setting. Verify the intended assertion becomes reachable and report the original gate separately. Preserve user-wide configuration and existing access controls.

For repeated cases, reconcile the planned hosts, IDs and round numbers against the individual receipts. Count missing, duplicate and failed rounds explicitly. Report the first failure on its own basis alongside the fixed run. Attribute each claim to the layer actually observed, including app code, external authentication, asset origin, proxy or deployed response.

## Assertion scope

Name the assertions actually executed. Reaching an intercepted request with a syntactic
URL is a smoke result, not method/path/payload/response conformance. Contract assertions
need an independently accepted expected value; copying the implementation into an
expectation cannot prove correctness. A runner intended to signal assertion failure
must return a failing process status when such a check fails.
