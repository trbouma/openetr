# Independently Verifiable Governing Documents

## Status and scope

Design note for review. This optional pattern uses existing OpenETR mechanisms.
It introduces no event kind, mandatory tag, new verifier default or dependency
on a particular governance system. Domain profiles define any shared encoding
and decision rules. The worked example is illustrative.

**The rules are outside the protocol. The evidence of the rules need not be.**

A rulebook, accreditation instrument, delegation, schema or published regulation
can be a Digital Artifact with its own Evidence Graph. The verifier can check
its bytes and signed history. The relying party decides which authorities and
rules apply, subject to the relevant institutional and legal requirements.
An unlimited sequence of signed references cannot supply that initial decision.

## What the paper contributes

Rodrigo Menéndez Muñoz and colleagues propose
[Verifiable Data Space: Content-Addressed, Versioned Trust Configuration for Federated Ecosystems](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7777199).
Their problem arises when an issuer participates in several federations.
The issuer's identity and a familiar credential format can leave the governing
ecosystem ambiguous. The authors put the claimed context inside the signed
credential so it survives a change of transport.

| Paper mechanism | Implication for OpenETR |
| --- | --- |
| Verifiable Data Space (VDS), sections 3.1 to 3.4 | Distinguish the stable identity of the ecosystem, based on its first configuration, from the digest of the precise version invoked. The configuration identifies governing parties, admitted types, schemas and validity rules. |
| Governance changes, section 3.4.4 | Every listed anchor signs its configuration. A successor also needs the approval threshold set by the preceding configuration. A profile could adopt this rule where parties share governance. |
| Verifiable Anchor Delegation (VAD), sections 3.5 to 3.6 | A governing party can separately authorize issuers for specific credential types. A delegated issuer identifies the granting party and exact delegation version. |
| Discovery and verification, sections 3.7 to 3.8 | Signed, addressable versions can be retrieved from alternative sources and cached. A verifier still needs a trusted starting point, relevant keys and sufficiently recent status information. |

A VDS trust anchor is a governing party. An OpenETR Anchor Event begins a
candidate Evidence Graph. An OpenETR Control Desk Key manages profiles.
None of these roles automatically confers either of the other two.

The paper's configuration digest covers a canonical representation excluding
identifier fields and proofs (section 3.1). OpenETR's Nostr binding hashes the
exact artifact bytes. A profile preserving a complete signed VDS file should
retain both identifiers and verify each according to its own rules. Copying
a VDS digest into the artifact tag could identify the wrong bytes.

## Three decisions to keep separate

[![A signed statement binds a hash-identified artifact to a signing key. Linked statements form an Evidence Graph. A rulebook determines Consequential State, which a relying party can recognize for its purpose.](../images/openetr-universal-binding.svg)](../images/openetr-universal-binding.svg)

Apply this pattern twice. First check the signed statement about the certificate.
Then check the accrediting body's statement about the delegation that the laboratory
invoked. Each statement has its own signer and subject.

| Question | Evidence and policy |
| --- | --- |
| Was the issuer authorized at issuance? | Check the claimed governance version, delegation scope, key history, effective dates and support for the issuance time. |
| Is the issuer authorized now? | Check current standing and subsequent changes with the freshness required for this purpose. |
| Can the relying party accept this record today? | Apply its selected rulebook, including any historical or continuing authority requirements, withdrawal effects and applicable external requirements. |

The paper distinguishes point-in-time and current validity. Under its model,
current type policy and lifetime limits can still matter for historical
credentials. OpenETR leaves those choices to the relevant profile.
An effective date, a signer's claimed creation time, an independent observation
and a verifier's decision time are distinct facts.

## Worked example for an integrator

