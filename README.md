# turnkey-action-ref-anchor

A worked example that derives an **`action_ref`** — a deterministic,
content-addressed identifier for an agent action
([`action-ref-v1`](https://github.com/giskard09/argentum-core/blob/master/docs/spec/action-ref.md)) —
for a synthetic `eth_send_transaction` call against Turnkey's public API
(as documented in [`tkhq/turnkey-agent-skills`](https://github.com/tkhq/turnkey-agent-skills),
the skill an AI agent uses to sign and broadcast through Turnkey's
enclave-backed wallets), and anchors it permissionlessly on-chain, giving
it a property the call does not have on its own: an **externally
verifiable, third-party-checkable record of what was requested and
signed**, independent of the API session or organization's own activity
log.

The timestamp of the anchor is the point. This is not outreach and not a
claim of adoption — it is a worked example, byte-exact against the public
spec and `turnkey-agent-skills`'s own public source
(`skills/signing-transactions/SKILL.md` + `references/evm-examples.md`).

> **Provenance, up front (read `PROVENANCE.md` for the full statement).**
> The `action_ref` here is derived exactly per `action-ref-v1` and
> cross-checked against argentum-core's own reference implementation. The
> request / result shapes are modeled on `turnkey-agent-skills`'s **public
> source** — but it was **NOT produced by a live agent session or a real
> Turnkey organization**: no real `eth_send_transaction` call, no real
> enclave signing operation, no broadcast transaction. All addresses and
> the tx hash are obviously-synthetic placeholders. Nothing here — on-chain
> or in this repo — implies that `turnkey-agent-skills` or Turnkey
> integrated, endorsed, or participated. It is our worked example applying
> a public spec to their public source.

## A third position on the confirmation question

The companion worked examples take two ends of a spectrum:
[`wdk-action-ref-anchor`](https://github.com/giskard09/wdk-action-ref-anchor)
(Tether) has a code-enforced pre-execution confirmation (MCP elicitation)
before broadcasting; [`paypal-action-ref-anchor`](https://github.com/giskard09/paypal-action-ref-anchor)
(PayPal) has none at all. `turnkey-agent-skills` sits in between:
`SKILL.md`'s own "Rules" section says *"Confirm before signing on
mainnet... Wait for explicit confirmation"* — but that's a **prompt-level
instruction to the LLM reading the skill file**, not a structured API
call/response with a shape to anchor. Turnkey's actual enforcement is
**policy-based** — `ACTIVITY_STATUS_CONSENSUS_NEEDED` / `_REJECTED`,
configured in the organization ahead of time — and
[`skills/provisioning-agent/SKILL.md`](https://github.com/tkhq/turnkey-agent-skills/blob/main/skills/provisioning-agent/SKILL.md)
explicitly documents an agent transacting **"without human review"** as a
supported, intended configuration. So this repo's envelope has the same
two fields as the PayPal example (`params_digest` + `result_digest`, no
`confirmation_digest`) — not because confirmation can't exist here, but
because when it does, it's a natural-language instruction with no API
artifact to independently recompute. A recomputable `action_ref` gives a
third party something to check regardless of whether that instruction was
followed, skipped, or configured away entirely via policy.

## The idea

The `eth_send_transaction` request's own documented interface
(`skills/signing-transactions/SKILL.md`) declares fields (`from`, `to`,
`caip2`, `sponsor`, `value`) and, once broadcast and confirmed, the
documented poll response (`references/evm-examples.md`) surfaces
`eth.txHash` — a result that lives only in the API response and whatever
the organization's own activity log retains. `action_ref` closes part of
that gap: a content-addressed identifier any party can recompute from four
declared fields (`agent_id`, `action_type`, `scope`, `timestamp`) — no
trust in the emitting system required. This repo extends that with an
**envelope** carrying `params_digest` (the declared request) and
`result_digest` (the confirmed tx hash) — hashes of the exact context a
verifier would need to confirm what was requested and signed,
independently recomputable from the declared JSON.

```
   Turnkey API `eth_send_transaction` call    public chain (Base)
   ┌───────────────────────────┐            ┌────────────────────────┐
   │ agent_id, action_type,     │  JCS+SHA256│ AnchorRegistry         │
   │ scope, timestamp           │───────────▶│  anchor(bytes32 ref)   │
   │ + params/result digests    │  action_ref│  Anchored(ref,by,time) │
   │   (envelope)                │            └────────────────────────┘
   └───────────────────────────┘             operator-independent
        no external record                   timestamp / finality
```

## Doctrine: spec-agnostic to Turnkey's format

We derive `action_ref` from the four canonical fields only. We do **not**
ask Turnkey or `turnkey-agent-skills` to adopt any anchoring
infrastructure, change their API, or emit any new fields. The integration
lives entirely in how an `eth_send_transaction` call *could* be shaped and
anchored; the skill's documented source is the input, the anchor is the
added property.

## What's here

| Path | What it is |
|------|-----------|
| `scripts/produce.py` | Derives `action_ref` per `action-ref-v1` (JCS RFC 8785 + SHA-256) for a synthetic `eth_send_transaction` call, plus the `params_digest`/`result_digest` envelope. |
| `verifier/verify.py` | Independent (stdlib-only) verifier: recomputes both digests from the declared JSON and confirms the matching `Anchored` event on Base mainnet. |
| `artifacts/` | The canonical instance: `manifest.json` (preimage, digests, envelope) and `anchor.json` (tx/block, once anchored). |
| `scripts/anchor.sh` | The exact `cast` command used to anchor `action_ref`. |
| `PROVENANCE.md` | Exactly what is and isn't real about this artifact. Read it. |

## Reproduce

```bash
# 1. derive action_ref + the envelope digests
python3 scripts/produce.py artifacts

# 2. anchor action_ref on Base mainnet (see scripts/anchor.sh)

# 3. independently verify the derivation and the on-chain anchor
python3 verifier/verify.py
```

## The anchor

- **Registry:** `0x49fEcA52bC634a9Ab773226D16619deC547794aa` (same CREATE2
  address on Base 8453, Arbitrum One 42161, Ink 57073).
- **Function:** `anchor(bytes32 ref)` — permissionless, no owner/roles/funds.
- **Event:** `Anchored(bytes32 indexed ref, address indexed anchoredBy, uint256 timestamp)`.
- The anchored `ref` for this instance and its tx/block are in
  `artifacts/anchor.json`.

## Related worked examples

Same pattern, other formats: [`dapr-history-anchor`](https://github.com/giskard09/dapr-history-anchor)
(Dapr Verifiable Execution), [`scitt-capsule-anchor`](https://github.com/giskard09/scitt-capsule-anchor)
(SCITT Agent Action Capsule), [`r0x-action-ref-anchor`](https://github.com/giskard09/r0x-action-ref-anchor)
(Robinhood Chain / project-r0x), [`pay-kit-action-ref-anchor`](https://github.com/giskard09/pay-kit-action-ref-anchor)
(Solana Foundation pay-kit MPP), [`wdk-action-ref-anchor`](https://github.com/giskard09/wdk-action-ref-anchor)
(Tether WDK MCP toolkit), [`paypal-action-ref-anchor`](https://github.com/giskard09/paypal-action-ref-anchor)
(PayPal agent-toolkit).

## License

MIT.
