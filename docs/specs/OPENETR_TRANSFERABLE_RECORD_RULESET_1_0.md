# OpenETR Transferable Record Ruleset 1.0

**Status:** Draft for review, 16 December 2026

**Ruleset identifier:** `openetr:transferable-record:1.0`

**Depends on:** [Core Record Ruleset 1.0](./OPENETR_CORE_RECORD_RULESET_1_0.md) (`openetr:core-record:1.0`)

A seller and a buyer can each present the same genuine bill of lading.
Which party can exercise control now? A verifier follows the signed actions
of authorized parties from the operative issuance, applies the governing
rulebook and explains the result. The difficult case is a second buyer
holding an equally convincing but incompatible history.

**For each operative record, at most one controller may exercise control at
a time.** A verifier that cannot establish exclusivity must say so. An
uncertain finding does not itself divest anyone of control.

## 1. Purpose and scope

This draft defines how to determine control, transfer it by initiation and
acceptance, and end it by termination. It specifies both a verifier and the
assurances required of a system that acts on its findings. Sections 1 to 13
are normative. SHALL indicates a requirement, SHOULD a recommendation and
MAY an option. The annexes are informative.

A domain profile supplies the rules for a particular instrument and operating
environment. Ownership, title, financing, pledges, encumbrances, discharge,
split interests, replacement and changes of medium are outside this version.
An application SHALL NOT infer that a finding of control gives permission
to ignore those matters.

## 2. Relationship to Core 1.0

Evaluate Core independently for each candidate Anchor Event. Preserve
`anchor_state`, `publisher_position`, notices, warnings and unknown evidence.
A Publisher Notice does not transfer, terminate or reverse control. A profile
MAY require a separate hold on exercise in response to a notice. The publisher
remains the publisher after a transfer.

This ruleset narrows the [Nostr wire format](./OPENETR_NOSTR_WIRE_FORMAT_SPEC.md)
for control decisions. It introduces no event kind. A valid wire event can
remain visible without qualifying for a transition. Implementations SHALL
keep evidence, derived state and the relying party's decision separate.

## 3. Terms and evaluation context

- **Operative record:** the issuance selected under the rulebook for a particular obligation, identified by the artifact digest and Anchor Event ID.
- **Evidence Graph:** the candidate signed events and their relationships, including competing claims. Preserve supporting authority and assurance evidence with the graph.
- **Control Graph:** the projection of that evidence onto effective control transitions. Each resolved history has one path from its operative anchor to its effective head.
- **Head:** the anchor initially, then the last effective acceptance or termination. An offer does not advance the head.
- **Controller:** the party entitled under the rulebook to exercise control. Several keys can represent one party. A key alone does not identify the legal person.
- **Rulebook:** this ruleset plus an identified domain profile and applicable governance rules. Legislation, regulations and agreements can underpin the rules. The protocol does not decide which law applies.

For each evaluation, the verifier SHALL record the scope of the obligation,
candidate issuances, evidence snapshot, evaluation cutoff, ruleset and profile
versions, and the basis for recognizing the governing rules. The profile
SHALL specify how to verify issuance, party identity, mandates, intent,
effective order, finality, evidence coverage, freshness and conflict resolution.
Preserve the versions applicable to historical actions and any authorized
migration between versions. A claimant cannot select a new rulebook merely
by attaching it to a transfer.

## 4. Evidence requirements

For the Nostr binding, verify event IDs, signatures and required Core or
wire-format fields. Require exactly one `o` and `action`, one immediate
`e` predecessor on each transition and one `p` on initiation. Reject ambiguous
control fields for transition purposes. The `o` value throughout is the same
SHA-256 digest of the exact artifact bytes. Verify that digest against the
artifact before reporting exclusive control.

| Kind and action | Required relationship | Authorized signer |
| --- | --- | --- |
| 1415 `issue` | Core anchor selected under section 5 | Recognized issuer or its delegate |
| 1416 `initiate` | `e` = active head ID, `p` = designated recipient key | Current controller or its delegate |
| 1416 `accept` | `e` = exact initiation ID | Key named in that initiation's `p`, authorized for the recipient |
| 1416 `terminate` | `e` = active head ID | Current controller or its delegate authorized to terminate |

An acceptance referencing only the head is insufficient even if the broader
wire format permits it. An optional acceptance `p` cannot override the offer.
Follow exact event references back to the selected issuance. A shared digest
alone cannot join histories. Deduplicate by event ID. Retain reasons for
excluding invalid, cyclic, unrelated or unauthorized claims. Treat a missing
material predecessor or unknown mandate as a gap, not proof of invalidity.

## 5. Establishing control

**TR-01. Operative issuance.** Verify the issuer's authority and the
rulebook's evidence selecting one operative issuance for the obligation.
Check for duplicate issuance even under different digests. Identical bytes
do not prove identical obligations. Neither the first nor latest anchor
wins by default.

**TR-02. Initial controller.** The profile SHALL identify the initial
controller from the authorized issuance. It MAY name the issuer by rule
or require authenticated allocation evidence binding the anchor ID to
another party. A bare anchor supplies no default mandate. Without an
unambiguous allocation the verifier SHALL withhold an exclusive finding.

