# Universal and Specific Contexts in OpenETR

## Design decision

**OpenETR provides a common way to verify evidence across domains. Each domain
can make the context needed to interpret that evidence explicit and portable.**

Consider a laboratory that belongs to two trade networks. It uses the same
signing key in both. A buyer can identify a particular certificate and check
the signature. Which network's accreditation did the laboratory invoke for
this test? Neither identifier answers that question. The laboratory can
include the answer in the signed material so it travels with the certificate.

This design note proposes an optional pattern for domain profiles. It leaves
the wire format, Core Record Ruleset 1.0 and the ten axioms unchanged.
It describes how to assess a profile against four requirements. It makes
no claim of implemented end-to-end conformance.

## What is universal?

Universal here describes a common set of questions that independent systems
can ask of the same evidence. Each binding still specifies how to encode,
hash, sign and verify the evidence.

[![A signed statement binds a hash-identified artifact to a signing key. Linked statements form an Evidence Graph. A rulebook determines Consequential State, which a relying party can recognize for its purpose.](../images/openetr-universal-binding.svg)](../images/openetr-universal-binding.svg)

**The cryptographic binding is universal. Its meaning and consequences are contextual.**
The signed statement identifies the artifact and the key used to sign the claim.
Different signature schemes can use different key sizes and encodings.

| OpenETR component | Common question | Example in a laboratory network |
| --- | --- | --- |
| Hash-Based Identifier (HBI) | Which exact artifact bytes? | The certificate, the accreditation instrument and each edition of the rules have separate identifiers. |
| Key-Based Identifier (KBI) | Which signing key verifies this statement? | A directory or credential links the key to the laboratory for a particular period. |
| Evidence Graph | Which signed statements are linked, and how? | An issuance, correction and withdrawal can be examined alongside related authority evidence. |
| Consequential State | What follows under the identified rules and available evidence? | One rulebook permits historical test results. Another requires a current test. |

The process of deriving state is shared. The result depends on the selected
evidence, rulebook and evaluation parameters. Recognition remains a decision
for a relying party acting within its mandate. A signature by the same key
can carry different weight in different networks.

## Mapping a specific context

A domain profile can specify the following steps for a publisher and verifier.

1. **Name the ecosystem.** Include a stable, resolvable identifier for the particular network in the signed credential payload. Specify how a recipient can obtain its governance history from authorized sources or a retained copy. A shared umbrella agreement can cover many networks.
2. **Identify the edition and authority.** Include digest references to the exact governing configuration and any delegation invoked. Bind the credential type, permitted activity and relevant schema to that configuration. Keep the network's stable identity distinct from the identifier of each edition.
3. **Preserve the signed claim.** Anchor the issued artifact using its exact bytes. Keep each governing artifact's own history separately discoverable. A profile can use the same OpenETR mechanisms for a rulebook, a delegation and a certificate. The issuer's signed references explain how those histories relate.
4. **Verify the claim against an independently accepted starting point.** Check the governing parties, authorized transitions between versions, historical key bindings, delegation scope, effective intervals and relevant changes. A network cannot establish its own standing with the buyer simply by signing its own rules.
5. **Record the relying party's decision.** Preserve the context the publisher invoked, the rulebook and version the verifier actually applied, the decision purpose, time, supporting evidence and retrieval limits. Record any unresolved authority or timing question.

A buyer may recognize several networks. Each claimed context needs its own
assessment. The buyer can also apply a local rulebook to evidence from a
foreign network. Doing so creates no automatic equivalence between them.

## The four requirements

Section 2.9 of [Menéndez Muñoz et al., *Verifiable Data Space*](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7777199)
defines four tests for binding a credential to its originating data space.
The paper uses a Verifiable Data Space (VDS) for the governing configuration
and a Verifiable Anchor Delegation (VAD) for delegated issuance authority.
An OpenETR profile could meet the same tests without requiring every OpenETR
record to carry that structure.

| Requirement | What OpenETR contributes | What the profile must demonstrate |
| --- | --- | --- |
| R1. Explicit Context | HBIs identify governance artifacts. Signed statements can bind the issuer's claim to those identifiers. | A verifier can identify and resolve the specific ecosystem from the credential payload alone, even if the issuer participates in several networks. A relay address, signer key or shared schema is insufficient. |
| R2. Protocol Independence | Signed records can be carried through different channels and checked against retained evidence. | Export the credential, binding and necessary verification material. Verify the same claim after transfer to another system without the original session. Disclose which current status checks still require fresh information. |
| R3. Point-in-Time Verification | Versioned evidence histories and witness receipts can support historical evaluation. | Establish which configuration was in force, whether the key and issuer were authorized for the activity, and whether the available time evidence places issuance in the applicable window. Handle rotation, removal and missing evidence explicitly. |
| R4. Integrity of the Binding | Digests identify precise content and signatures protect the references a publisher made. | Authenticate the binding and check each referenced version, delegation and required schema against its expected digest. Detect substitution even if the replacement is also validly signed. |

