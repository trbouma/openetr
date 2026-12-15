# Recognition Boundary

OpenETR is focused on end-verifiable Evidence Graph records and the Consequential State
that can be derived from it under an identified ruleset. Control is one
important class of Consequential State, but not the only one.

Recognition frameworks decide what effect to give that evidence.

The recurring pattern is:

```text
real-world object, product, document, or record
  -> canonical file or data artifact
  -> digest
  -> signed Anchor Event
  -> signed evidence records or linked evidence records
  -> evidence validation and an identified ruleset
  -> Consequential State
  -> verifier, registry, authority, or relying party recognizes the state
  -> effect
```

OpenETR preserves Evidence Graph records and derives Consequential State that a
recognition layer can evaluate. OpenETR does not decide external effect.

Ownership is a legal effect, not a cryptographic primitive. A legal regime may
recognize OpenETR control state and give it property-law consequences, but
OpenETR itself does not establish ownership.

## Control Questions

OpenETR can answer questions such as:

- what object digest is being referenced?
- which Anchor Event began the candidate Evidence Graph?
- which signed events reference the same object?
- how do evidence events link through `e` references?
- which profile key signed each event?
- what Consequential State can be derived from the Evidence Graph under the defined rules?
- which linked evidence records point back to the object?

## Recognition Questions

Other systems decide questions such as:

- is this signer legally authorized?
- is the issuer recognized as a warehouse operator?
- does this profile satisfy KYC or onboarding requirements?
- does a registry recognize the event?
- does a statute give legal effect to the transition?
- should a transfer, encumbrance, discharge, redemption, or termination be accepted under a policy?

## Recognition Inputs

Recognition may depend on:

- local allow lists or known entities;
- contacts and references;
- TRQP;
- Web of Trust;
- OpenETR attestation events;
- KYC providers;
- registries;
- enterprise account systems;
- contractual network rules;
- statutory or regulatory requirements.

## Verifier Rule Books

Because OpenETR is an open signed-event system, any organization can write a
verifier rule book that evaluates the same Evidence Graph.

A generic verifier should expose warnings rather than pretending invalid,
conflicting, or unrecognized events do not exist. Those events remain
inspectable evidence even when they do not contribute to Consequential State.

A domain verifier can add stronger rules, safeguards, or exemptions.

## Checking the rulebook itself

The same tools that identify a certificate can identify the exact rulebook
or delegation cited by its issuer. A relying party can check those documents,
decide which authorities it recognizes and record the rules it actually used.
This makes it possible to explain a past decision even after a website changes.

Read [Who says this certificate counts?](../policy-briefs/verifying-the-rulebook.md)
for an example or see the [governing documents design note](../docs/specs/OPENETR_GOVERNING_DOCUMENTS_DESIGN_NOTE.md).

## Source Specs

- [OpenETR Generic Verifier Policy](https://github.com/trbouma/openetr/blob/main/docs/specs/OPENETR_GENERIC_VERIFIER_POLICY.md)
- [OpenETR TRQP Integration Note](https://github.com/trbouma/openetr/blob/main/docs/specs/OPENETR_TRQP_INTEGRATION_NOTE.md)
- [OpenETR Nostr Web Of Trust Integration Note](https://github.com/trbouma/openetr/blob/main/docs/specs/OPENETR_NOSTR_WEB_OF_TRUST_INTEGRATION_NOTE.md)
- [ZK-SNARKs And Hash Commitments Design Note](https://github.com/trbouma/openetr/blob/main/docs/specs/ZK_SNARKS_AND_HASH_COMMITMENTS_DESIGN_NOTE.md)
