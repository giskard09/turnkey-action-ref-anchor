#!/usr/bin/env python3
"""
Produces an action_ref for a synthetic `eth_send_transaction` call against
Turnkey's public API (as documented in tkhq/turnkey-agent-skills, the
skill an AI agent uses to sign/broadcast via Turnkey's enclave-backed
wallets), following action-ref-v1 (argentum-core, JCS RFC 8785 +
SHA-256) byte-for-byte, and emits the artifacts needed to anchor +
independently verify it.

PROVENANCE: this is NOT captured from a running agent session or a live
Turnkey organization. The request/response shapes are modeled on
tkhq/turnkey-agent-skills' own public source
(skills/signing-transactions/SKILL.md + references/evm-examples.md): the
`POST /public/v1/submit/eth_send_transaction` request (from, to, caip2,
sponsor, value) and the polled result shape
(get_send_transaction_status -> status: "INCLUDED", extract eth.txHash).
No claim that Turnkey or turnkey-agent-skills emits action_ref today, and
no claim of integration, adoption, or endorsement by Turnkey.
"""
import hashlib
import json
import os
import sys

OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else "artifacts"
os.makedirs(OUT_DIR, exist_ok=True)


def jcs(obj):
    return json.dumps(obj, separators=(",", ":"), sort_keys=True, ensure_ascii=False)


def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


# --- 1. The four required action-ref-v1 preimage fields --------------------
# Per argentum-core/docs/spec/action-ref.md: only these four fields enter the
# hash. action_type mirrors the API's own submit-activity name
# ('eth_send_transaction', SKILL.md: "POST /public/v1/submit/
# eth_send_transaction"); scope carries the chain (CAIP-2 eip155:8453,
# Base — same convention SKILL.md itself uses for chain identification),
# terminal executing agent is this worked example's synthetic identity.
timestamp = "2026-07-17T22:00:00.000Z"
preimage = {
    "agent_id": "worked-example.turnkey-action-ref-anchor",
    "action_type": "turnkey.api.eth_send_transaction",
    "scope": "turnkey:api:submit:eth_send_transaction:caip2:eip155:8453",
    "timestamp": timestamp,
}
jcs_payload = jcs(preimage)
action_ref = sha256_hex(jcs_payload)

# --- 2. Additive envelope fields — turnkey-agent-skills-specific context ---
# These do NOT enter the action_ref hash (per action-ref-v1: only the 4
# preimage fields are hashed). They travel alongside as declared context a
# downstream verifier can check independently:
#   params  — the eth_send_transaction request's own declared fields
#             (from, to, caip2, sponsor, value — SKILL.md's EVM request
#             parameters table).
#   result  — modeled on the documented poll response for a completed send
#             (get_send_transaction_status -> status "INCLUDED", "extract
#             eth.txHash", references/evm-examples.md) — the only artifact
#             the API itself returns after broadcast, and it lives only in
#             the API response and whatever the host application's own
#             logs retain.
#
# UNLIKE wdk-mcp-toolkit (giskard09/wdk-action-ref-anchor), which has a
# code-enforced pre-execution confirmation step (MCP elicitation), and LIKE
# @paypal/agent-toolkit (giskard09/paypal-action-ref-anchor), which has
# none — turnkey-agent-skills sits in between: SKILL.md's own "Rules"
# section says "Confirm before signing on mainnet... Wait for explicit
# confirmation," but that is a natural-language instruction to the LLM
# reading the skill file, not a structured API call/response with a
# shape to anchor. The actual enforcement mechanism Turnkey ships is
# policy-based (ACTIVITY_STATUS_CONSENSUS_NEEDED / _REJECTED, configured
# ahead of time in the organization, not a runtime elicitation this
# worked example can model as a discrete artifact) — and
# skills/provisioning-agent/SKILL.md explicitly documents the case of an
# agent transacting "without human review" as a supported, intended
# configuration. There is therefore no `confirmation_digest` in this
# envelope: not because the option doesn't exist (it does, via policies),
# but because "confirm before signing" here is a prompt-level instruction
# with no API artifact to independently recompute — which is itself the
# point about why a recomputable action_ref matters alongside it.
#
# Addresses and the tx hash below are OBVIOUSLY-SYNTHETIC placeholders —
# valid-length hex using the conventional "dead"/"beef" burn marker — not
# real Ethereum values. No live Turnkey organization, no live signing
# activity, no broadcast transaction.
params = {
    "endpoint": "POST /public/v1/submit/eth_send_transaction",
    "from": "0x000000000000000000000000000000dEaDbEEF",
    "to": "0x00000000000000000000000000000000BEEFEE",
    "caip2": "eip155:8453",
    "sponsor": True,
    "value": "1000000000000000",
}
params_digest = sha256_hex(jcs(params))

# Result — mirrors the documented poll response for a completed send
# (references/evm-examples.md: status "INCLUDED" -> "extract eth.txHash").
result = {
    "status": "INCLUDED",
    "eth": {"txHash": "0x" + "0" * 56 + "dEaDbEEF"},
}
result_digest = sha256_hex(jcs(result))

envelope = {
    "packet_version": "1.0",
    "action_ref": action_ref,
    "hash_algo": "sha256",
    "preimage_format": "jcs-rfc8785-v1",
    "preimage": preimage,
    "capability": "api.eth_send_transaction",
    "params_digest": params_digest,
    "result_digest": result_digest,
    "generated_at_utc": timestamp,
}

manifest = {
    "fixture_id": "turnkey-eth-send-transaction-worked-example",
    "spec": "action-ref-v1 (argentum-core, docs/spec/action-ref.md)",
    "preimage": preimage,
    "jcs_payload": jcs_payload,
    "action_ref": action_ref,
    "anchor_ref_bytes32": "0x" + action_ref,
    "anchor_registry": "0x49fEcA52bC634a9Ab773226D16619deC547794aa",
    "anchor_chain": "Base mainnet (chainId 8453)",
    "envelope": envelope,
    "params": params,
    "result": result,
    "provenance": (
        "Synthetic worked example. Request/result shapes modeled on "
        "tkhq/turnkey-agent-skills' own public source "
        "(skills/signing-transactions/SKILL.md + references/"
        "evm-examples.md): POST /public/v1/submit/eth_send_transaction "
        "(from, to, caip2, sponsor, value) and the documented poll "
        "response for a completed send (status: 'INCLUDED', extract "
        "eth.txHash). NOT captured from a running agent session, a live "
        "Turnkey organization, or any broadcast transaction on any "
        "chain. The from/to addresses and eth.txHash are synthetic "
        "placeholders. No claim that Turnkey or turnkey-agent-skills "
        "emits action_ref today, and no claim of integration, adoption, "
        "or endorsement by Turnkey."
    ),
}

with open(os.path.join(OUT_DIR, "manifest.json"), "w") as f:
    json.dump(manifest, f, indent=2, sort_keys=True)
    f.write("\n")

print("=== turnkey-action-ref-anchor : producer ===")
print(f"jcs_payload = {jcs_payload}")
print(f"action_ref  = {action_ref}")
print(f"anchor ref (bytes32) = 0x{action_ref}")
print(f"wrote {OUT_DIR}/manifest.json")
