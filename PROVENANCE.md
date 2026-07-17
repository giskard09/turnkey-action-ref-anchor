# Provenance — read this before drawing any conclusion

This document states exactly what is real and what is synthetic in this
worked example. Hard honesty is the point: the artifact is worthless if its
provenance is fuzzy.

## What is real

- `action_ref` is derived exactly per `action-ref-v1`
  ([argentum-core/docs/spec/action-ref.md](https://github.com/giskard09/argentum-core/blob/master/docs/spec/action-ref.md)):
  SHA-256 of the RFC 8785 JCS canonicalization of the four preimage fields
  (`agent_id`, `action_type`, `scope`, `timestamp`). The value in
  `artifacts/manifest.json` was independently cross-checked against
  argentum-core's own reference implementation
  (`plugins/agt_evidence_anchor/action_ref.py`) and matches byte-for-byte.
- The request and result shapes are modeled on `tkhq/turnkey-agent-skills`'s
  own public source, not invented:
  - [`skills/signing-transactions/SKILL.md`](https://github.com/tkhq/turnkey-agent-skills/blob/main/skills/signing-transactions/SKILL.md)
    documents `POST /public/v1/submit/eth_send_transaction` with fields
    `from`, `to`, `caip2`, `sponsor`, `value` (among others).
  - [`skills/signing-transactions/references/evm-examples.md`](https://github.com/tkhq/turnkey-agent-skills/blob/main/skills/signing-transactions/references/evm-examples.md)
    documents the polled completion status (`get_send_transaction_status`)
    and states: `INCLUDED` — "Transaction confirmed on-chain — extract
    `eth.txHash`" — the shape modeled for `result` below.
  - `caip2: "eip155:8453"` (Base) is drawn from the same file's supported
    EVM chains table.
- The on-chain anchor (once `artifacts/anchor.json` exists) is a real
  transaction on Base mainnet; the tx hash and block are independently
  checkable by anyone via `verifier/verify.py`.

## What is synthetic — declared

- **No running agent session, live Turnkey organization, or real signing
  activity was involved.** `agent_id`, `timestamp`, `params`, and `result`
  are all constructed in `scripts/produce.py`, not captured from a live
  `eth_send_transaction` call, a real Turnkey enclave signing operation, or
  any broadcast transaction.
- **`params.from`, `params.to`, and `result.eth.txHash` are
  obviously-synthetic placeholders** — valid-length hex using the
  conventional `dead`/`beef` burn marker to signal at a glance that none of
  them is a real address or transaction hash. Nothing here was broadcast to
  any network.

## What this therefore does and does not show

- **Does show:** the `action_ref` derivation applies unchanged to
  `turnkey-agent-skills`'s own documented `eth_send_transaction` call shape
  — same four fields, same JCS + SHA-256 path used by every other emitter
  in the spec's cross-reference list, and the same envelope pattern already
  anchored for Dapr, SCITT, Robinhood Chain, pay-kit,
  `wdk-mcp-toolkit` (`giskard09/wdk-action-ref-anchor`), and
  `agent-toolkit` (`giskard09/paypal-action-ref-anchor`). It also surfaces
  a distinction different from either companion example: `SKILL.md`'s own
  "Rules" section instructs an agent to "confirm before signing on
  mainnet... wait for explicit confirmation" — but that is a **prompt-level
  instruction to the LLM**, not a structured API call/response with a shape
  to anchor. Turnkey's actual enforcement mechanism is **policy-based**
  (`ACTIVITY_STATUS_CONSENSUS_NEEDED` / `_REJECTED`, configured ahead of
  time in the organization, not a runtime elicitation this worked example
  can model as a discrete artifact) — and
  [`skills/provisioning-agent/SKILL.md`](https://github.com/tkhq/turnkey-agent-skills/blob/main/skills/provisioning-agent/SKILL.md)
  explicitly documents an agent transacting **"without human review"** as a
  supported, intended configuration. There is no `confirmation_digest` in
  this envelope — not because the option doesn't exist (it does, via
  policies), but because "confirm before signing" here is a natural-language
  instruction with no API artifact to independently recompute, which is
  itself the point: a recomputable `action_ref` gives a third party
  something to check regardless of whether the human-review step was
  followed, skipped, or configured away entirely.
- **Does not show:** that `turnkey-agent-skills` or Turnkey has integrated,
  endorsed, or adopted `action_ref`. It is our worked example applying a
  public spec to `turnkey-agent-skills`'s public source. No claim of
  "Turnkey integrated us," no claim of on-chain adoption, no cited quote.
  If someone reads it as adoption, that reading is wrong.