**The location of the binding matters.** A signed sidecar can supply valuable
context for an existing PDF. If the PDF is the credential and contains no
ecosystem identifier, a sidecar alone falls short of R1 as written. A profile
could instead define a signed credential containing both the ecosystem
identifier and the PDF digest. The PDF would then be the referenced artifact.
A later association cannot establish what the original issuer claimed at issuance.

Likewise, a VDS identifier uses the paper's canonicalization and exclusions.
OpenETR's Nostr binding uses the SHA-256 digest of the exact artifact bytes.
Preserve both values where applicable and check each under its own rules.
See the [governing documents design note](OPENETR_GOVERNING_DOCUMENTS_DESIGN_NOTE.md)
for the distinction and the existing signed-manifest option.

## What Spurline witnessing adds

The paper identifies a backdating problem in sections 3.8 and 4.3. An issuer
who retains a key after losing authority may still sign a statement with an
earlier date. A recipient who sees only that statement has little basis for
distinguishing the declared date from the time the statement actually existed.

[Spurline's automatic witness](https://github.com/trbouma/spurline/blob/main/src/spurline/automatic_witness.py)
can issue a separate signed observation receipt for an eligible signed event.
The receipt binds the exact signed subject, including its signature, and
records when the witness observed it. The receipt's issuance time can be later.
A verifier can evaluate this independent assertion alongside the publisher's
claim. Its strongest contribution is to R3.

A receipt for an anchor covers the signed anchor. If the anchor commits to
a credential by digest, the verifier must still obtain and hash the credential
to check the binding. The witness need never have seen the underlying PDF.
A receipt for an anchor cannot date a separate governance link added later.
Witness material changes to the governing evidence separately where needed.

### A test of historical authority

Suppose accreditation begins on January 1 and ends on September 1 at 00:00 UTC.
A signed certificate claims March 15 issuance. A buyer evaluates it in December.

| Evidence available | Finding supported |
| --- | --- |
| A recognized witness reports a live March observation with an accepted upper time bound before September 1. | The exact signed statement existed by that bound. This addresses the possibility that it was first created after withdrawal. |
| A receipt claims August 31 at 23:59:59 UTC with two seconds of accepted uncertainty. | The upper bound reaches September 1 at 00:00:01 UTC. The receipt cannot establish existence before the cutoff. |
| A December backfill observes the event with a March creation date. | The witness observed it in December. The earlier date remains a publisher assertion. |
| No receipt is available. | The verifier lacks that source of timing evidence. Other evidence may suffice under its policy. |

Even an accepted March upper bound leaves open whether the statement was
created before January. Where the rulebook requires proof of both ends of
the interval, the verifier needs additional evidence. For example, a profile
could require the signed statement to incorporate an unpredictable challenge
released by a recognized authority after January 1. Its release and binding
would also need verification. If the interval remains uncertain, record that
limitation and apply the domain's review procedure.

The buyer still checks whether the accreditation covered that test, whether
a later finding affected earlier results and whether the buyer requires a
current test. Those are separate from the time of observation.

### Evaluating receipts

- Check the exact signed subject, receipt signature, witness authorization, applicable witness policy and lifecycle evidence. The receipt's `witness_policy_digest` identifies the observation policy. The issuer's governing document and buyer's decision rulebook each need their own identification.
- Apply a time bound only when the relying party accepts the clock evidence and policy. Version 1 and bounded version 4 carry numeric uncertainty. Versions 2 and 3 and operational or system version 4 supply no numeric bound. A null value never means zero.
- Distinguish independent witnesses from duplicate receipts or keys sharing one operator or clock. Preserve conflicting observations and explain any gaps in retrieval. Witness counts alone cannot establish the latest governance version.
- Keep receipt findings separate from Core Record Ruleset 1.0. Any consequence assigned to a receipt requires a separately versioned ruleset.

See the [Witness Record Specification](OPENETR_WITNESS_RECORD_SPEC.md)
for receipt formats, observation modes and assessment requirements.

## Do we need an eleventh axiom?

The recommendation is to retain ten. Axioms 1 and 2 distinguish artifact
identity and attribution. Axiom 4 provides links to related evidence.
Axioms 5, 8 and 9 explain rule-based derivation, recognition and contextual
authority. Axiom 10 establishes portability across systems and domains.

Applying those principles to the governing documents themselves gives us
the proposed design. Requiring every record to declare a governing ecosystem
would narrow the existing model and exclude useful cases such as a personal
record whose future relying parties are unknown. Explicit binding belongs in
profiles that need it. The [axioms page](../../docs-site/openetr/axioms.md)
summarizes this interpretation under Axiom 10.

## Suggested interoperability exercise

Give two verifiers the same signed certificate, governance history, authority
evidence, receipts and rulebook. Ask each to identify the network, reproduce
the historical finding offline and explain its confidence in the date.
Repeat with a substituted delegation, an omitted withdrawal and an expired
signer authorization. Record which failures are detectable and which require
a new status check. Finally, change only the buyer's acceptance policy.
The cryptographic findings should remain reproducible even if the decision changes.

See also the [Gaia-X briefing note](../../docs-site/policy-briefs/gaia-x-and-openetr.md)
and [committee draft, clause 13.5](OPENETR_DRAFT_NATIONAL_STANDARD.md#135-evidence-of-governing-documents).
