# How OpenETR could support Canada's Bill C-39

*Policy brief | 16 December 2026 | Proposed Enabling Digital Trade Act*

A carrier issues an electronic bill of lading. The seller transfers control to
the buyer. Both still have the same PDF. When the ship arrives, both present
it and ask for the goods.

A check of the file and the carrier's signature could succeed for both parties.
**How can the carrier determine who can exercise control now, and how could
another party check the basis for that decision?**

## Policy proposition

Canada could use an electronic bill of lading demonstration to test the
reliability of a complete method for identifying, protecting and transferring
an electronic trade document. OpenETR could make the evidence behind each
step independently verifiable. **Given sufficient, current evidence, a
verifier could determine who has exclusive control by applying a rulebook
to the OpenETR Evidence Graph.** The rulebook would specify whose keys
were authorized to perform each action and when that action took effect.

The practical test is whether two independent systems can agree on who
controls the operative record after a transfer, explain why, and prevent
the former controller from exercising the same power again.

[Read the draft OpenETR Transferable Record Ruleset 1.0](../docs/specs/OPENETR_TRANSFERABLE_RECORD_RULESET_1_0.md)
or [go directly to the Bill C-39 mapping in Annex A](../docs/specs/OPENETR_TRANSFERABLE_RECORD_RULESET_1_0.md#annex-a-canadas-bill-c-39-informative).

## What Parliament is considering

As of 16 December 2026, [Parliament lists Bill C-39 at third reading in the
Senate](https://www.parl.ca/legisinfo/en/bill/45-1/c-39). Part 2, Division 8,
clause 302 would enact the *Enabling Digital Trade Act*. Under clause 303,
the Governor in Council would set the commencement date or dates by order.
Royal Assent alone would leave that step outstanding.

The [proposed Act](https://www.parl.ca/DocumentViewer/en/45-1/bill/C-39/third-reading#:~:text=Enabling%20Digital%20Trade%20Act)
addresses specified federal requirements. Section 2 describes trade documents
that entitle a holder to claim performance and to transfer that right by
transferring the document. This example assumes a negotiable bill of lading
that meets that definition. Sections 5 to 7 set boundaries, including an
exclusion for securities and preservation of other applicable rules of law.

The bill leaves room for different technical approaches. Section 21 would
allow regulations to specify factors for assessing reliability. The following
questions could guide a demonstration as that policy work develops.

| Proposed provision | What a demonstration should establish |
| --- | --- |
| Section 8(1)(a) to (d) | The record contains the required information. A reliable method distinguishes the operative record from copies, keeps it capable of control throughout its effective life and protects it against unauthorized alteration. |
| Sections 8, 10 and 20 | If the medium changes, the replacement identifies the change and the earlier instrument ceases to operate. Test the process in both directions. |
| Sections 11 and 12 | Information remains accessible for later use. Where a signature is required or permitted, the method reliably identifies the person and indicates their intention. |
| Section 13 | Where possession matters, the method reliably establishes exclusive control and identifies the person in control. Transfer of possession is achieved through transfer of control. |
| Sections 14, 16 and 17 | Where applicable, preserve reliable evidence of time or place, required endorsement information and identifiable amendments. |

## What OpenETR can establish

The carrier can sign an **Anchor Event** identifying the exact bill of lading
by its digital fingerprint. An independent verifier can check the bytes and
the signature. Identical copies produce the same fingerprint. The carrier
also needs a reliable way to associate the shipment with the operative issuance
if several signed anchors exist for the same file.

[![A signed statement binds an identified artifact to a signing key. Linked evidence and a rulebook support a finding about state. The relying party decides what it accepts.](../docs/images/openetr-universal-binding.svg)](../docs/images/openetr-universal-binding.svg)

## Determining exclusive control from the Evidence Graph

Signed evidence of issuance, transfer, acceptance, amendment and surrender
forms an **Evidence Graph**. A verifier can trace the actions that changed
control under a transferable-record rulebook. This **Control Graph** explains
how control passed from one person to another. The current controller is
part of the **Consequential State** the verifier derives.

Consider the two parties presenting the same PDF. Under an illustrative
rulebook, the carrier would work through three questions.

1. **Who had control initially?** The carrier's authorized issuing key signed an event naming the seller as the first controller. The verifier checks the key's authority at issuance and the evidence connecting the seller to its representatives. Several authorized keys can act for one controller.
2. **When did control pass?** An authorized seller representative signed a transfer to the buyer. The buyer's authorized representative signed an acceptance linked to that transfer. Under this rulebook, once all required conditions are met, acceptance ends the seller's control and establishes the buyer's.
3. **Can the seller act again?** A later instruction from the seller can still carry a valid signature. The seller no longer controls the bill, so the instruction remains in the Evidence Graph but has no effect on control.

Applicable legislation and regulations could underpin the rulebook.
For example, proposed section 13 sets out the outcome a reliable method
must achieve. Participants would document how their rules for authority,
transfer and conflicting claims meet that test. A reviewer could then trace
each finding to the signed evidence, the rule in force at the time and its
legal basis. Private agreements cannot override applicable law.

The [Core Record Ruleset 1.0](../docs/specs/OPENETR_CORE_RECORD_RULESET_1_0.md)
leaves transfer decisions to extensions. The draft
[Transferable Record Ruleset 1.0](../docs/specs/OPENETR_TRANSFERABLE_RECORD_RULESET_1_0.md)
sets out the proposed tests for exclusive control and divestment.
The [Nostr wire format](../docs/specs/OPENETR_NOSTR_WIRE_FORMAT_SPEC.md)
describes transfer initiation and acceptance. A pair of valid signatures
can still appear on competing transfers. An auditor discovering that conflict
after delivery would be too late to protect the parties.

## When two transfers compete

What if the seller signed two transfers while still authorized, and each
buyer saw only one? Each could reconstruct a plausible history. The method
must keep both transfers from taking effect across participating systems.
The rulebook must specify what evidence is sufficiently current and complete,
how conflicts are resolved and who can resolve them. If the evidence cannot
establish a single controller, the carrier should treat control as unresolved
and pause delivery. Message arrival order alone cannot settle the question.

## Where TrustDID could help

[TrustDID](https://trustdid.ca/) describes signed document receipts,
domain-published verification keys and trust registry services for
Digital Trust Canada's Canada-X demonstrator. Its [trust registries](https://trustdid.ca/trust-registries/)
could help participants assess which organizations they recognize for a
particular role. A further step would connect the key used for a particular
transfer to an authorized representative and capture that person's intention.

A joint pilot could also test an optional **Digital Anchor** with TrustDID
if participants need a shared way to coordinate competing transfers. Unlike
the OpenETR Anchor Event that identifies the bill, this service could confirm
only one transfer from a given prior state. Its signed confirmation would
become evidence in the graph. A verifier would check the service's authority
and the confirmation under the same rulebook. This capability remains to be
demonstrated. The proposed Act does not prescribe a separate service.

This division of responsibilities keeps the evidence portable. A reviewer
could reconstruct a past transfer from retained evidence while a carrier
deciding whether to release goods may still need a fresh control check.

## A demonstration for Digital Trust Canada

Invite a carrier, a seller and a buyer to use separate applications with a
fictional shipment. Give an independent reviewer the evidence and the
versioned rulebook. Ask the participants to demonstrate five outcomes.

1. **Identify the operative bill.** Present two identical PDFs and a competing issuance. Show which issuance the carrier recognizes and how unauthorized changes are detected and prevented from taking effect.
2. **Transfer control.** Identify the controller before and after the transfer. Verify authority, intention, endorsement where applicable and the point at which the seller loses the ability to exercise control.
3. **Attempt a second transfer.** Send conflicting instructions through separate applications at the same time. At most one can become effective. Replay the losing instruction after recovery and confirm it remains ineffective.
4. **Withhold evidence.** Give one application a stale graph that omits the buyer's acceptance. Show how it detects that it lacks sufficient evidence to authorize delivery. Restore the missing evidence and have both applications independently derive the same controller.
5. **Surrender and audit.** Complete delivery and attempt to use the bill again. Have the reviewer reconstruct the decision after the originating application is offline, including any limits on what the retained evidence proves.

[Spurline witness receipts](relays-as-accountable-witnesses.md) could add
independent evidence that a particular signed instruction existed by a
given time, subject to the accepted clock and witness policy. Seeing an
instruction first does not settle which transfer takes effect.

## Recommendation

Publish the test cases, the rulebook and the results, including failures and
unresolved assumptions. Ask an independent reviewer to assess the complete
method against the applicable federal requirements and any regulations in
force at the time. A successful pilot would give policymakers concrete evidence
for evaluating reliability while leaving room for other implementations.

The most revealing question for the carrier is simple. **When both parties
present the same genuine file, what prevents the wrong party from using it?**

## Further reading

- [Bills of lading in OpenETR](../bills-of-lading.md)
- [Digital trade needs consequential state](digital-trade-needs-consequential-state.md)
- [Universal and specific contexts](../docs/specs/OPENETR_UNIVERSAL_AND_SPECIFIC_CONTEXTS_DESIGN_NOTE.md)