## 6. Authorized keys and representation

**TR-03. Authority.** For each action verify the link from the signing key
to the represented party, the permitted action and record, and the mandate
in force at the relevant time. Verify required endorsements, approvals
and evidence of intention. Record their references. Recheck applicable
authority conditions at effectiveness and before allowing exercise.

Key rotation, recovery and delegation SHALL preserve the same controller
unless a transfer takes effect. A former key cannot regain authority by
replaying an old message. A later revocation alone does not invalidate a
past authorized action. Apply the profile's compromise and effective-time
rules. Uncertain material authority requires an indeterminate finding.

## 7. Initiation and acceptance

**TR-04. Initiate.** Only the current controller may offer a transfer from
the active head to a specified other party. Record each eligible offer as
pending. The offer alone does not divest the controller. The profile SHALL
state any restrictions on exercise while pending. Offers remain open until
the head changes unless the profile defines verifiable expiry conditions.

**TR-05. Accept.** Require explicit, linked acceptance by the designated
recipient. Verify the recipient's authority and the offer's continuing
eligibility. Silence, delivery of the file or receipt by a relay is insufficient.
An accepted offer awaiting proof of effectiveness remains pending.

**TR-06. Bind the transition.** Evaluate the offer and acceptance together
against the same still-active head. The profile SHALL specify the exact
condition making the transition effective, including any required confirmation.
The acceptance event ID becomes the new head only once that condition holds.
Preserve the confirmation separately. Count repeat deliveries only once.

## 8. Exclusivity and divestment

**TR-07. Divestment.** At the same effective point, the transferor loses
control and the transferee acquires it. Close all outstanding offers from
the consumed head. A subsequent signature from the former controller cannot
exercise the former mandate, even if the signature verifies.

**TR-08. Single successor.** Participating systems SHALL ensure at most one
effective successor per head, including a competing termination. Before
honouring a transfer, surrender or other irreversible exercise, check that
the head is still current and bind the action to it so a concurrent change
cannot authorize incompatible outcomes. A cached finding is insufficient.
The guarantee SHALL survive retries, outages, recovery and key replacement.

## 9. Evidence sufficiency and witnessing

**TR-09. Coverage and freshness.** The profile SHALL define the evidence
sources, coverage boundary, acceptable age, ordering guarantees, trust
assumptions and failure behaviour for each decision. Require verifiable
evidence of the current head and exclusion of incompatible effective actions
under those assumptions. A partial query, an empty relay response or the
absence of a visible rival is insufficient on its own.

A profile using [witness records](./OPENETR_WITNESS_RECORD_SPEC.md) SHALL
specify recognized witnesses, required receipts and treatment of unavailable
or inconsistent witnesses. An observation can support a time claim. It does
not by itself show that no other action took effect. Neither self-declared
`created_at` nor retrieval order establishes priority.

## 10. Competing transfers and missing evidence

**TR-12. Withhold uncertain conclusions.** Evaluate all branches before
advancing a head. Apply the following procedure independently of input order.

1. Resolve issuance and controller. Group candidate transitions by predecessor, joining each acceptance to its offer. Check all siblings, including terminations.
2. Exclude demonstrably ineligible actions with reasons. Retain pending offers. Two offers alone do not establish competing completed transfers.
3. If incompatible, otherwise qualifying claims remain unresolved, report `contested`. Require recognized resolution evidence identifying the disputed head, affected claims and disposition before proceeding. If two final confirmations contradict one another, report the assurance failure and suspend exercise.
4. If a material gap prevents a decision, report `indeterminate`. For a known unresolved conflict with missing evidence report `contested` and list the gaps. Never choose a winner by event ID or timestamp alone.
5. Advance through each uniquely established successor and repeat. At a sufficiently evidenced active head report `exclusive`. At a proven terminal head report `extinguished`. Re-evaluate affected history when new evidence arrives and preserve earlier findings.

A late claim against a consumed head is ineffective where recognized
finality evidence excludes it. Evidence undermining that finality requires
review under steps 3 and 4. A verifier SHALL NOT silently undo a completed
delivery or treat the last undisputed controller as currently authorized.

## 11. Surrender and termination

**TR-10. Terminal state.** Surrender is a domain procedure. Where surrender
ends control, require the linked `terminate` event and any profile-required
evidence of receipt or discharge of the obligation. Until effective, apply
the same safeguards as for a pending transfer. Once effective, set the
termination as head, clear pending offers and report no controller. Reject
further transitions from that history. A request to surrender alone proves
neither delivery nor performance. Coordinate fulfilment separately to prevent
duplicate release.

## 12. Verifier output

**TR-11. Reproducibility.** Return or reference the evaluation inputs in
section 3, Core result, ordered effective path, authority and resolution
evidence, pending offers, conflicts, exclusions, gaps, warnings and any
separate restrictions on exercise. Retain enough information for authorized
independent review, subject to applicable confidentiality requirements.
A current finding SHALL identify its cutoff. Historical replay SHALL NOT
serve as fresh authorization.

Illustrative logical output, using abbreviated identifiers, not a wire event:

