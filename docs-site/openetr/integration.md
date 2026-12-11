# Integration Model

OpenETR is intended to integrate with multiple independent systems.

The goal is not to require every participant to use one shared application.
The goal is to make end-verifiable Evidence Graph records portable.

OpenETR is not intended to replace existing ETR platforms, warehouse receipt
systems, registries, document services, or trade networks. It is intended to
work behind the scenes as a connective evidence layer: content-derived object
identifiers, signed Evidence Graph records, defined rules, and graph links
can be stored anywhere the signed event data is preserved, while existing
systems keep their own user interfaces, databases, workflows, and rulebooks.

## Integration Styles

An optional experimental convention lets participating applications discover
[Relay Witness Records](https://github.com/trbouma/openetr/blob/main/docs/specs/OPENETR_RELAY_WITNESS_RECORDS_DESIGN_NOTE.md)
alongside anchors and notices. These are independently signed observation
receipts assessed under a separate witness trust policy, not additional
Core Record Ruleset 1.0 transitions. Spurline implements receipt generation;
Oakgate implements discovery, signature and exact signed-event binding checks,
and display. Full witness authorization and trust-policy evaluation is separate.

A receipt referencing an event ID is only a discovery candidate. Because the ID
excludes the original signature, applications must also verify the receipt's
`signed_event_digest`: Spurline commits to the event ID and exact signature bytes
together under a domain separator. This distinguishes observing contents from
observing that particular signed record. A later signature over the same contents
cannot reuse the earlier receipt. No separate signature-only hash is required.
Neither an event ID nor a matching digest alone establishes a trustworthy time;
the signed observation, authority and clock evidence must be assessed separately.
See the [binding definition](https://github.com/trbouma/openetr/blob/main/docs/specs/OPENETR_RELAY_WITNESS_RECORDS_DESIGN_NOTE.md#the-observed-claim-and-signature-binding).

The convention uses existing Nostr events and filters without changing the
transport or event envelope. Its experimental kind 1418 and receipt schema are
not an approved NIP or normative OpenETR standard. They could inform future relay
and OpenETR standards through review, interoperability testing and explicit
versioning; existing ruleset semantics remain unchanged.
See [Relays as Accountable Witnesses](../policy-briefs/relays-as-accountable-witnesses.md)
for the architectural rationale.

Spurline additionally implements optional PQ-signed version-4 receipts and
explicit until-revoked witness authorization. These preserve the subject event
and require separate algorithm, policy/key-binding and lifecycle verification.
They do not imply PQ support in the OpenETR component or Oakgate, or change core
ruleset outcomes. Unknown profiles must remain unsupported rather than being
displayed as successfully verified. See the
[deployed PQ milestone](https://github.com/trbouma/spurline/blob/main/docs/pq-witness-milestone.md).

The [Witness Record Specification (draft 0.2)](https://github.com/trbouma/openetr/blob/main/docs/specs/OPENETR_WITNESS_RECORD_SPEC.md)
defines proposed producer and verifier requirements, compatible receipt
versions, and separate cryptographic, authorization and time-policy outcomes.
It is an optional draft, not a change to Core Record Ruleset 1.0.

An implementation can use OpenETR by:

- importing the Python component;
- executing the CLI;
- wrapping OpenETR with REST APIs;
- using the demonstration FastAPI app;
- publishing and querying Nostr events directly;
- storing and replaying signed events locally.

## Suggested Integration Milestones

Integrators do not need to adopt every OpenETR surface at once. A practical integration can move through a few clear milestones.

| Milestone | Integration Question | OpenETR Concern |
| --- | --- | --- |
| Map domain terminology | What does the domain call the issuer, holder, controller, pledgee, secured party, receipt, record, or action? | Map domain words to OpenETR concepts such as Digital Artifact, Anchor Event, Evidence Event, Evidence Graph, Commitment Profile, Acting Profile, contact, reference, ruleset, and recognition policy. |
| Separate consequential evidence from document movement | How do documents move today, and where should Evidence Graph records live? | Use OpenETR to preserve portable signed evidence while allowing PDFs, files, records, registry entries, or business documents to move through existing channels. |
| Define the host-system boundary | Which existing or new system owns users, accounts, workflow, documents, and policy? | Treat OpenETR as portable signed evidence underneath the host system rather than as the host system's application database. |
| Define authentication and recognition | How are users authenticated and recognized in the relevant domain or jurisdiction? | Let the host system, domain adapter, registry, KYC provider, trust framework, or verifier policy decide whether an actor is recognized for a particular role. |
| Choose an integration surface | Should the system embed OpenETR, call a service, execute the CLI, or implement the protocol directly? | Use the Python component, REST APIs, CLI `--json`, or direct wire-format integration according to the system architecture. |
| Choose a wire format strategy | Is the Nostr event format sufficient, or does the integrator need another transport or storage format? | Nostr is the initial OpenETR binding, but the protocol model is portable. An integrator may choose another event, message, storage, or transport protocol if it preserves equivalent Evidence Graph records and state-derivation semantics. |

The first milestone is often conceptual rather than technical. OpenETR becomes
easier to integrate once the domain-specific language is mapped to Digital
Artifacts, Evidence Graph records, state transition rules, and recognition policy. For
example, a warehouse receipt system may use warehouse operator, depositor,
holder, secured party, and receipt state, while OpenETR represents those
concerns through profiles, contacts, references, object ids, signed events,
and verifier output.

## One Component, Multiple Modes

The reference implementation is intended to support both humans and agents.

```text
Human web UI
Agent REST/API calls
Human CLI
Agent CLI with --json
        ↓
shared OpenETR component
        ↓
identifier resolution
baseline or custom policy guards
event publication / query
structured verifier output
```

The web app provides human-facing pages and forms, while its REST APIs provide a machine-facing service boundary.

The CLI provides human-readable terminal output by default, while `--json` provides a machine-facing mode for agents, scripts, CI jobs, and automation.

All of these modes should route through the same OpenETR component and service layer so that object identifiers, participant resolution, guard policy, event construction, and verifier output remain consistent.

## Embedded Or Service Integration

An application can integrate OpenETR in either of two primary ways:

- embed the `openetr` component directly in its own runtime;
- call REST APIs exposed by a running OpenETR instance.

Embedded integration is useful when the host application wants OpenETR behavior inside its own process, account model, workflow, signing, logging, or deployment boundary.

REST integration is useful when the host application is not Python-based, wants an HTTP service boundary, or wants to share a running OpenETR service across several applications.

Both approaches should use the same OpenETR protocol behavior underneath:
Evidence Graph records, state transition rules, and consequential-state derivation.

## Relay-Backed State

OpenETR state can be relay-backed.

The minimal bootstrap can be as small as:

- root key or a reference to a root key;
- bootstrap/home relay list.

Profiles, profile settings, aliases, contacts, references, and signer material can then be discovered or recovered through relay-backed records, depending on the integration profile.

## Stateless App Boundary

The strongest integration pattern is a stateless or mostly stateless host application.

In this pattern, the host application keeps its own product database, account
model, document store, workflow state, and recognition policy. OpenETR
provides portable Evidence Graph records and Consequential State derivation.

The host application may store very little OpenETR-specific local state:

- a Control Desk Key, root key, or reference to a managed key;
- bootstrap or home relays;
- optional cache/index data for performance.

The OpenETR evidence needed for state derivation can be reconstructed from
signed events:

- Commitment Profiles and profile configuration;
- Anchor Events;
- evidence events;
- graph links;
- signer attribution;
- verifier warnings.

This means OpenETR can be added behind an existing application boundary without making OpenETR the application database.

## Passkey-Style Key Custody

OpenETR can be integrated in a way that feels similar to passkeys.

With passkeys, a device or platform keeps a private key on behalf of a user. The user normally does not see or handle the private key directly. The user sees meaningful application concepts such as accounts, devices, approvals, and sign-in prompts.

OpenETR can use the same product pattern.

For example, a warehouse receipt system may hide the Control Desk Key from the end user. The user signs in to the warehouse system as usual. The system then uses the Control Desk Key behind the scenes to discover and manage the OpenETR environment.

The user sees domain concepts:

- warehouse operator;
- facility;
- issuing Commitment Profile;
- Acting Profile;
- depositor;
- holder;
- secured party;
- receipt state.

The user does not need to see:

- root `nsec` material;
- relay bootstrap records;
- encrypted signer storage;
- low-level Nostr event construction.

The host application may expose Commitment Profiles, contacts, references, and receipt actions while hiding key custody and relay mechanics.

This does not change the cryptographic model. Commitment Profile keys still sign operational events, and relying parties still verify signed event data. The host app improves the user experience by managing key custody and presenting only meaningful domain controls.

## No Runtime Dependency On Someone Else's Code

OpenETR's trust anchor is signed event data, not a particular hosted service.

Relays and APIs are useful distribution and integration mechanisms, but a relying party with the signed event set can verify signatures, inspect tags, traverse graph links, and apply policy independently.

This supports:

- public relays;
- private relays;
- local relays;
- local event stores;
- third-party services;
- direct protocol-level integration.

## Existing Account Systems

An existing account-based system can hide root keys and bootstrap relays behind its normal login and tenant model.

In that deployment:

- the host application controls the user experience;
- the Control Desk Key / root manages OpenETR Commitment Profile configuration;
- Commitment Profile keys sign operational events;
- verifier policy maps signed evidence to the system's business rules.

The OpenETR boundary should be clear:

| Existing application responsibility | OpenETR responsibility |
| --- | --- |
| User login and account recovery | Signed event construction |
| Product UI and workflow | Artifact identifiers and graph links |
| Document storage | Anchor Event and Evidence Event publication |
| User permissions and roles | Commitment Profile-backed event attribution |
| Business policy and recognition | Verifier inputs and warnings |
| Caches and local indexes | Portable wire-format evidence |

This lets OpenETR provide portable evidence underneath the application rather
than acting as a competing product surface or owner of consequential state.

## Source Specs

- [System Integration Considerations](https://github.com/trbouma/openetr/blob/main/docs/specs/SYSTEM_INTEGRATION_CONSIDERATIONS.md)
- [Multi-Modality Architecture Note](https://github.com/trbouma/openetr/blob/main/docs/specs/MULTI_MODALITY_ARCHITECTURE_NOTE.md)
- [Relay-Backed Configuration Design Note](https://github.com/trbouma/openetr/blob/main/docs/specs/RELAY_BACKED_CONFIGURATION_DESIGN_NOTE.md)
- [Root And Profile Identity Model](https://github.com/trbouma/openetr/blob/main/docs/specs/ROOT_AND_PROFILE_IDENTITY_MODEL.md)
