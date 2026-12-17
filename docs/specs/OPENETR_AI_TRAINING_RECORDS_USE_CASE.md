# Verifiable accountability for AI training records

*Use case for review | 17 December 2026*

A publisher corrects a maintenance manual and asks a model developer a
seemingly simple question: **Which edition did you use to train the model
we have today?**

The developer's catalogue shows the corrected edition. The training run
finished three months ago. The file name and download address have never
changed. Neither tells the publisher which bytes were available to the
training team, which edition the team approved, or what the model received.

This use case follows one document through those decisions. It uses existing
OpenETR records and the draft
[OpenETR Digital Artifact Collections and Membership Proofs 1.0](./OPENETR_DIGITAL_ARTIFACT_COLLECTIONS_AND_MEMBERSHIP_PROOFS_1_0.md).
It proposes no
new event kinds or changes to the Core Record Ruleset.

## Four questions for an independent reviewer

| Question | Evidence to request | What the reviewer can establish |
| --- | --- | --- |
| Which edition is this? | Exact file, Hash-Based Identifier and signed source anchor | Whether the file matches the bytes identified by the signing key |
| Was it in the approved collection? | Merkle inclusion proof and authenticated release manifest | Whether that identifier belonged to the release the curator approved |
| Was this use allowed? | Terms, grants, restrictions and the rulebook applicable at the time | Whether the evidence supports permission for this purpose under that rulebook |
| What did the training run use? | Transformation records, input logs, signed run record and output identifier | How far the evidence traces the source to inputs consumed by a particular run |

Each signature identifies a key. The reviewer separately checks who was
authorized to speak for the publisher, approve the release and attest to
the run. A curator can document receipt of a file even if the publisher
never signed it. In that case the curator can attest to receipt, not claim
the publisher endorsed that edition or authorized training.

## From one manual to a training release

1. **Identify the source.** The curator computes SHA-256 over the exact PDF bytes before extracting text. The resulting Hash-Based Identifier travels with the record even if the file moves. The curator verifies any publisher Anchor Event or anchors its own acquisition record and retains the source, collection date and terms.
2. **Record the decision.** A reviewer assesses whether the edition may be used for the specified training purpose. The reviewer signs a decision that identifies the source digest, applicable grant, rulebook version, restrictions and any expiry. A public download link alone is insufficient.
3. **Freeze the collection.** The curator builds a Merkle tree over the approved source identifiers. A release manifest records the dataset name and version, tree construction, leaf count, root, intended purpose and digests of the rulebook and approval register. The register associates each source with its decision and provenance. Retain the ordered identifiers or equivalent proof material.
4. **Sign the release.** The curator anchors the exact manifest bytes and signs an explicit approval for training under the stated conditions. The approval identifies the manifest digest and anchor ID. Anchoring alone does not express approval.
5. **Trace the run.** The operator records how each source became training inputs and signs a run record linking the release, actual inputs and resulting model checkpoint. The operator anchors the run record so another party can check it later.

The **Evidence Graph** connects these signed records. Under this example's
rulebook the **Consequential State** might be *approved for internal training
in release 7*, then *held for review for future runs*. These are domain
decisions. Core 1.0 does not grant a licence or decide that a model is safe.

## Proving membership without handing over the collection

Suppose release 7 contains four documents, A through D, and the manual is
C. The publisher already has the manual. The curator can return a proof
with just two sibling hashes, the leaf index and the tree size, along with
the authenticated release manifest. The other three documents stay private.

```text
                  Release 7 root
                  /            \
              Hash AB          Hash CD
              /    \           /    \
           Leaf A  Leaf B   Leaf C  Leaf D
                               |
                         Manual digest
```

