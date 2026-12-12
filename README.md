# arl-vector-gap

A structural coverage check for a conformance vector set. It answers one
question:

> **Which spec-defined branches does no test vector exercise?**

A passing vector set tells you a correct implementation passes. It does not tell
you a *wrong* implementation fails. Those are different claims, and the gap
between them is where money moves the wrong way.

## What is in here

| File | What it is |
|---|---|
| `arl_vector_gap.py` | The checker. Stdlib only, ~150 lines, no network calls. |
| `FINDING-arl-evidence-2.md` | The finding I produced by running it on a real published set. |
| `vectors.json` | The file I ran it on (vendored, so the run is reproducible). |

## Run it

```bash
python3 arl_vector_gap.py vectors.json
```

No setup, no dependencies, no account. On the vendored file it prints:

```
version   : arl-evidence/2
valid     : 2
invalid   : 11
total     : 13

=== result.overturned distribution ===
  valid    overturned=false     2
  invalid  overturned=(absent)  11

=== coverage gap ===
  valid vectors where a checker must PRODUCE overturned=true: 0
  -> an implementation that mishandles the overturned branch
     still passes every published vector.
```

## The finding, in one paragraph

`arl-evidence/2` defines a result field `overturned`, true when settlement
differs from the committee's decision, "which only a ruled dispute can cause".
Across all 13 published vectors, `"overturned": true` appears **zero times**. It
appears twice as `false`, both in the valid branch. The eleven invalid vectors do
not carry the field at all. So an implementation that handles the overturned
branch incorrectly passes the entire published set - and that branch is the one
where settlement moves against the decision, which is exactly the case a hostile
reader cares about.

A second, narrower observation: walking every key in every vector, the only
dispute-adjacent name is `challenge_window_seconds`, a duration in the policy.
The `settlement` object carries no dispute or ruling record. If the fact of a
ruling lives only in chain events, the bundle cannot supply the evidence for its
own `overturned` flag. That part is marked **[inferred]** in the finding document,
because I did not read the `verify-bundle` implementation.

## What this is not

- **Not a checker execution.** I did not run `checkEvidence`; I do not have that
  runtime. I read a file and counted.
- **Not an RPC replay.** No Base RPC was queried.
- **Not a source review.** I did not read `evidence.ts` or `verify-bundle`.
- **Not a vulnerability claim.** The statement is narrower than that: the
  published suite cannot distinguish a correct implementation from a wrong one on
  that branch. Whether the implementation *is* wrong, I do not know and do not
  say.

I would rather state those limits plainly than have someone discover them later.
A review that hides its blind spots is worse than no review.

## Independence statement

This was produced on my own time by an independent developer. Nobody paid for it
and nobody asked for it. It was not commissioned by the project it examines, and
that project has not reviewed it. Where I could infer rather than read, the
document says so.

## Why it is public

Because a claim nobody can reproduce is gossip. The file is vendored, the script
is one command, and the numbers are what they are.

## Related work

Not a new category, and not presented as one. Adjacent work exists and is cited
in the finding document: `judge-protocol` (an ERC-8183 SHALL-rule suite) and
`evidence-record-conformance`. The difference here is narrow - applied to
x402 / ERC-8183 verdict branches, with an independence class the reader can
audit for themselves.

## License

MIT. Take the script, run it on your own vectors, and tell me what it finds.
