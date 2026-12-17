# OpenETR Digital Artifact Collections and Membership Proofs 1.0

**Status:** Draft for review, 17 December 2026

**Profiles:** `openetr:collection:1.0` and `openetr:membership:1.0`

A publisher can commit to a collection once. A reader with one artifact
can check its inclusion without obtaining the other artifacts or contacting
the original publisher. The reader needs the artifact, a Membership Proof,
the exact Collection Manifest and a trusted basis for selecting that manifest.

## 1. Scope and definitions

This specification extends [Core Record Ruleset 1.0](./OPENETR_CORE_RECORD_RULESET_1_0.md)
by defining an artifact format and a portable proof. It changes no Core state
transition. Sections 1 through 6 are normative. SHALL indicates a requirement,
SHOULD a recommendation and MAY an option.

- **Digital Artifact Collection:** a nonempty set of distinct Hash-Based Identifiers for exact byte sequences.
- **Collection Commitment:** the Merkle root calculated over those identifiers under section 2.
- **Collection Manifest:** a Digital Artifact declaring the commitment, construction profile and number of distinct members.
- **Membership Proof:** the information needed to reconstruct the root for one member at a specified position and check it against a particular manifest.

Membership is a relation between an artifact and a collection snapshot.
It does not confer ownership, permission, approval or any other domain effect.

## 2. Building the collection

