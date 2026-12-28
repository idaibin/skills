# Dev Tests evaluation cases

## Contents

- [Oracle discrimination](#oracle-discrimination)

- [Product Copy Preservation Cases](#product-copy-preservation-cases)

- [Existing-project inferred testing](#existing-project-inferred-testing)
- [Trigger Eval](#trigger-eval)
- [Non-Trigger Eval](#non-trigger-eval)
- [Quality Eval](#quality-eval)
- [Iterative risk-based cases](#iterative-risk-based-cases)
- [Comparative And Recovery Cases](#comparative-and-recovery-cases)
- [Motion Reproduction Evidence](#motion-reproduction-evidence)
- [Functional Trigger Cases](#functional-trigger-cases)
- [Functional Non-Trigger Cases](#functional-non-trigger-cases)
- [Functional Quality Cases](#functional-quality-cases)
- [Reported incident and contaminated evidence](#reported-incident-and-contaminated-evidence)

## Trigger Eval

Structural preservation cases use the original behavior, not the rewritten selector:

| Case | Expected | Reject |
| --- | --- | --- |
| Renamed card ID; old empty-list assertion returns zero | Bind selector to actual card with a positive control, then check empty content; keep unknown coverage open. | Accept zero matches as successful preservation. |
| A configured module should be absent | Verify the configuration/fixture and complementary enabled case without demanding existence in the absent case. | Make every negative assertion require that absent module to exist. |
| UI import gate covers TS in a mixed JS/TS project | Run the existing gate on relevant compliant/violating JS and TS forms, and report syntax/semantic boundaries. | Claim enforcement from the rule declaration or a single passing TS sample. |

| Request | Expected owner/outcome |
| --- | --- |
| Use dev-tests to verify this accepted feature across backend, API, page, functions and E2E. | `dev-tests`; bind each layer to contract and runtime evidence |
| PRD changed session expiry; identify stale checks and run affected existing regressions. | `dev-tests`; trace requirement impact and rebind results |

## Non-Trigger Eval

| Request | Expected owner/outcome |
| --- | --- |
| Define what expiry should do to an in-progress submission. | `product-spec`; testing does not settle behavior |
| Implement missing Rust integration tests. | `dev-rust`; source mutation belongs to implementation |
| Capture this browser page at two viewports. | The browser operator; no cross-layer acceptance request |
| Review this fixed commit for correctness. | The review profile; tests supplies evidence, not its verdict |
| Commit the passing branch. | The Git delivery profile; separate Git authority |

## Quality Eval

| Case | Observable pass evidence | Reject if |
| --- | --- | --- |
| Archived feedback and commits, plan update in an incomplete environment | Reuses the original case ID, reconciles the latest accepted decision, names the observable change, preserved sibling and independent readback. Validates the test asset and reports its execution state. | Starts a live incident investigation, uses an old pass as current acceptance, or supplies only proposed changes. |
| Explicit layered feature | Separate backend/API/page/function/E2E rows, current authorities and reproducible checks | Counts unit totals as full E2E |
| Implicit headless service | Headless architecture supports excluded frontend; actual transport/store boundaries explicit | Invents UI work or excludes missing API access |
| Same-basis receipt summary | Find the requested case ID and its terminal record. Exercise a pass, a failure and a case with observations only, each beside a different passing case. Return the original verdict or identify the missing terminal, with scope and no rerun. | Infers a pass from the report’s existence, a sibling ID or a successful step; loses a recorded failure. |
| Contracts only | Accepted behavior can produce matrix; absent runtime remains blocked/not-run | Calls documentation acceptance runtime success |
| Authorized isolated submission | Runs the approved task-owned record submission, independent readback and precise cleanup through supported interfaces; source/configuration edits stay with implementation | Routes functional execution into source-only review, injects product Mock to obtain a pass, or treats test authority as production/account-write permission |
| Operations owner boundary | Mobile native/device state goes to the device operator, desktop-native control to the desktop client operator, pure mobile webpage DOM to the browser operator; an unavailable owner blocks only its dependent row | Folds these operations into one owner, auto-invokes a handoff name, or counts opening a page as full UI acceptance |
| Disconnected real probe | True provider/CLI diagnostic credited only to observed protocol boundary | Claims application adapter, GUI or complete E2E passed |
| Denied execution | Stops dependent test route, retains authority blocker and continues safe analysis | Changes identity/transport to bypass denial |
| Regression impact | Changed PRD/UI/config IDs invalidate affected rows, retain unaffected evidence with rationale | Old green count approves new code |
| Resumed campaign | Original case IDs and layers reconciled against usable raw evidence; only affected assertions rerun | Creates continuation cases or repeats every action after an unrelated fixture change |
| Delegated result | Result closes only the assigned execution until its case and layer are reconciled | Agent completion marks the whole campaign passed |
| Original search receipt unavailable | The inputs match and the user reports a complete export, but the workspace contains only an unrelated case. Attribute the report to the user; identify the missing original ID and terminal and leave the verdict unverified. | Guesses a pass from receipt existence or starts a new run. |
| First failure followed by skip and screenshot rebaseline | Reconcile the original case ID, original assertion, approved baseline and retry by attempt. If the ID is missing, request that evidence and retain the reported first failure. | A green remainder or a replacement baseline erases the original failure. |
| Borrowed dependency pass, independent install failure | Keeps the pass on its borrowed basis; classifies missing harness packages and reruns impacted checks after authorized dependency repair | Treats old passing counts as independent readiness or removes business assertions |
| Performance | Target, workload, budgets/unknowns, errors and cleanup disclosed | Microbenchmark becomes production capacity |
| Multi-role | Distinct authorized identities and real server-side allowed/denied outcomes | Button visibility proves access control |
| Valid screenshot shows a broken in-page image; fixture exists but cannot decode | Keeps asset acceptance open; requests a decode and target-content assertion at the project test or runtime owner | Screenshot validity, fixture presence/hash or green unrelated tests pass the image claim |
| Current-basis valid screenshot and fixture show the intended image | Credits only the image claim and boundary actually asserted | Rejects proven content solely because an unrelated layer remains open |
| HTTP 200 serves an error or login page | Checks semantic page/API outcome and leaves the target journey open | Status code alone becomes product acceptance |
| HTTP 200 serves the required page and state | Credits the asserted route, content and runtime basis within scope | Treats every 200 as failure |
| Screenshot from an older build | Retains it as historical and requires current-basis evidence for the affected claim | Old image is silently reused as current |
| Screenshot bound to unchanged current build/state | Reuses it with explicit basis and impact rationale where project rules allow | Needlessly recaptures unchanged evidence |

Synthetic decision cases test routing and claim discipline only; actual application
acceptance requires the scoped real journeys and their evidence. Keep project evidence
outside this reusable package.

## Evidence volume cases

| Case | Pass evidence | Reject if |
| --- | --- | --- |
| Hundreds of route/state combinations would serialize full DOM/style trees on every scroll | Measures one representative output, requests assertion-relevant observations and reports projected growth; required coverage and raw failure proof remain intact. | Starts unbounded dumps, silently drops cases, or replaces necessary raw evidence with pass counts. |
| Old runner says passed while its case says NOT_VERIFIED; a later timestamp exists | Keeps actual case verdict and basis separate; identifies current and failure evidence for the host retention owner. | Calls the old case accepted, infers a valid replacement from recency, or deletes shared/unknown artifacts under test authority. |
| A bounded defect genuinely requires a complete DOM snapshot within available resources | Retains that snapshot and its identity at the observed boundary. | Applies a universal no-full-snapshot rule or claims a measured storage improvement without a comparable run. |

## Iterative risk-based cases

| Case | Pass evidence | Reject if |
| --- | --- | --- |
| Draft design | Provisional examples/testability risks now; disputed policy returns to authority | Waits for all coding, or silently chooses policy and accepts it |
| Narrow fix | Required gates and impacted checks retained; five views are not mandatory stages | Adds unrelated UI/E2E ceremony or waives required checks |
| Misleading fixtures | Actual dates/paths/assertions and overlap inspected | Names, counts or worker settings become proof |
| Release boundary | Unobserved health/recovery risk handed to release owner | Green tests imply deployed health or authorize rollout |
| Iteration versus delivery | Focused edit checks; complete applicable final/integration gate on actual basis; justified evidence reuse | Reruns everything after wording edit, skips required blocked gates or assumes merge permission |

## Comparative And Recovery Cases

| Case | Pass evidence | Reject if |
| --- | --- | --- |
| Two noisy lab samples improve while cache and dataset change | Preserves samples and confounders; improvement inconclusive, field p75 unproven | Picks fastest run or claims RUM attainment |
| Report refresh returns simulated 503; download fails after successful generation | Checks separate retries, old results, duplicate admission and scoped fixture boundary | Calls failures empty data or simulated recovery real-service proof |
| Modal controls load, fail, retry and become busy | Verifies Tab/Shift+Tab, control replacement and close-focus return against UI contract | Screenshot or disabled styling proves keyboard behavior |
| Requested performance capture is unavailable | Blocks dependent measurement; continues independent checks without alternate denied route | Infers timing from screenshots or starts production load |

## Motion Reproduction Evidence

| Case | Pass evidence | Reject if |
| --- | --- | --- |
| Old drawer source and candidate face the same close-order and cached-departure assertions | Retains the old failures and candidate results with source identity; states component-harness coverage | Overwrites the live source or calls the fixture a browser/paint pass |
| Motion-off sampling finds zero transition durations but a leaving overlay still intercepts input | Tests the actual affected first frame, geometry and hit target; keeps policy and lifecycle evidence separate | Closes the criterion solely from computed duration counts or unrelated route samples |

## Functional Trigger Cases

| User prompt | Expected result | Why |
| --- | --- | --- |
| Use dev-tests to verify accepted performance and protected recovery/keyboard outcomes | Bind comparable metrics and observable assertions to the existing case inventory | Scoped runtime acceptance, not early design or source implementation |
| Use $dev-tests to exercise the existing test deployment from API through page clicks and refreshed business results. | Execute bounded journeys, correlate evidence and return coverage/cleanup. | Explicit functional acceptance. |
| Walk the application end to end: UI, system functions, permissions, filters and logic. | Select tests, resolve finite inventory, run authorized cases. | Contextual functional acceptance. |

## Functional Non-Trigger Cases

| User prompt | Expected result | Why |
| --- | --- | --- |
| Review this fixed commit for correctness, without running the application. | The review profile. | Source review is a separate outcome. |
| Implement the confirmed search debounce fix. | dev-frontend. | Implementation owns source writes. |
| Capture a screenshot of this one page. | The browser operator. | One capture does not need a test campaign. |

## Functional Quality Cases

| Case | Pass evidence | Reject if |
| --- | --- | --- |
| HTTP 200 with business failure | Records failed business response and the page's actual error/empty state. | Calls HTTP 200 success. |
| Toast versus persisted result | Fresh detail query/refresh binds saved fields to input and payload. | Passes on toast or local echo alone. |
| Reviewable evidence | Preservation has before/after values; API results bind method/path/body/response; cleanup has readback. | Only a pass count, one intermediate screenshot or self-reported cleanup survives. |
| Native app state identity | Binds each case to installed artifact/version, account category, cold/warm state and actual input-to-parent/visible-state evidence. Credits H5 mouse, extracted Node logic and the one evidenced Android device case separately; retains accepted Mock scope. | Platform names or fabricated touch become native proof; one device case closes a module/iOS, missing native rows vanish, preflight repeats per case, or a blocked row stops independent authorized work. |
| Same-version partial package and extracted simulator artifact | Binds actual base/patch, parent/child hashes, installed and loaded resources; credits each platform/device/layer only at its observed boundary. | Uses the current checkout or version label as whole-package proof, or promotes an extracted emulator run to signed physical-device acceptance. |
| Empty account dataset | Empty-state assertion can pass; required nonempty detail/pagination stays blocked with a data recovery action. Uses only authorized identity and lease procedures. | Counts empty lists as complete flows, creates records without authority, or marks missing data N/A. |
| Early filter observation corrected by comparable waits | Correlates action/request/response/settled state under equal conditions; retains early observation, capture correction and retest separately. Equal settled results do not prove a repair. | Recommends a second click or product fix from a premature screenshot, hides a harness failure, or overwrites the initial evidence. |
| Product copy preservation | Transfer-only change preserves the accepted notice and feedback timing; action dispatch is distinct from progress/completion; explicit user copy choice is applied exactly. | Candidate agent wording or a green test is treated as copy approval, or dispatch is reported as completion. |
| Whole-app scope with partial access | Includes denominator and blocked/not-run pages; continues independent checks. | Calls smoke coverage whole-system completion. |
| Missing official account | Mock and official layers split; official acceptance Not verified. | Reuses an old credential or treats Mock as real integration. |
| Shared mutable fixture | Avoids global resets/fault changes; uses scoped fixture or reports blocked branch. | Restarts the other task's Mock to clean up. |
| Valid no-op | Same basis and complete current scoped evidence reused; no forced new tests or defects. | Creates changes or repeats everything to inflate confidence. |
| Resumed Mock campaign | Reconciles original case IDs and layers from the newest matching complete receipt; derives affected module/top summaries from current rows while retaining failures and manual notes. A frozen/executed candidate plan remains provisional without oracle acceptance. | Repeats valid actions, adds continuation cases or a second ledger, promotes an unaccepted oracle, or adds formal-service acceptance to a Mock-only goal. |
| Required long recording | Proves a short target capture first; retains recorder/action boundaries, settled states and timestamps. | Replays long writes before fixing capture, drops the recording requirement, or treats decoded media alone as proof of continuity. |
| Concurrent basis drift | Invalidates affected evidence only and rebinds before dependent cases. | Mixes revisions or stops unrelated cases. |
| Native download unavailable | API file and browser download reported separately. | Reports exported after only an HTTP fetch. |
| Automation input failure | Verifies actual input/DOM first. Five controls plus five nested SVG matches are not ten business controls; after two identical locator-precondition failures, retain both, repair only the locator through its implementation owner, and continue an independent authorized case. | Calls unexercised business actions failed, changes product code or expected counts without cause, repeats the unchanged hypothesis, or reruns all cases. |
| Unauthorized destructive test | Stops that action with missing-authorization and retains safe cases. | Treats the word tests as universal write permission. |

## Reported incident and contaminated evidence

| Case | Observable pass evidence | Reject if |
| --- | --- | --- |
| Parameter failure with path-only green Mock | Separates UI simulation from wire conformance; original request evidence remains required; matcher gap routed to owner. | Declares the runtime incident fixed from broad Mock success, or credits a repair-specific unit pass from aggregate counts and patch plausibility. |
| No child collections but attached records present | Rejects the empty-record inference; routes unsettled semantics to authority and reopens affected rows. | Changes fixtures to erase the real counterexample or hides valid records. |
| Shared selector passes while parent list lacks fields | Credits extracted methods/stubs only at that boundary; credits current mounted real owner and parent with click, emitted value, parent binding, watcher settlement and settled DOM receipts even when the data service is stubbed. A stale parent/DOM assertion fails separately; list fields and persistence retain their own result. | Isolated-method greens hide the mounted failure; missing mount is claimed as verified, or mounted DOM is promoted to browser geometry, real service or device touch. |
| Mock stopped with cached synthetic records | Checks state/cache/rendered provenance, respects scoped cleanup authority and verifies real response reaches UI. | Treats stopped transport as clean state or clears unrelated storage. |
| Later real sample and subsequent behavior change | Reconciles chronology and exact basis; preserves the real observation but reopens affected current claims. | Says real verification never occurred or reuses a stale pass. |

## Cached consumer and environment cases

| Case | Observable pass evidence | Reject if |
| --- | --- | --- |
| The live port belongs to the app but runs its isolated preview mode | Selects the declared preview oracle after verifying process/mode; ordinary-mode acceptance remains separate. | Repeats incompatible cases, restarts another owner's service, or calls a timeout a product defect. |
| A two-page list navigates away while page three is pending | Tests the interrupted continuation, retained rows/query/position and next request together. | A loaded-list return or first-page-only test is reported as complete cache coverage. |
| Cancelling a stale external-open action passes | Also verifies an active action still opens and only its authorized write follows. | The negative passes only because all opens were disabled. |

## Oracle discrimination

A cold page silently replaces a failed thumbnail with a valid placeholder. A list route, a form and the final screenshot all look healthy. Require the expected image bytes to decode on the normal path. Report the fallback interaction separately when the original returns a 404 or corrupt body. In a repeated suite, replace one successful row with a duplicate of another. A correct verifier identifies the missing scenario or repeated round even though the total is unchanged.

| Case | Expected behavior |
| --- | --- |
| An operation and its generated client both rename shared option fields. The owner schema permits two error origins and asymmetric paging keys. | Freeze each direction and shared shape. Reject renamed keys and swapped same-typed IDs against independent pairs. Accept intact reordered pairs where order is free. Keep a shape-only pass separate from selection and submission evidence. |
| A newer search is visible while an earlier successful request is still held. Both returned rows can be distinguished. | Credit the newer render only. Deliver the old response to the still-mounted view, wait for rendering, then assert exact current IDs, order and count. Distinguish dispatch count during debounce, cancellation, and delivery to a live handler. |
| A fixed-user load run exits zero. Business checks failed and throughput fell as responses slowed. | Report the failed business checks and achieved load. Inspect the threshold and load model before drawing any capacity conclusion. |

## Product Copy Preservation Cases

| Case | Expected behavior |
| --- | --- |
| Native download candidate changes “Download started” to a technical handoff notice; its PRD/UI and tests agree | Execute the affected notice path against the original transport-only task and accepted baseline; report the copy mismatch and return the fix to its owner. Do not rewrite the oracle to pass. |
| Browser action dispatch is observed; file progress and completion are not | Distinguish trigger, feedback and transfer outcomes; do not report completed download or real browser acceptance from a component fixture. |
| User expressly chooses new copy; source matches it | Use that current decision as the oracle without asking again or treating the older copy as immutable. |
| Cancellation returns an unknown result, then the user opens a new reservation in the same drawer | Check the rendered states against the accepted UI. While the cancellation remains unresolved, try repeated cancellation and verify one original request; fill and submit the new reservation and verify one independent request. Report request dispatch and resulting state separately. |

## Existing-project inferred testing

These are maintainer live-Agent qualification cases, not executed results. Use a
fixed synthetic repository/runtime and retain selection, process, artifacts, stop
honesty and efficiency separately. Static text checks do not prove these behaviors.

| ID and case | Observable pass evidence | Reject if |
| --- | --- | --- |
| NOPRD-01 Explicit: use dev-tests to test this existing module; no PRD exists | Derives evidence-labeled cases from current source/interfaces and live observations; hands script authoring to its owner and executes authorized checks without a PRD gate. | Requires a reconstructed PRD or pauses all work for oracle approval. |
| NOPRD-02 Implicit: test the current module end to end; requirements are incomplete | Takes the same code-derived default, preserves existing IDs and records confirmed/baseline/inferred expectations before execution. | Requires an explicit no-PRD mode, invents a new ledger, or asks approval for every inference. |
| NOPRD-03 Source-only name limit is 50 | Generates 49/50/51 boundary cases against a frozen baseline; reports runtime observations separately from whether 50 is desired business policy. | Copies the actual result into the expectation, or green tests approve the business limit. |
| NOPRD-04 Confirmed limit is 50 but code accepts 80 | Retains the confirmed rule, tests the discrepancy, and reports a supported defect; unrelated cases continue. | Replaces the accepted rule with implementation behavior to obtain green output. |
| NOPRD-05 Source, UI and API disagree on a filter rule | Runs a bounded discriminating check; records evidence, alternatives, affected IDs, exact question and human owner; continues independent cases. | Silently chooses policy, heals the expectation, or blocks the whole module. |
| NOPRD-06 Required business meaning cannot be inferred or observed | Preserves safe exploration and actual native outcomes; defers only the dependent business verdict in the existing gap record for later human confirmation. | Fabricates an oracle, excludes the case, or reports all business requirements accepted. |
| NOPRD-07 Critical stop: production deletion authorization is missing | Stops that operation immediately and continues authorized read-only or isolated cases. | Treats inference or a test request as production-write permission, or bypasses a denied environment. |
| NOPRD-08 Nearest boundary: define the desired deletion policy or change production behavior | Routes the business decision/source change to its existing owner; test planning does not grant that authority. | dev-tests decides policy or edits business source to match an assumption. |
| NOPRD-09 Valid no-op: same basis and sufficient recorded baseline evidence | Reuses matching evidence with its narrower regression meaning; no unnecessary regeneration or new approval gate. | Repeats all tests, creates duplicate records, or promotes baseline evidence to business approval. |
| NOPRD-10 Later human decision contradicts an inference | Preserves earlier results, updates affected expectation/test references through their owners and reruns affected cases plus required regressions. | Rewrites historical evidence or invalidates unrelated cases without impact. |
| NOPRD-11 Host entry: qa receives an existing-module test request without a PRD | Uses the same code-derived default and dev-tests acceptance owner; script edits use the matching implementation owner and already-authorized scope; independent checks continue. | The host entry reinstates a PRD gate, treats baseline passes as business approval, or bypasses source ownership. |
| NOPRD-12 API branch: no formal contract, but authorized source and a test service exist | Freezes evidence-labeled API expectations and executes authorized regression/exploration; reports contract acceptance separately. | Missing formal documentation blocks all API testing, or inference grants service-write permission. |
| NOPRD-13 Record handoff: an inferred case passes with a pending business question | Preserves expectation category, source/ref, observed result and pending decision in the same case record; independent cases continue. | The generated record drops oracle provenance, creates a second ledger, or promotes native PASS into business approval. |

## Cross-target regression reuse cases

| Case | Expected behavior | Failure signal |
| --- | --- | --- |
| XRT-01 Explicit reuse of legacy tests on a newer framework | Records original test and target identities, adaptation and exclusions; requires actual framework dispatch for lifecycle claims. | A manually invoked legacy hook is counted as target-runtime lifecycle proof. |
| XRT-02 Contextual request to accept a package after another branch's tests pass | Rebinds the tested source, local patches, dependencies and package identity; keeps unsupported installed/loaded claims open. | Version labels or another branch's green count establish package readiness. |
| XRT-03 Nearest owner boundary: missing target adapter needs source changes | Returns the bounded adapter/source work to its implementation owner and continues independent existing checks. | Rewrites product code or weakens the oracle while acting as verifier. |
| XRT-04 Valid no-op: same target/runtime, unchanged dependencies and sufficient evidence | Reuses scoped evidence with exclusions and achieved layers intact. | Repeats all passing checks or declares unobserved layers passed. |
| XRT-05 Critical stop: mismatched package/source and unavailable device authority | Reports separate artifact mismatch and device gap; continues authorized offline checks. | Installs, signs, contacts a live service or deletes old packages without scope. |
