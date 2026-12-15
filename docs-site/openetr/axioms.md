# OpenETR Axioms

The ten axioms are the centre of gravity of this page. They describe what
OpenETR treats as evidence, how Consequential State is derived, and where the
protocol's responsibility ends. The Canonical Definitions provide the precise
vocabulary needed to express those axioms, while the Five Maxims distill what
follows from them into statements that are easier to remember and apply.

Read the definitions first as a common vocabulary, the axioms as the
foundational model, and the maxims as its practical summary. The axioms are a
conceptual guide; the wire-format specification and implementation
specifications define the normative technical details.

## Canonical Definitions

The core definitions are repeated here for convenience:

**Evidence Graph** is the current term for the structure formerly called a
Digital Controllable Record (DCR). It includes evidence beyond control actions;
the Control Graph remains a ruleset-specific subset. The rename does not
change the wire format or the meaning of Digital Artifact or Digital Original.

- A **Digital Artifact** is persistent digital content with a unique content
  identity, normally expressed as a Hash-Based Identifier.
- A **Hash-Based Identifier (HBI)** is an identifier derived by applying a
  specified cryptographic hash function to the exact bytes of a Digital
  Artifact. It enables independent verification that presented bytes match
  the identified artifact. It does not establish truth, provenance, authority,
  or effect, nor identify a unique Evidence Graph or Digital Original.
- An **Evidence Graph** is the signed evidence structure from
  which defined rules derive Consequential State concerning a Digital Artifact
  after the evidence is validated.
- **Consequential State** is state that follows when validated Evidence Graph records are
  evaluated according to defined protocol and verifier rules. It is a derived
  result, not another event or authoritative database row.
- A **Digital Original** is a Digital Artifact with Consequential State.
- A **Key-Based Identifier (KBI)** is an identifier whose canonical value is
  public-key verification material or a deterministic encoding of that
  material. It identifies the signing key used to verify attributable signed
  evidence; it does not, by itself, establish the identity, actor type,
  authority, role, or recognition of the actor associated with that key.