Use the [collection and proof formats](./OPENETR_DIGITAL_ARTIFACT_COLLECTIONS_AND_MEMBERSHIP_PROOFS_1_0.md#3-manifest-and-proof-formats)
for the release. Put the dataset name, version, purpose, rulebook digest
and approval register digest in the manifest's `metadata` object. A through
D denote positions after sorting by digest. The proof also identifies
the manual and the exact manifest. Keep separate provenance and permission records when
identical bytes arrive from multiple sources. This tree records membership,
not sampling frequency or training order.

For C at zero-based index 2 in a tree of size 4, the proof supplies
`Leaf D` and `Hash AB`, in that order. With H denoting SHA-256, || denoting
byte concatenation and each prefix a single byte, the reviewer computes:

```text
Leaf C         = H(0x00 || H(manual bytes))
Hash CD        = H(0x01 || Leaf C || Leaf D)
Candidate root = H(0x01 || Hash AB || Hash CD)
```

Check the curator's signature and authority, the manifest digest, release
identity, construction and tree size. Verify the proof at the claimed
index against the root in that manifest. A root supplied only by the proof
sender gives no independent basis for accepting the release.

**The document digest identifies one artifact. The Merkle root commits to
the collection. The manifest digest identifies the release declaration.**
In the OpenETR Nostr binding, the manifest Anchor Event's `o` tag contains
the digest of the manifest bytes, not the Merkle root. Two releases can
share a root yet have different permitted purposes.

A failed proof does not establish absence. A valid proof does not establish
that the collection lists every source actually used. Restrict access to
proofs and identifiers where sensitive documents could be guessed and
checked against them.

## Following the manual into the model

The PDF may never reach the training process. A pipeline may extract text,
remove personal information, discard duplicate passages and split the
remainder into chunks. Preserve a mapping from each source digest to the
derived chunk identifiers, transformation settings and input shards.
Identify the prepared inputs separately from the approved source collection.

For each run, retain the run ID, starting checkpoint, manifest digest,
prepared input identifiers, training configuration, evidence of batches
actually consumed and output checkpoint digest. Bind the logs to the signed
run record. Distinguish training from evaluation and retrieval. A file
included only in an evaluation set should not be reported as training input.

For example, the curator proves that C belonged to release 7. The extraction
log shows that the pipeline rejected every page of C. If the run records
corroborate that result, the reviewer can explain why **approved** did not
mean **used**. If the logs are missing, report *membership verified; use
undetermined*. A signed log attributes a claim to its signer. Independent
monitoring or audit may be needed to establish confidence in its accuracy.
Even a verified input trace does not measure influence on a model's answers.

## When the publisher corrects the manual

The corrected PDF receives a new identifier. Preserve the earlier anchor
and record the publisher's notice and the link to the replacement. The
curator identifies affected releases, follows the run records to checkpoints
and records the disposition for each. The rulebook determines whether to
pause new runs, restrict deployment or require further review.

For release 8, verify the new edition's permissions and create a new manifest
and proof. Preserve the history of release 7 subject to retention obligations.
Removing a source from a later release does not remove its influence from
an earlier model. A claim of remediation requires its own evidence.

## A practical acceptance test

Give a second team the original manual, the proof, the signed release and
run records, and authorized access to the relevant supporting evidence.
Disconnect the curator's catalogue. Ask the team to reproduce the finding.

- Substitute the corrected PDF under the old filename. The original membership check must fail.
- Substitute an unapproved manifest with a matching root. The release approval check must fail.
- Remove the consumption logs. The team must still be able to verify membership without asserting use.
- Present a later withdrawal. The team must distinguish the decision made at training time from the decision about future use.

The test succeeds when the reviewer can explain what was established,
who took responsibility, which rules applied and where the evidence ends.

## Related OpenETR documents

- [Core Record Ruleset 1.0](./OPENETR_CORE_RECORD_RULESET_1_0.md)
- [Nostr wire format](./OPENETR_NOSTR_WIRE_FORMAT_SPEC.md)
- [Governing documents](./OPENETR_GOVERNING_DOCUMENTS_DESIGN_NOTE.md)
- [Evidence retention and deletion](./OPENETR_EVIDENCE_RETENTION_AND_DELETION_DESIGN_NOTE.md)
