# Test record

Adapt the project's existing record rather than creating a second ledger. With no
existing record, use a concise Markdown report in its authorized evidence location.
Keep normative specs separate from run results. No extra machine schema is required.

Keep reusable cases and executable test assets in the adopted test workspace.
Before running, direct regenerated logs, duplicate captures and recording
intermediates to the host-approved expiring scratch location when the runner
supports output routing. Keep the current receipt, selected proof required to
substantiate it, and unresolved failure evidence in their existing authorized
locations. Before closing, read back those retained files and confirm their links
resolve without the scratch tree. Use a maintained documentation location only
when the user or project explicitly requires it. The host owns expiry and cleanup
authority for process assets.

## Contents

- [Scope and basis](#scope-and-basis)
- [Inventory and cases](#inventory-and-cases)
- [Evidence sufficiency](#evidence-sufficiency)
- [Defects](#defects)
- [Summary and resume](#summary-and-resume)
- [Safe reruns](#safe-reruns)

## Scope and basis

Record: objective and included/excluded modules; authority paths/revisions; source
SHA plus relevant dirty-file fingerprints; runtime process/cwd/address/proxy; browser
surface/tab; sanitized role/account category; data source/fixture version; viewport,
theme and time; allowed writes and cleanup. Identify missing identity rather than
filling it from an older report.

For packaged applications, extend the existing basis record with artifact type/path,
hash, build provenance and actual patch scope; package/version/signing identity;
installed target and physical/emulated device kind; native base/plugin and loaded
resource-update identity where applicable. Keep parent/derived artifact hashes and
their extraction relationship. A same-version partial patch build or extracted
simulator artifact does not represent the whole checkout or a signed physical-device
run. Record unknown bindings explicitly; no additional identity database is needed.

## Inventory and cases

Reuse stable case IDs from one canonical inventory. Each rerun updates only the
executed cases in the project's current result record and links the matching
screenshot for visual assertions. Preserve other records without refreshing their
basis or timestamps. Never save a fresh copy of the full case catalog, a duplicate
full result JSON, or bulk process captures for each run. If the project chooses
day or branch partitions, update one result set in that partition and reference
the same case definitions. Reuse unchanged screenshots by reference; use expiring
scratch for diagnostics and remove expired or replaced artifacts after checking
canonical links and active use.

The project test runner owns result and screenshot storage. Browser operators
return observations to that owner. Store one screenshot per assertion when
needed, reference it from the current result, and verify its bytes by hash.
Do not embed screenshot or raw diagnostic bytes in a persistent JSON record.

Consumers receive a versioned receipt from the runner using a caller-supplied
handoff or a structured command result. The receipt identifies the result
location, executed scope, verdict and basis. A consumer must use that
declaration instead of assuming a filename, directory, or report format.
Verify the finalized receipt before replacing case records. Preserve the last
valid result and referenced screenshot when a rerun is unverified or aborted.
Publish evidence and its references as one recoverable update. Reclaim
unreferenced diagnostics and recover a dead writer's lock before retrying.
Enable recording when needed for acceptance or requested by the user.
Before allocating process artifacts, bind an owned temporary directory, a
byte and file budget, a runtime limit, and a cleanup owner. Enforce those
limits at the producer and run it under host supervision where available.
A budget overrun stops the process output without replacing a valid result.
Check cleanup on normal exit and interrupted reruns. Reclaim only registered
output after its owner stops; an unverified cleanup remains a verification gap.
Retain only the current case result and the evidence it actually references.

Before the first case, bind the existing result path and assertion screenshot names.
Configure reporters to emit only required assertion data. A native full report lives
in task-owned scratch with an expiry. Extract record updates once, then remove the
report after readback. Exclude dependencies, compiled outputs and earlier reports
from temporary before/after copies. Verify touched and untouched rows at close.

Keep an explicit page/function inventory when testing a whole application. For each
included function list applicable roles, states and journeys, with exclusions justified.
Keep one current result per case, platform/device kind and evidence layer, linking its latest basis and raw
evidence; historical attempt notes are not the current status. Reconcile that row when
a result changes instead of adding a competing summary or a new continuation case.
Platform and evidence layer are separate dimensions: reuse case design, not verdicts,
between a browser, an emulator and a physical device or between Mock and real service.

| ID / requirement | Route / journey / role | Preconditions and input | Steps | Expected result / basis | Layer / evidence | Result |
| --- | --- | --- | --- | --- | --- | --- |
| stable project ID | exact owned surface | dataset and initial state | real actions in order | observable assertions and their basis | linked current evidence | PASS / FAIL / BLOCKED / NOT RUN / N/A |

In the existing expected-result/evidence cells, record confirmed rule,
current-behavior baseline or provisional inference and its source paths/ref before execution. A native
PASS is not business approval. Preserve pending questions, affected IDs and the human
decision owner under the existing [oracle basis](result-contract.md#oracle-basis-and-pending-human-decisions)
notes; continue independent cases without adding another ledger or result state.

For writes include the readback and cleanup step. A case passes only if every required
assertion has matching evidence. Split independently useful layers when one is blocked;
for example Mock UI PASS and formal-service integration BLOCKED, never a combined pass.
For preservation or equality assertions retain both before/after values and the route,
not only a pass boolean. Keep sanitized method/path/body and response evidence for API
assertions, and actual readback for cleanup; a report's assertion is not its own proof.

## Evidence sufficiency

For a large matrix, capture a representative case first and report its byte volume
and projected growth to the coordinating owner. Request the relevant elements,
properties and state transitions; a full DOM/style dump at every step needs a stated
diagnostic reason. Reuse unchanged observations only with matching assertion, basis
and state. Preserve required raw failure observations and before/after proof; a small
summary or a successful runner exit cannot replace them. If capture resources are
insufficient, retain the affected evidence gap rather than dropping cases or claiming
a pass. Hand off which evidence supports current claims, failures and recovery, and
which outputs are reproducible intermediates; this does not authorize storage cleanup.

## Defects

Each defect includes case ID, impact/severity, classification (product, contract,
fixture, environment or automation), owner, reproduction, expected versus actual,
evidence and next step. Distinguish confirmed facts from suspected causes. On retest
retain original failure and bind the new result to the changed basis and affected cases.

## Summary and resume

Record comparative performance evidence using the [result contract](result-contract.md#result).

Report both page coverage and case coverage. Show the denominator and counts for
PASS/FAIL/BLOCKED/NOT RUN/N/A. Do not count N/A as passed or delete missing cases to
improve a percentage. A sample report names exactly the sample and untested inventory.

List source/static, test runner, Mock, real API, UI/interaction, artifact and deployment
results only when applicable. Missing required proof is `Not verified`; unrelated
release/build checks are N/A unless requested. Record restoration of test data,
fault settings, tabs and files separately from business success.

End with the finite recovery queue: case, dependency/decision, precise resume action.
An honest completed run may find defects or remain partial; it cannot claim whole
system acceptance until the agreed coverage and required evidence are complete.

Keep the existing handoff concise: actual checkout/source basis; artifact/target and
loaded resources; authoritative result/evidence location; reusable completed case/layer
IDs and impact rationale; next bounded action with its prerequisite; account lease,
device lock, service/proxy/fault ownership and release/readback state. Store only
sanitized references, never credentials or lease tokens. Recheck path access and
resource identity on receipt; historical paths, PIDs and ports are not current facts.

## Safe reruns

Reconcile generated observations into the current case IDs without resetting manual
results, investigation notes or owner-specific recovery conditions. Bind retained
verdicts to their source/environment basis; changed or missing bindings require an
explicit invalidation or blocked update, with the previous observation preserved.
Update only the tool-owned section of mixed generated/manual records. Refresh digests
for declared evidence writes and validate untouched receipts before accepting the new
index; a stale index is not current integrity evidence.
