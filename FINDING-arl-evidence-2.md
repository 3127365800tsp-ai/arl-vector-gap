# Finding: `arl-evidence/2` v0.2.0 has no positive `overturned` fixture

**Date:** 2026-12-11
**Subject:** `armanalabsai/arlcoin.io` — `spec/arl-evidence/v0.2.0/vectors.json`
**Commit examined:** `fa603c37b635c8838e7178292c7f74ea848cb70b`
**File size:** 85,098 bytes
**Method:** download the file, traverse the JSON with `arl_vector_gap.py`
**Independence class:** external, uncompensated, not commissioned by the project

---

## 1. The claim

The `arl-evidence/2` README defines a result field:

> `overturned`: whether the settlement differs from the committee's decision,
> which only a ruled dispute can cause.

So a correct checker must be able to *produce* `overturned: true`.

Across all 13 published vectors:

```
version   : arl-evidence/2
valid     : 2
invalid   : 11
total     : 13

result.outcome distribution
  valid    outcome=completed    1
  valid    outcome=rejected     1

result.overturned distribution
  valid    overturned=false     2
  invalid  overturned=(absent)  11

valid vectors where a checker must PRODUCE overturned=true: 0
```

`"overturned": true` appears **zero times** in the entire file.

## 2. Why it matters

The published set contains two valid bundles and eleven bundles a checker must
refuse. It contains no bundle where a checker must produce a positive overturned
result.

An implementation that mishandles the overturned branch passes every vector in
the set. That branch is where settlement moves against the committee's decision —
the case a hostile reader cares about most, because it is the branch where the
money goes somewhere the voters did not send it.

This is the same argument made in `x402-foundation/x402#4593` about the rejection
branch before `reexec-rejected` landed: a branch with no fixture is
indistinguishable from a branch nobody implemented. Overturned is one branch past
that.

## 3. A related observation — **[inferred, not verified]**

Walking every key in every vector, the only dispute-adjacent name anywhere in the
file is `challenge_window_seconds`, a duration in the policy. The `settlement`
object carries:

```
version, chainId, jobs, evaluator, jobId, job, config,
submitted, votes, decided, finalized, settlement
```

There is no dispute record, no ruling record, no challenge record.

If the *fact* of a ruling lives only in chain events, then a bundle cannot supply
the evidence for its own `overturned` field from the file alone. The README says a
bundle lets anyone check what happened "with only that file and a Base RPC", and
step 1 of the checking procedure lists seven record classes to re-read:
job, configuration, submission, votes, decision, finalization, escrow settlement.
Dispute is not among them.

I have **not** read `verify-bundle`, so I do not know whether the on-chain re-read
covers dispute events. This is stated as a question, not a defect.

## 4. What would close it

Minimum:

1. A valid vector `reexec-overturned`: committee approves, a ruled dispute
   follows, settlement flips to refund, expected
   `{"outcome": "...", "overturned": true}`.
2. An optional dispute record in `settlement`, so the flag can be derived from the
   bundle rather than only from RPC archaeology.
3. `dispute` added to the record classes in step 1 of the README.

## 5. What I did not do

- Did not run `checkEvidence`. I do not have the runtime.
- Did not query a Base RPC.
- Did not read `packages/protocol/src/evidence.ts`.
- Did not read `verify-bundle`.
- Did not test whether the current checker handles the overturned branch
  correctly. I do not know that it does not. I know the published set would not
  reveal it if it did.

## 6. Reproduction

```bash
curl -sO https://raw.githubusercontent.com/armanalabsai/arlcoin.io/fa603c37b635c8838e7178292c7f74ea848cb70b/spec/arl-evidence/v0.2.0/vectors.json
python3 arl_vector_gap.py vectors.json
```

Or run it against the vendored copy in this repository.

## 7. Independence

Produced on my own time by an independent developer. Nobody paid for it, nobody
asked for it, and the project it examines has not reviewed it. Where I inferred
rather than read, the text says so. A review that hides its blind spots is worse
than no review.

This is a coverage observation over a file, not a checker execution, not an RPC
replay, and not a security claim. It does not say any implementation is wrong. It
says the published suite cannot tell a correct implementation from a wrong one on
that branch — and that is a property of the fixtures, not an accusation.

## 8. Related work

Not a new category. Adjacent work exists:

- `judge-protocol` — an ERC-8183 SHALL-rule conformance suite with published pass
  rates.
- `evidence-record-conformance` — states that every known failure class needs at
  least one adversarial vector, and invites counter-examples.

The difference here is narrow: applied to x402 / ERC-8183 verdict branches, with a
stated independence class the reader can audit.