1. An accrediting body preserves the January rulebook and a delegation covering a named laboratory, test and interval as separate artifacts. Each can have a signed kind `1415` Anchor Event with its own `o` digest. The receiver obtains a recognized starting key or governance identifier through its established onboarding process.
2. In March the laboratory issues a certificate. One possible profile places the rulebook and delegation identifiers inside the certificate before hashing it. The laboratory signs an anchor for those exact certificate bytes. Substituting a different rulebook reference would change the artifact digest.
3. If the PDF must stay unchanged, the laboratory can instead sign a separate manifest identifying the certificate digest, specific issuance event, governing documents and claimed relationships. Anchor the manifest as its own artifact and deliver it with the evidence package. The profile must specify the manifest format, discovery, signer checks and treatment of missing or conflicting manifests. A later manifest is evidence of a later assertion. It cannot by itself prove what was invoked in March.
4. In September the accrediting body publishes a withdrawal concerning the delegation. A publisher notice can express its position on its own anchored document. Bind the notice to that graph using the same `o` and the appropriate `e` reference. A revised instrument with changed bytes gets a separate anchor. Preserve the signed relationship and evaluate its meaning under the profile.
5. In December the buyer checks the evidence against its own policy. A prospective withdrawal may leave the March test acceptable. A finding covering February onward may trigger review. Insufficient evidence of timing or an unresolved conflict should be reported explicitly.

A query for the certificate digest alone will not find every related artifact.
Follow the signed references and obtain the relevant histories separately.
Keep each graph's ancestry within its own artifact digest. Avoid using an
ordinary predecessor reference to join two distinct artifact histories.

## Reproducing a decision

Record the decision purpose, evaluation time, rulebook identifier and version,
and, where available, the digest of the exact policy bytes. Preserve the
publisher's claimed context separately. Include the selected event IDs,
supporting artifacts and schema versions, accepted key and delegation evidence,
retrieval scope, freshness limits, conflicts, findings and recognition decision.
If software implements a prose rulebook, identify the implementation and
parameters used. Identical prose alone cannot ensure identical execution.

Preserve required bytes through authorized storage or durable retrieval
arrangements. A public digest may reveal links between participants. Restrict
access to sensitive delegations and supporting identity evidence as appropriate.

The [witness record draft](OPENETR_WITNESS_RECORD_SPEC.md) already uses
`witness_policy_digest` for a witness's policy. That field has a specific
purpose. A verifier's rulebook and an issuer's governing instrument may be
different documents.

## Limits and tests

- **Initial trust.** Present a self-consistent history for an unfamiliar authority. Verify its signatures and report the missing basis for recognition. The paper makes initial selection external in section 4.2.
- **Backdating.** Present a statement first observed after withdrawal that claims an earlier date. Section 4.3 acknowledges this risk. Test whether independent observations support the required time bound. A later observation cannot establish earlier existence. A valid signature alone cannot identify who used a compromised key.
- **Freshness.** Withhold the September withdrawal from one source. A cached version can pass every integrity check. Report the limits of coverage and apply the profile's refresh or review rules. The local cost measurements in section 6.2 use embedded keys and omit network timing.
- **Divergence.** Supply competing successors or a delegation from another federation. Section 5.3 leaves forks, mergers and cross-ecosystem recognition open. Keep competing evidence visible and require an explicit policy for resolving it.
- **Replay.** Reconstruct a prior decision with the retained inputs, then evaluate again using current evidence. Report which input or rule changed and distinguish the historical finding from the present decision.

## Related documents

- [Universal and Specific Contexts](OPENETR_UNIVERSAL_AND_SPECIFIC_CONTEXTS_DESIGN_NOTE.md) maps the paper's four requirements to OpenETR and Spurline witnessing.

- [Policy brief for general readers](../../docs-site/policy-briefs/verifying-the-rulebook.md)
- [Committee draft, clause 13.5](OPENETR_DRAFT_NATIONAL_STANDARD.md#135-evidence-of-governing-documents)
- [System integration considerations](SYSTEM_INTEGRATION_CONSIDERATIONS.md)
- [Nostr wire format](OPENETR_NOSTR_WIRE_FORMAT_SPEC.md)
- [Trust Registry Query Protocol integration](OPENETR_TRQP_INTEGRATION_NOTE.md)