Use SHA-256 (H) and the tree construction in [RFC 9162, section 2.1.1](https://www.rfc-editor.org/rfc/rfc9162.html#section-2.1.1).
Only the tree and inclusion algorithms are adopted. No transparency log,
append-only history or Certificate Transparency service is required.

1. Compute H over each artifact's exact bytes without normalization. A zero-byte artifact is permitted.
2. Remove duplicate digests. Sort the remaining raw 32-byte values lexicographically in ascending unsigned byte order. Reject an empty set. The count is `size`.
3. Compute the following tree over the sorted sequence D. Prefixes are single bytes and || means byte concatenation. Never hash hexadecimal text in place of a binary digest.

```text
Tree(D):
    n = length(D)
    if n == 1: return H(0x00 || D[0])
    k = largest power of two strictly less than n
    return H(0x01 || Tree(D[0:k]) || Tree(D[k:n]))
```

Slices exclude their upper bound. Do not duplicate the last leaf, pad the
tree or sort pairs of child hashes. For one member the leaf is the root.
Order of submission and repeated copies do not change the commitment.
Where names, multiplicity or relationships matter, commit to artifacts
describing those facts or bind a separate register to the manifest.

## 3. Manifest and proof formats

Both records SHALL be UTF-8 JSON objects without a byte order mark.
Reject duplicate object names, missing required fields, unknown top-level
fields and unsupported profiles. All digest and hash fields SHALL be 64
lowercase hexadecimal characters. Counts and positions SHALL be JSON
integers written as decimal digits without a sign, fraction or exponent.
Require 1 <= `size` <= 9007199254740991 and 0 <= `index` < `size`.

| Manifest field | Value |
| --- | --- |
| `profile` | Literal `openetr:collection:1.0`, fixing the hash, ordering and tree algorithms |
| `size` | Distinct member count |
| `root` | Collection Commitment |
| `metadata` | Optional JSON object for release identity, purpose, policy references or other domain data |

Metadata SHALL NOT change proof semantics. Compute the manifest identifier
over the exact bytes distributed, including whitespace. Do not reserialize
before hashing. Changing metadata can change the manifest identifier while
leaving the root unchanged.

| Proof field | Value |
| --- | --- |
| `profile` | Literal `openetr:membership:1.0` |
| `manifest` | SHA-256 of the exact manifest bytes |
| `member` | SHA-256 of the exact member bytes |
| `index` | Zero-based position in the sorted sequence |
| `size` | Same count as the manifest |
| `path` | Array of sibling hashes from leaf toward root, empty for a singleton |

Generate the path using [RFC 9162, section 2.1.3.1](https://www.rfc-editor.org/rfc/rfc9162.html#section-2.1.3.1).
At each split descend into the half containing the member, then append the
other subtree's root on return. A proof provider SHOULD retain the ordered
identifiers or equivalent tree data. The root alone cannot generate a proof.

## 4. Anchoring and recognition

For an OpenETR-anchored collection the publisher SHALL anchor the manifest
under Core 1.0. In the [Nostr binding](./OPENETR_NOSTR_WIRE_FORMAT_SPEC.md)
the kind 1415 `issue` event's `o` value is **the manifest digest**, never
the Merkle root. Members do not require individual anchors. A proof can
travel separately from the event and does not require a new signature.

A verifier SHALL select the expected issuance independently of the proof
provider's claims, check the event ID, signature and manifest binding, and
evaluate relevant notices under Core. Preserve the anchor ID, publisher key
and Core result separately from the membership result. The applicable
rulebook determines publisher authority, intended use and currency.
Different publishers can anchor the same manifest.

## 5. Verification

1. Validate the formats and bounds. Compare the proof's manifest digest with H of the supplied manifest bytes and require equal sizes.
2. Hash the presented artifact and compare with `member`. If only an identifier is available, compare that independently supplied identifier and label the result **identifier only**. Never report the bytes checked in that case.
3. Starting at the claimed index, reconstruct the candidate root as below, consuming the path from its first element. Decode hashes to bytes before concatenation.
4. Reject missing or unused siblings. Require equality with the manifest root. See [RFC 9162, section 2.1.3.2](https://www.rfc-editor.org/rfc/rfc9162.html#section-2.1.3.2).
5. Report the membership result, member and manifest identifiers, verification basis and any failure reason. Report anchor verification and domain recognition separately. Without a verified anchor, report at most inclusion relative to the supplied manifest.

```text
Rebuild(i, n):
    if n == 1: return H(0x00 || member)
    k = largest power of two strictly less than n
    if i < k:
        left = Rebuild(i, k)
        return H(0x01 || left || next_sibling())
    right = Rebuild(i - k, n - k)
    return H(0x01 || next_sibling() || right)
```

A failed proof does not establish absence. A valid path cannot audit the
ordering, uniqueness or provenance of hidden members, or establish that
the publisher included everything required. Auditing the entire collection
requires independent reconstruction and comparison against the expected set.

## 6. Revisions, nesting and disclosure

A changed collection SHALL have a new manifest and, if anchored, a new
Anchor Event. Recompute proofs for that release. A later notice may affect
reliance without changing historical membership. A verifier SHALL NOT
infer continued membership from a previous release.

A collection MAY include another manifest as an ordinary artifact.
To demonstrate nested inclusion, verify the inner proof and then use
the exact inner manifest bytes as the member in the outer proof. Report
each link separately. This does not make the inner artifact a direct
member of the outer set or transfer the outer publisher's approval to it.

Proofs reveal size, position and sibling hashes. Guessable documents can
be tested against disclosed hashes. Restrict access where necessary.
Do not treat a proof as encryption or evidence of publication time.

## 7. Interoperability example

Use the single ASCII bytes `a`, `b` and `c` as three separate artifacts.
Their digest order is `c`, `b`, `a`. The manifest below is one line with
no trailing newline.

```json
{"profile":"openetr:collection:1.0","size":3,"root":"dd67a4e94fcb4fff954bcb093257364a5b5d0832bda9ffb7a5b6340e45ca647b"}
```

Proof for `a`. Its only sibling is the subtree covering `c` and `b`.

```json
{
  "profile": "openetr:membership:1.0",
  "manifest": "01423a7b39bb1894d38e390e965c6f2cdca59c6f5eb0e93bf5666392082984ab",
  "member": "ca978112ca1bbdcafac231b39a23dc4da786eff8147c4e72b9807785afee48bb",
  "index": 2,
  "size": 3,
  "path": [
    "291208811668f898eaaa99780c66db0f4cfd2e5b36f6c03fdca445fdec208cf0"
  ]
}
```

- Adding a duplicate `a` or reversing input order gives the same root.
- For the singleton `c`, expect an empty path and root `6a3fc11b79f836bda340e75c8906e961b8adf4d6a08a2b992e3f38cd6ff38ebf`.
- Reject the example with artifact `A`, index 1, an extra sibling or a changed manifest under the original proof.

## 8. Applications

A shipment dossier can prove inclusion of an inspection report. An archive
can prove inclusion of a particular edition. A model developer can prove
inclusion of a manual in a training release. Each application defines what
that inclusion means. See [Verifiable accountability for AI training records](./OPENETR_AI_TRAINING_RECORDS_USE_CASE.md).