```yaml
ruleset: openetr:transferable-record:1.0
profile: example-bill-of-lading:1.0
obligation: shipment-27
artifact_digest: sha256-example
anchor_id: A
as_of: "2026-12-16T15:00:00Z"
evidence_snapshot: bundle-27
core_result_ref: core-27
control_status: exclusive
current_controller: buyer
effective_head: C
effective_path: [A, B, C]
authority_refs: [issuer-mandate, seller-mandate, buyer-mandate]
assurance_refs: [issuance-27, confirmation-C, current-head-27]
pending_offers: []
conflicts: []
exclusions: []
gaps: []
warnings: []
exercise_holds: []
```

Only `exclusive` returns a non-null `current_controller`. For `contested`
and `indeterminate`, return a null effective head and label any known prefix
as historical. For `extinguished`, return the termination ID. No outcome
alone authorizes release of goods.

## 13. Conformance and test scenarios

A **verifier** SHALL implement the evaluation and reporting requirements
and reproduce equivalent findings for the same evidence, cutoff and rules
regardless of event delivery order. An **operating method** SHALL also
demonstrate the issuance, prevention, recovery and exercise safeguards
across all participating systems. Publish the claimed scope, profile,
assumptions, dependencies, test evidence and limitations. Verifier
conformance alone cannot establish operational exclusivity or legal compliance.

Use an authorized anchor A allocating control to Seller, offer B from Seller
to Buyer referencing A, acceptance C referencing B, and termination D by
Buyer referencing C. Assume sufficient evidence unless varied below.

| Test input | Required result |
| --- | --- |
| A only, then A + B | Seller exclusive in both. B pending in the second. |
| C, A, B, C with effective confirmation | Buyer exclusive, head C, one transfer. |
| C points to A or is signed by a different key | Exclude the acceptance. Seller retains control, B pending. |
| C references missing B and may affect control | Indeterminate. Retrieve B before relying. |
| Seller signs again against A after proven divestment | Buyer remains controller. Preserve the ineffective claim. |
| Two otherwise qualifying accepted branches from A without resolution | Contested. Neither buyer may rely on the result. |
| Recognized resolution selects C and excludes the rival | Buyer exclusive after fresh verification. Retain the rival and resolution. |
| One application lacks current coverage evidence | Indeterminate there even if only one branch is visible. |
| Two competing issuances for one obligation without resolution | Contested. Do not merge by digest. |
| Unauthorized offer or acceptance from another anchor | Exclude it. No change to the established path. |
| Publisher withdraws support after C | Update Core position. Buyer remains controller, subject to any separate hold. |
| Effective D followed by replay of C or a fresh offer | Extinguished. No new transfer or repeat release. |

For operating-method tests, race two accepted transfers and then a transfer
against termination through separate applications. Partition the applications,
restore from backup, rotate a key and retry both requests. At most one
incompatible action may ever succeed, including during the outage. A later
audit finding two successes fails the test even if the systems later agree.

## Annex A. Canada's Bill C-39 (informative)

This mapping uses the [House third-reading text, Part 2, Division 8, clause 302](https://www.parl.ca/DocumentViewer/en/45-1/bill/C-39/third-reading#:~:text=Enabling%20Digital%20Trade%20Act).
Section numbers below refer to the proposed *Enabling Digital Trade Act*.
Check the applicable law, scope, commencement and regulations before reliance.

| Proposed provision | Evidence to assess and remaining work |
| --- | --- |
| 8 | Sections 4 and 5 distinguish operative issuance from copies. Test integrity and continuous controllability throughout the lifecycle. Required document content and change of medium need separate controls. |
| 11 and 12 | Preserve accessible information. Demonstrate how the key, mandate and signing process identify the person and indicate intention. |
| 13(1)(a) | Test exclusive exercise under sections 8 to 10 and 13, including concurrent attempts. |
| 13(1)(b) | Show how the recognized key history identifies the person in control, including representation and recovery. |
| 13(2) | Demonstrate acquisition and divestment at the same effective point. |
| 14, 16 and 17 | Supply reliable time or place evidence where applicable. Address endorsement content and identifiable amendments separately. Acceptance alone does not establish endorsement. |
| 21 | Assess the complete method against any applicable reliability factors prescribed by regulation. |

## Annex B. Digital Anchors and witnesses (informative)

One possible profile uses a shared Digital Anchor service to check the
operative issuance and confirm only one successor to a current head.
A signed confirmation could bind the anchor, predecessor, selected action,
rulebook version and effective point. Verifiers would check its authorization
and require fresh evidence that the confirmed head still applies. The
service would need to prevent conflicting confirmations even after failover.

An OpenETR Anchor Event identifies the artifact at issuance. It does not
perform this coordination. A profile could explore [TrustDID](https://trustdid.ca/)
for authority recognition and [Spurline witness receipts](./OPENETR_RELAY_WITNESS_RECORDS_DESIGN_NOTE.md)
for independent observations. Neither capability alone supplies the
single-successor guarantee. Other arrangements meeting the same tests are
permitted. No specific registry, relay, blockchain or provider is required.
