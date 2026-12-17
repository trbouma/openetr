# OpenETR and the case for verifiable accountability

*Executive brief | 16 December 2026*

A warehouse operator issues a receipt for 500 tonnes of grain. A week later,
the operator corrects the quantity to 450 tonnes. Five years later, the
warehouse has changed software providers and the original portal is gone.
An auditor asks what the operator first reported, when the correction became
known and which figure a lender relied on.

A database showing 450 tonnes answers none of those questions on its own.

**OpenETR is building a common substrate for verifiable accountability.**
It gives independent organizations a common way to preserve a signed statement
about an exact digital record, connect it to subsequent evidence and explain
the decisions that followed. The ambition is for the evidence to outlive the
system that produced it.

## What can we establish with certainty?

OpenETR begins with a precise commitment. The warehouse signs a statement
that identifies the original receipt by a cryptographic fingerprint of its
exact bytes. OpenETR calls this first signed statement an **Anchor Event**.

Given the receipt, the signed statement and the public key, an auditor can
repeat two checks independently. Does this copy match the fingerprint in
the statement? Does the signature verify under this key? Neither check
requires the warehouse's old software or a live response from its provider.

That is the strongest defensible meaning of **proof of establishment**.
The checks give a definite, reproducible answer about the binding between
the file, the statement and the key, subject to the security of the
cryptography. Absolute certainty about the surrounding events would go
further than the evidence supports. A valid signature alone cannot tell the
auditor how much grain was in the warehouse.

## The universal binding

[![A hash identifies the artifact and a public key verifies the signed statement. Linked statements form an Evidence Graph. Applying a rulebook derives Consequential State. The relying party decides what to accept.](../docs/images/openetr-universal-binding.svg)](../docs/images/openetr-universal-binding.svg)

The **Hash-Based Identifier** answers which artifact. The **Key-Based
Identifier** answers which signing key. The same mechanism works for a
warehouse receipt, a laboratory certificate or the governing document that
authorizes someone to issue either one.

When the warehouse corrects the quantity, the revised receipt gets its own
fingerprint. The operator can sign a statement linking the correction to the
earlier record. Together, the retained statements form an **Evidence Graph**.
A lender applies its rulebook to determine which quantity it may rely on for
a particular decision. OpenETR calls the result **Consequential State**.

**A correction can change what follows without erasing what came before.**

## Where identity and trust enter

A commitment in this model is an attributable signed statement. Knowing
which key signed it gives the auditor a starting point for establishing
accountability. The next questions require different sources of evidence.

| The auditor asks | Evidence to examine |
| --- | --- |
| Who was responsible for the signing key? | The warehouse's key history, account records and signing logs. |
| Could that person or service issue the receipt? | The delegation and operating rules in force at the relevant time. |
| Did the signed correction exist before the loan decision? | An independent observation of the exact signed correction with adequate time assurance. |
| Did the lender receive and act on it? | The lender's acknowledgement, decision record and the evidence and rulebook it used. |

A witness such as [Spurline](relays-as-accountable-witnesses.md) can sign
a receipt reporting that it observed and verified a particular signed event.
If the auditor accepts the witness and its clock uncertainty places the
observation before the loan decision, that supports a finding that the
correction already existed. The lender's knowledge remains a separate
question. Where timing evidence is insufficient, the auditor should be able
to say so.

The boundary between **keys and commitments** and **identity and trust**
makes the model useful across institutions. A lender and a regulator can
verify the same evidence while applying different standards of authority
and acceptance. Each remains accountable for its own recognition decision.

## Simplicity as a strategy for endurance

Every service that must still be running in five years is a dependency
someone must fund, maintain and eventually replace. For a long-lived record,
a useful design question is how few of those services a future reviewer
will need to reconstruct today's decision.

The warehouse can continue sending receipts through its existing channels.
The lender can preserve the signed evidence in its own archive. A regulator
can run its own verifier. All three can use specialized systems for their
work while sharing a small set of conventions for identifying artifacts,
checking signatures and following evidence links.

This simplicity takes deliberate work. Someone must retain the exact files,
the signed history, the relevant authority records and the versions of the
rules used. Long-term custodians also need a plan to renew cryptographic
evidence while the original protections remain trustworthy. A digest cannot
recover a lost file, and an archive may lack a later correction.

## A decision for leadership

**Make independent verification part of the acceptance test for a new
records system.** Start with one consequential record and one correction.
Give a second team an authorized export, disconnect the originating
application and ask the team to reproduce the original decision.

Can it identify the exact record, check the commitment, establish the
signer's authority and explain what changed? Can it distinguish what the
decision-maker knew then from what a reviewer knows today?

The answers show which dependencies the organization can retire safely
and which evidence it still needs to preserve.

## Further reading

- [AI training records](../docs/specs/OPENETR_AI_TRAINING_RECORDS_USE_CASE.md) shows how a publisher can verify that a particular edition belonged to a training release and trace its use in a model.
- [Universal and Specific Contexts](../docs/specs/OPENETR_UNIVERSAL_AND_SPECIFIC_CONTEXTS_DESIGN_NOTE.md) explains the shared verification model and the limits of witness evidence.
- [Who says this certificate counts?](verifying-the-rulebook.md) explores how to verify the governing documents themselves.
- [Preserving OpenETR Evidence](preserving-openetr-evidence.md) examines retention, corrections and withdrawals.
- [System Integration Considerations](../docs/specs/SYSTEM_INTEGRATION_CONSIDERATIONS.md) describes how to integrate with existing applications.