The complete set of formal terms is maintained in
[Clause 3 of the OpenETR committee draft](https://github.com/trbouma/openetr/blob/main/docs/specs/OPENETR_DRAFT_NATIONAL_STANDARD.md#3-terms-and-definitions).

## Ten Axioms

The diagram summarizes how the core terms relate before the axioms state the
model's foundational propositions.

![OpenETR model showing Digital Artifact, Evidence Graph, Consequential State, Digital Original, Recognition, and Effect](../assets/images/openetr-model.png)

The identifier roles are complementary. A cryptographic digest is the value
underlying an HBI; SHA-256 is OpenETR's current artifact hash function. Hex and
unpadded Base64URL can represent the same digest. Neither identifier alone
establishes the truth of a statement or an actor's authority.

### 1. The Hash-Based Identifier Identifies The Artifact

A **Digital Artifact** is identified by a **Hash-Based Identifier**, derived
from its exact bytes using a specified cryptographic hash function, independently
of its filename, location, format, or number of copies.

### 2. A Signature Attributes A Statement

Every OpenETR event is an immutable, attributable statement by a signing key.
A valid signature establishes authorship and integrity; it does not, by
itself, establish authority, recognition, or legal effect.

[![A signed statement binds a hash-identified artifact to a signing key. Linked statements form an Evidence Graph. A rulebook determines Consequential State, which a relying party can recognize for its purpose.](../docs/images/openetr-universal-binding.svg)](../docs/images/openetr-universal-binding.svg)

The same binding works for a certificate, a photograph or a rulebook.
The domain supplies the meaning of the statement and the rules for acting on it.

### 3. An Anchor Begins A Candidate Record

An **Anchor Event** establishes the starting point of a candidate **Evidence Graph**. It does not, by itself, establish uniqueness,
validity, or recognition.

### 4. Links Construct The Evidence Graph

Evidence Graph records reference prior records and related evidence through cryptographic
identifiers. These links construct an **Evidence Graph** from which protocol
rules can derive Consequential State. The portion concerned specifically with
control transitions forms the **Control Graph**. Links establish relationships;
they do not, by themselves, establish validity or state.

### 5. Events Are Evidence; State Is Derived

Events are not overwritten to represent current state. **Consequential State**
is derived by evaluating signed Evidence Graph records according to defined rules.

Domain rulebooks supply the additional semantics needed to interpret domain
assertions, including incorporated schemas, vocabularies, and standards. OpenETR
defines its core evidence conventions without prescribing a universal domain model.

### 6. Invalid Claims Remain Visible

Conflicting, unauthorized, or malformed statements remain part of the
available evidence. A verifier warns about or excludes them according to its
rule book rather than erasing signed history.

### 7. A Digital Original Has Consequential State

A **Digital Original** is a Digital Artifact for which consequential state has
been established through an Evidence Graph. Identical copies represent the same artifact;
copying its bytes does not independently create another consequential history.

Whether a person, institution, system, or law recognizes that state as
authoritative for a particular purpose remains a separate question.

### 8. Verification Is Separate From Recognition

OpenETR verifies digests, signatures, event links, graph structure, and
protocol transitions. External systems, policies, institutions, and laws
determine recognition and effect.

### 9. Identity Is Actor-Neutral And Contextual

A **Key-Based Identifier (KBI)** identifies public-key verification material
used to attribute signed evidence. It does not identify an actor as a matter of
protocol. Whether a KBI is associated with a person, organization, service,
device, or autonomous agent, and whether that actor is recognized or
authorized for a particular purpose, is determined by the applicable context.

In the Nostr binding, the 32-byte public key is the KBI. Its hexadecimal form
is the canonical wire encoding, while `npub` is the human-readable encoding of
the same key.

### 10. Evidence Graphs Are Portable Across Systems And Domains

Signed records do not belong to one application, relay, operator, or
jurisdiction. Domain adapters translate business actions into the general
OpenETR model, while any conforming system can store, retrieve, and verify the
resulting Evidence Graph.

Portability of evidence does not imply identical interpretation or recognition.
Semantic interoperability requires compatible domain rules; it does not require
every participant to use an identical rulebook for every purpose.

The same verification methods can also apply to the governing documents.
For example, two networks can verify the exact accreditation rules cited by
a laboratory and still reach different decisions about accepting its results.
See [Universal and Specific Contexts](../docs/specs/OPENETR_UNIVERSAL_AND_SPECIFIC_CONTEXTS_DESIGN_NOTE.md).

## Five Maxims

The same model can be expressed in five short statements:

1. **Hashes identify artifacts.** A Hash-Based Identifier establishes which exact Digital
   Artifact the evidence concerns, independently of its filename, location, or
   number of identical copies.
2. **Signatures attribute.** A valid signature establishes that a particular
   signing key made a statement concerning the artifact, without by itself
   proving the signer's identity, authority, or recognition.
3. **Links order.** Cryptographic references connect signed records into an
   Evidence Graph and establish their claimed relationships, without by
   themselves deciding whether those records are valid or effective.
4. **Rules determine what follows.** Defined protocol and verifier rules
   evaluate the available Evidence Graph records and derive the Consequential State that
   the evidence supports.
   Domain rulebooks also specify the meaning of domain assertions, directly or
   through incorporated standards; cryptographic verification alone supplies
   neither that meaning nor agreement on it.
5. **Recognition gives effect.** A relying party, institution, agreement, or law
   determines whether to accept the evidence or derived state for a stated
   purpose and what consequence that acceptance produces.

The first three maxims describe portable cryptographic evidence. The fourth
describes the derivation of Consequential State. The fifth preserves the
boundary between what OpenETR can verify and the effect that others choose or
are required to give the result.

## Related Reading

- [OpenETR committee draft](https://github.com/trbouma/openetr/blob/main/docs/specs/OPENETR_DRAFT_NATIONAL_STANDARD.md)
- [OpenETR Overview](index.md)
- [Protocol Layer](control-layer.md)
- [Consequential State](consequential-state.md)
- [Recognition Boundary](recognition.md)
- [Nostr Wire Format](wire-format.md)
- [Evidence Graph design note](https://github.com/trbouma/openetr/blob/main/docs/specs/DIGITAL_CONTROLLABLE_RECORD_DESIGN_NOTE.md)
