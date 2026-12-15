# Gaia-X and OpenETR

*What can a buyer verify after a record leaves the data space that produced it?*

A European laboratory tests a shipment of wine. A Canadian importer receives
the certificate of analysis by email. The laboratory belongs to an industry
data space that uses Gaia-X. The importer has never joined it.

The PDF opens easily enough. Can the importer check who issued it, whether
the laboratory was authorized to perform that test, and whether a correction
has been issued since?

## Policy Proposition

**A recipient should be able to check evidence it is entitled to hold without
having to maintain membership in the originating ecosystem.**

Gaia-X gives organizations a framework for agreeing how to establish trust
when they work together. OpenETR could help them preserve the evidence behind
a particular record so another organization can examine it later. This brief
explores a possible integration. Each ecosystem would decide what evidence
it can share and which decisions remain with its members.

## What Gaia-X contributes

Think of a **data space** as an agreement among organizations, together with
the services that put it into practice. A laboratory, exporter and buyer might
agree on who can participate, how they describe test results, and who can
obtain them. Each can continue to operate its own systems.

The [Gaia-X Association](https://gaia-x.eu/faq/) develops common specifications
and rules that different ecosystems can use. Three elements of its
[Trust Framework](https://docs.gaia-x.eu/technical-committee/architecture-document/latest/trust_framework_architecture/)
help explain how this works.

- **Verifiable credentials** carry signed claims about participants and services.
  An ecosystem can issue a membership credential after checking its entry criteria.
- **Registries** identify accepted trust service providers and the formats
  used to express claims. This helps participants interpret one another's evidence.
- **Gaia-X Digital Clearing Houses** run services that check participants or
  services against defined Gaia-X compliance criteria. Multiple operators can
  provide these checks.

The scope of each check matters. A laboratory might meet the conditions for
membership while holding accreditation for only some tests. To check the
wine certificate, the importer needs evidence covering the particular test,
the laboratory and the relevant date. The accrediting body is a natural
source for that evidence.

## What travels with the certificate?

[![A signed statement binds a hash-identified artifact to a signing key. Linked statements form an Evidence Graph. A rulebook determines Consequential State, which a relying party can recognize for its purpose.](../docs/images/openetr-universal-binding.svg)](../docs/images/openetr-universal-binding.svg)

The laboratory could send the PDF through its existing channel and make the
supporting signed statements available separately. The importer could use
another application to perform four checks.

| Importer's question | How OpenETR could help |
| --- | --- |
| Is this the exact file the laboratory referenced? | Recalculate the file's digital fingerprint, its **Hash-Based Identifier**, and compare it with the value in the signed statement. |
| Which key signed the statement? | Use the **Key-Based Identifier** to verify the signature. Check separate evidence connecting that key to the laboratory at the relevant time. |
| What happened after issuance? | Follow the **Evidence Graph** from the signed issuance record to available notices and corrections. Record which sources were checked and when. |
| What follows under our rules? | Apply the importer's rulebook to the verified evidence. The resulting **Consequential State** might indicate that a correction has superseded the original result. |

**Recognition** is the importer's decision about what it can rely on for
this purchase. A regulator reviewing the same shipment may require additional
evidence. The importer can pass along the signed material it is authorized to
share while the regulator retains responsibility for its own decision.

## Which rules were in force?

Suppose the laboratory works in two data spaces. Both use the same general
terms, but only one authorizes the laboratory to issue this type of certificate.
A fingerprint of the common terms would match in both places. Which arrangement
did the laboratory invoke?

In [Verifiable Data Space](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7777199),
Menéndez Muñoz and colleagues examine this problem in section 2.5. Their
research proposal gives a credential a way to identify both its ecosystem
and the precise version of its trust rules. They call this signed configuration
a **Verifiable Data Space (VDS)**. Where another party delegated authority to
the issuer, a **Verifiable Anchor Delegation (VAD)** identifies who could
issue which kinds of credentials. The paper leaves recognition between
ecosystems open for further work.

OpenETR can apply a similar idea to the documents themselves. The laboratory
could cite the exact edition of the accreditation rules and the instrument
granting its authority. The importer could preserve those documents alongside
the rulebook it actually applied. A later reviewer could then distinguish
what the laboratory claimed from what the importer accepted and why.

The importer still needs an independent reason to recognize the accrediting
body. A signed reference to a rulebook cannot make it binding on the recipient.

## A practical test for a trade corridor

Give two independently operated applications a sample certificate, the
relevant authority records and a signed history. Then run three tests.

1. **Take the issuing portal offline.** Can the second application check the
   saved file, signatures and scope of accreditation using the evidence it
   retained? Record any checks that still require a live service.
2. **Introduce a later correction.** Give one application an older copy of
   the history. Can it distinguish a verified historical result from an
   up-to-date finding? A genuine copy can be incomplete.
3. **Change the buyer's rulebook.** Can a reviewer reproduce the earlier
   decision and explain why today's decision differs? Preserve the policy
   versions, evidence consulted and evaluation dates.

Keep sensitive reports in authorized storage. Agree on access, retention and
how recipients will learn of changes. If the buyer requires a current status
check and the source is unavailable, the system should say what remains unknown.

The most useful measure of success is whether a recipient can explain a
decision after the original circumstances have changed. That includes knowing
when the evidence is too old or too limited to act on.

## Further reading

- [Universal and Specific Contexts](../docs/specs/OPENETR_UNIVERSAL_AND_SPECIFIC_CONTEXTS_DESIGN_NOTE.md) explains how a witness can help a buyer assess when a signed statement existed.

- [Who says this certificate counts?](verifying-the-rulebook.md) follows a laboratory through a later withdrawal of accreditation.
- [Independently Verifiable Governing Documents](../docs/specs/OPENETR_GOVERNING_DOCUMENTS_DESIGN_NOTE.md) examines VDS, VAD and the technical design choices for integrators.
- [Recognition Boundary](../openetr/recognition.md) explains how relying parties decide what effect to give verified evidence.
