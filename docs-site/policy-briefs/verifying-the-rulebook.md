# Who says this certificate counts?

In March, a laboratory tests a shipment and issues a certificate. In September,
the laboratory loses its accreditation. In December, a buyer opens the certificate
and checks the accrediting body's website. The laboratory is missing from the list.

Should the buyer accept the March certificate?

Today's list tells the buyer very little about March. And even if the laboratory
was accredited in March, the buyer still needs to know whether its accreditation
covered this particular test and what the September decision means for earlier work.

## Policy Proposition

**People who rely on a record should be able to check the rules behind it.**
When an organization issues a certificate, it can identify the exact edition
of the rules it relied on and the document that gave it authority. When a buyer
accepts or declines that certificate, the buyer can keep a separate record of
the rules and evidence behind that decision.

## What travels with the certificate?

[![A signed statement binds a hash-identified artifact to a signing key. Linked statements form an Evidence Graph. A rulebook determines Consequential State, which a relying party can recognize for its purpose.](../docs/images/openetr-universal-binding.svg)](../docs/images/openetr-universal-binding.svg)

Think of a link to a handbook. Six months later, the same link may open a
revised edition. A digital fingerprint lets someone check whether a saved copy
matches the edition the laboratory cited, wherever they obtained the copy.

OpenETR calls that fingerprint a **Hash-Based Identifier**. A second identifier,
the **Key-Based Identifier**, tells a reader which key to use to check a signature.
The buyer also needs a dependable way to connect the key to the accrediting body
and a reason to recognize that body for this test.

The accrediting body can sign a statement describing the laboratory's scope.
It can later issue a withdrawal that explains which tests and dates are affected.
Those linked statements form an **Evidence Graph**. Applying a rulebook to the
available evidence gives a result that OpenETR calls **Consequential State**.

## Same certificate, different decisions

Suppose the accrediting body says the laboratory stopped offering the test in
September and earlier work remains in good standing. A buyer whose rules allow
historical results could accept the March certificate. Another buyer may require
a test performed within the last 90 days. That buyer needs a new test.

Now suppose the withdrawal cites faulty equipment dating back to February.
Both buyers have a reason to revisit the March result. Keeping the original
certificate alongside the later finding lets them explain what changed.

This is where **recognition** comes in. Each buyer decides what it can accept
for its purpose, subject to the requirements that apply to it. The laboratory
cannot settle that question simply by choosing which handbook to cite.

## What should organizations keep?

Keep the exact documents, the signed statements about them and the basis for
the decision. A fingerprint helps check a copy. Someone still has to retain
the copy. Where timing matters, keep independent evidence of when the signed
statement was seen. A date typed into a certificate is only a claim.

A practical first test is to ask a second organization to reconstruct the
March decision after the handbook has changed. Then give it the September
withdrawal and ask what it would do today. A good system can explain both
answers and identify any missing evidence.

**The rules are outside the protocol. The evidence of the rules need not be.**

## Further reading

The paper [Verifiable Data Space](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7777199)
proposes a way for credentials to identify the precise governance arrangements
their issuers relied on. The laboratory example illustrates how that idea could
apply to OpenETR.

The [design note](../docs/specs/OPENETR_GOVERNING_DOCUMENTS_DESIGN_NOTE.md)
explores the proposal, its limits and a practical test for integrators.
See also the [recognition boundary](../openetr/recognition.md).

What if the buyer belongs to a different ecosystem? [Gaia-X and OpenETR](gaia-x-and-openetr.md)
explores which evidence can travel with the certificate.
