# MOS Sanctuary connector (Sanctuary-side interface)

**Status:** stub, proposed / pending owner approval (2026-12-04, America/New_York). Not implemented. This document defines what The Sanctuary Network exposes to a Manifestation Operating System (MOS) peer. It is not a claim that a live Sanctuary network endpoint, or a finished MOS connector, already exists.

**Sources used (and not used).** Sanctuary facts come from [CHARTER.md](../CHARTER.md), [DECISIONS.md](../DECISIONS.md), [schemas/provenance.schema.json](../schemas/provenance.schema.json), [schemas/finding-record.schema.json](../schemas/finding-record.schema.json), and the five interface stubs in this directory. MOS facts come from the specs on disk at `/workspace/manifestation-os-specs/` (`01-architecture.md`, `02-folder-structure.txt`, `03-riverpod-state.md`, `04-drift-repository.md`) and from the connector stub as it existed in `/workspace/manifestation-os` when this document was finished (files listed below). Missing details are marked **TBD** or **Assumption**. No capabilities are invented for either system. This document does not modify the MOS tree.

The envelope schema is [schemas/exchange-envelope.schema.json](../schemas/exchange-envelope.schema.json) (its own `schema_version` is `0.1.0`).

This is an Interconnect mapping plus the Exchange / Observe / Verify traffic that mapping is allowed to carry. It does not start Phase Two construction (see [DECISIONS.md](../DECISIONS.md) ADR-0004 and ADR-0012).

---

## What MOS is (facts from the MOS specs only)

MOS is specified as a **local-first** Flutter application using Riverpod and Drift (SQLite), with encrypted local storage and an offline mode. It includes a 72-agent advisory council, a journal, manifestation / goal tracking, a resonance score, an experiment log, and an Integration Gateway whose planned connectors include a Sanctuary connector.

The architecture spec defines a generic peer interface:

```text
interface ExternalNode {
  connect();
  disconnect();
  send(data);
  receive();
}
```

Those four methods are untyped in the spec. The MOS starter now has a Dart port and an in-memory stub (observed, not designed here):

- `lib/features/integrations/connectors/external_node.dart` — `ExternalNode` with `id`, `displayName`, `status` (`NodeStatus`: `disconnected`, `connecting`, `connected`, `error`), `statusChanges`, `connect()`, `disconnect()`, `send(NodeMessage data)`, and `receive()` as `Stream<NodeMessage>`. `NodeMessage` is `Map<String, Object?>`.
- `lib/features/integrations/connectors/stub_node.dart` — in-memory implementation with **no network I/O**. `connect()` sets `connected` immediately (no handshake). `send` appends to an in-process `outbox` and throws `StateError` if not connected. `simulateIncoming` is a test helper. There is a `dispose()` method.
- `lib/features/integrations/connectors/sanctuary_connector.dart` — `SanctuaryConnector extends StubNode` with `id == 'sanctuary'` and display name `Sanctuary Network (stub)`. The file states that no protocol is assumed and no network I/O is performed.
- Riverpod providers in `lib/features/integrations/providers/integration_providers.dart` register `SanctuaryConnector` and `MonstrumConnector` on an `IntegrationGateway`.

No transport, authentication scheme, or exchange-envelope type is implemented in that stub.

The resonance score is specified as a **user-defined internal metric** (an example formula combines journal consistency, goal progress, recommendation compliance, and self-rated alignment) and as **not a scientific measurement**. The MOS architecture also states that the system should not assume supernatural causation, and that council agents produce observations, warnings, recommendations, and opportunities for the user.

---

## Hard rules

These are charter constraints applied to this connector. They are not optional features.

1. **Nothing leaves the MOS device without explicit per-item user consent.** There is no blanket “connect means share.” A connected session is not consent to any journal entry, goal, experiment, score, or council output.
2. **Journal entries are private by default.** They are not queued or transmitted unless the user has granted consent for that specific entry and purpose. An attempt to send a journal item without that grant is refused with `journal_private`.
3. **Resonance scores and council outputs are self-reflection data, never diagnostic or ranking signals.** If they are sent at all (only with per-item consent), they must be marked `epistemic_class: speculation_or_interpretation`. Sanctuary must not treat them as empirical measurement, as a Verify source, or as a label, rank, diagnosis, or certification of a person's worth, health, or character (charter constraints 2 and 3). A peer that offers them as evidence is refused with `self_reflection_not_evidence` or `diagnostic_use_forbidden`.
4. **Opt-out and revocation remain available at all times**, including after a record was sent. A `delete.request` must propagate to every copy Sanctuary holds (see below).
5. **No Seer paywalls.** Connect, Observe, Verify, Exchange, and the return of findings must not be gated on payment, a paid MOS tier, a subscription, or a book purchase (charter constraint 9). Promotional spots, if any appear in a MOS surface, follow [docs/PROMOTION_POLICY.md](../docs/PROMOTION_POLICY.md) and must not be injected into envelopes, finding records, or experiment outputs. A peer that requires payment for core access is refused with `seer_paywall_forbidden`.
6. **Required fields travel with every finding:** `epistemic_class`, `verdict`, `contradictions`, `gaps`, `remaining_uncertainty`, `minority_views`, `consent`, and environmental accounting. They must not be stripped to make a payload “cleaner” ([exchange.md](exchange.md)).
7. **Spawn is not offered** on this connector. Spawn remains out of scope for the 90-day Phase One experiment ([spawn.md](spawn.md), [FUTURE.md](../FUTURE.md)).

---

## How `ExternalNode` maps onto Observe, Exchange, Verify, Spawn, and Interconnect

Sanctuary does not add a sixth protocol. MOS `connect` / `disconnect` / `send` / `receive` are a local facade over the five existing interfaces.

| MOS method | Sanctuary interface | What it does |
|---|---|---|
| `connect()` | **Interconnect** (handshake and capability negotiation) | Opens a transport (**TBD**), sends `handshake.request`, waits for `handshake.response`, and records a `session_id` if the peers are compatible. No Observe, Verify, or Exchange of personal items happens here. Success does not grant consent to any item. |
| `disconnect()` | **Interconnect** (session teardown) | Sends `disconnect.notice` if the transport is up, then closes it. Queued but unsent envelopes stay on the MOS device. Previously accepted records are **not** deleted and consent is **not** withdrawn; those need `delete.request` or `consent.revoke`. |
| `send(data)` | Dispatched by envelope `type` (table below) | `data` must be a schema-valid exchange envelope. The Sanctuary peer accepts, refuses, or errors; it does not silently drop consent, uncertainty, or epistemic class. |
| `receive()` | **Exchange** (and Interconnect for session messages) | Delivers inbound envelopes: handshake responses, findings, refusals, delete acks, errors. The MOS stub already types `receive()` as `Stream<NodeMessage>`. This interface proposes that each `NodeMessage` be a schema-valid exchange envelope. |

`send` / `receive` dispatch:

| Envelope `type` | Interface | Notes |
|---|---|---|
| `handshake.request`, `handshake.response`, `capability.update`, `disconnect.notice` | Interconnect | Capability and session only. |
| `observe.request`, `observe.result`, `observe.refusal` | Observe, then Exchange to move the provenance record | Observe records sources and custody; it does not issue a verdict. |
| `verify.request`, `verify.result`, `verify.refusal` | Verify (Observe first if sources are not yet recorded) | Output is a finding record plus linked provenance. |
| `exchange.push`, `exchange.ack`, `exchange.refusal` | Exchange | Findings and provenance moving between the peers. Withdrawn records are not forwarded. |
| `consent.grant`, `consent.revoke`, `delete.request`, `delete.ack`, `delete.failed` | Exchange (governance at the point of transfer) | Revocation and deletion are honored before any further copy is made. |
| `error` | (any) | Structured failure for the referenced envelope. |
| anything implying Spawn | — | Answer `error` / `spawn_not_supported`. Do not create a child swarm. |

---

## Message envelope

Every message is an object valid against [schemas/exchange-envelope.schema.json](../schemas/exchange-envelope.schema.json). Required fields:

| Field | Role |
|---|---|
| `id` | Stable envelope id (URI or UUID). Retries must reuse the same id; receivers are idempotent on it. |
| `type` | One of the closed message types in the schema. |
| `schema_version` | Envelope schema version; `0.1.0` in this draft (`const`). Nested finding and provenance records keep their own `schema_version` (`0.1.0` today). |
| `sender_system`, `recipient_system` | `manifestation-os` or `sanctuary-network` for this mapping (`truth-beacon` is reserved for a later, still unapproved mapping). |
| `provenance` | Compact custody: at least `sender` (agent id and type). Optional `provenance_id`, `finding_id`, `epistemic_class`, and an embedded full provenance `record`. `epistemic_class` is required when the payload is a claim, finding, source gloss, resonance snapshot, council output, or other interpretation. |
| `consent_scope` | Per-item consent: `human_data_involved`, `consent_status`, `opt_out_available`, `item_type`, `item_id` (when the type is not `none`), and explicit `purposes`. |
| `created_at` | Creation time with an explicit offset. Optional `queued_at`, `sent_at`, and `expires_at` support offline retry. |
| `content_hash` | SHA-256 of the canonical envelope **with `content_hash` omitted**. |
| `environmental_accounting` | Always present; `measured` must be honest. |

**Assumption (hash canonicalization):** use RFC 8785 JSON Canonicalization Scheme (JCS) over UTF-8, and set `content_hash.canonicalization` to `rfc8785-jcs`. If a later ADR picks a different method, the field records it. A hash match means the bytes are unchanged, not that a claim is true (same disclaimer as Truth Beacon fingerprints and [observe.md](observe.md)).

`payload` is type-specific (see below). `session_id` is null on `handshake.request` and should be present on later messages in that session. `in_reply_to` points at the envelope being answered.

### Payload shapes (normative enough to implement, still a stub)

These objects live in `payload`. They are not separately versioned schemas yet (**TBD** if they should be split out).

**`handshake.request`** (MOS → Sanctuary)

- `offered_envelope_versions` — array of strings; must include `0.1.0` to use this draft.
- `offered_finding_schema_versions`, `offered_provenance_schema_versions` — arrays of strings.
- `offered_types` — subset of the message-type enum the sender can produce or consume.
- `offered_interfaces` — subset of `observe`, `exchange`, `verify`, `interconnect`. Must not claim `spawn` in this version.
- `offline_queue` — boolean; MOS is specified as local-first, so this should be `true` on the MOS side.
- `supports_delete_propagation` — boolean.
- `peer_instance_id` — opaque identifier for this MOS install. **TBD** whether this is a random UUID rotated by the user; it must not be a legal name or email by default.

**`handshake.response`** (Sanctuary → MOS)

- `accepted` — boolean.
- `session_id` — required when `accepted` is true.
- `chosen_envelope_version`, `chosen_finding_schema_version`, `chosen_provenance_schema_version`.
- `accepted_types`, `accepted_interfaces` — the intersection Sanctuary will honor. `spawn` is never accepted here.
- `verify_available` — boolean. **TBD** whether a live Verify path exists at any given date; if false, `verify.request` must be refused rather than queued forever.
- `reason` — required when `accepted` is false (and an `error` envelope may be used instead).

**`observe.request`**

- A source locator (`uri`, local identifier, or human-provided document reference) and, if bytes are attached, a SHA-256 of those bytes.
- Must not include journal body text unless `consent_scope.item_type` is `journal_entry` and `consent_status` is `informed_consent_recorded`.

**`observe.result`**

- A provenance record valid against `provenance.schema.json` (or a `provenance_id` if the record was already transferred).

**`verify.request`**

- `claim_text` (required).
- Optional source locators or `provenance_id` values. If sources have not been observed, Sanctuary runs Observe first and records that (see [verify.md](verify.md)).
- Optional requested `tier` (`intake`, `single_model`, `majority_vote`, `cross_checked`). Sanctuary may assign a lower tier; it must not silently upgrade stakes.
- Must not include a resonance score or council output as a cited source.

**`verify.result` / `exchange.push` of a finding**

- A finding record valid against `finding-record.schema.json`, including verdict status, tier, `contradictions`, `gaps`, `remaining_uncertainty`, `minority_views`, `consent`, and `epistemic_class`, plus the linked provenance record or `provenance_id`.

**`consent.grant` / `consent.revoke`**

- The `consent_scope` on the envelope is authoritative. Payload may repeat `item_id`, `item_type`, and purposes for clarity.

**`delete.request`**

- `item_ids` — array of one or more item identifiers previously sent, or a session-level flag `delete_all_from_peer` (**Assumption:** supported, so a full opt-out has a single message).
- `reason` — optional; must not be required for the delete to proceed.

**`delete.ack`**

- `deleted` — item ids whose copies Sanctuary removed.
- `tombstoned` — item ids that could not be fully erased (for example already cited in a published experiment export). A tombstone must stop further use and further Exchange. This split is a **proposed** behavior; how published RQ1 exports interact with later deletion is **TBD**.
- `not_found` — ids Sanctuary has no record of (still a success for the requester).

Refusals (`*.refusal`) carry a reason aligned with the error codes (consent, license, opt-out, epistemic class, and so on). The refused item is not copied.

---

## Data that may flow

### MOS → Sanctuary (outbound)

Default: **nothing.** A connected session is empty of personal data until the user grants a per-item purpose.

| MOS item (as named in the MOS specs) | Default | May be sent? | Conditions if the user opts in |
|---|---|---|---|
| Journal entry (content, mood, dream log, etc.) | Private | Only with explicit consent for that entry | `item_type: journal_entry`; `informed_consent_recorded`; purposes listed; no silent attach to a claim |
| Manifestation request / goal | Does not leave the device | Only with per-item consent | Same consent rule. The MOS specs do not call goals private-by-default the way this document calls journal entries private; **Assumption:** the same per-item rule still applies, without a special `journal_private` code |
| Experiment log | Does not leave the device | Only with per-item consent | Same rule. Whether an experiment is treated as research participation needing a fuller notice is **TBD** |
| Resonance score | Does not leave the device | Only with per-item consent, and discouraged | Must be `resonance_snapshot` + `speculation_or_interpretation`. Never a Verify source, never a rank or diagnosis |
| Council outputs (observations, warnings, recommendations, opportunities, “synthesized consensus”) | Do not leave the device | Only with per-item consent, and discouraged | Must be `council_output` + `speculation_or_interpretation`. Never a Verify source, never a rank or diagnosis |
| A claim the user types for investigation | Does not leave the device | Only with per-item consent | Becomes `verify.request` / a finding at `tier: intake` until Verify runs |
| A source the user provides for investigation | Does not leave the device | Only with per-item consent | `observe.request`; license or rights recorded when known |

**Proposed retention default (pending owner approval):** if `retain` is not listed in `consent_scope.purposes`, Sanctuary keeps human data only long enough to complete the requested Observe / Verify / delete and return a result, then deletes or tombstones it. Retention is never implied by `connect()` or by a verify purpose alone.

Identifiers sent with an envelope should be opaque item ids, not the user's email or legal name, unless the user has consented to share that identifier as its own item (**Assumption**; identity design is otherwise **TBD**).

### Sanctuary → MOS (inbound)

What Sanctuary returns is a finding and its provenance, not a judgment of the person:

- Finding records with `verdict.status` in `{not_started, in_progress, supports, refutes, not_enough_info, contested, error}`, the verification `tier`, `remaining_uncertainty` (required even when the status is `supports` or `refutes`), `contradictions`, `gaps`, and `minority_views`.
- Linked provenance (sources, hashes, custody, verifier identity, environmental accounting).
- Refusals, delete acknowledgements, handshake results, and errors.

Sanctuary must not send a diagnosis, a rank, or a “worthiness” score. Truth Beacon local labels (`unresolved` / `probable` / `certain`) are not Verify outputs and must not be written as experiment verdicts ([verify.md](verify.md), [interconnect.md](interconnect.md)). MOS should display uncertainty and minority views rather than collapse a finding into a single badge.

Book-promotion links are not part of this interface.

---

## Handshake, capabilities, and versioning

1. MOS `connect()` opens the transport (**TBD**) and sends `handshake.request`.
2. Sanctuary compares offered schema versions and types with what it supports. At envelope `0.1.0`, the finding and provenance schemas are also `0.1.0` and use `const` versions, so the only compatible choice is an exact match. A later revision will need an explicit compatibility policy (**TBD**).
3. If compatible, Sanctuary returns `handshake.response` with `accepted: true`, a new `session_id`, the chosen versions, and the accepted type/interface lists. `verify_available` tells MOS whether `verify.request` will be processed now.
4. If incompatible, Sanctuary returns `accepted: false` or an `error` with `unsupported_version` / `schema_mismatch` and does not issue a session. MOS remains disconnected.
5. Either peer may send `capability.update` later (for example Verify becoming available). **Assumption:** a type that was not accepted at handshake is still refused until both peers advertise it.
6. `disconnect.notice` ends the session. A later `connect()` starts a new handshake and a new `session_id`. **TBD:** whether queued items stay bound to the old session id or are rewritten. **Assumption:** the envelope `id` stays stable and `session_id` is updated when the item is finally sent.

There is no automatic upgrade of payloads across breaking schema versions.

---

## Errors

Errors use envelope `type: error` and the `error` object (`code`, `message`, `retryable`, optional `related_envelope_id` and `details`). Closed codes in this draft:

| Code | Typical use | Retryable? |
|---|---|---|
| `schema_mismatch` | Envelope or nested record fails schema validation | no |
| `unsupported_version` | No chosen schema version in common | no |
| `unsupported_message_type` | Type not in the closed set, or not accepted at handshake | no |
| `spawn_not_supported` | Any spawn attempt | no |
| `consent_missing` | Human data without `informed_consent_recorded` | no (until a grant exists) |
| `consent_withdrawn` | Item opted out or withdrawn | no |
| `journal_private` | Journal entry sent without a per-item grant | no |
| `epistemic_class_required` | Claim, finding, or self-reflection missing the hard field | no |
| `self_reflection_not_evidence` | Resonance or council output offered as a Verify source | no |
| `diagnostic_use_forbidden` | Peer asks Sanctuary to rank, diagnose, or certify a person | no |
| `seer_paywall_forbidden` | Peer requires payment for core access | no |
| `not_connected` | `send` before a successful handshake | yes, after `connect` |
| `transport_unavailable` | Local timeout or network failure | yes |
| `payload_invalid` | Type-specific payload missing required fields | no |
| `delete_incomplete` | Some copies could only be tombstoned | no (the ack/tombstone is the result) |
| `internal_error` | Unexpected failure | maybe; the sender sets `retryable` honestly |

Error `message` text must not echo journal content or other private MOS data that was not consented for this exchange.

---

## Offline and local-first behavior

MOS is specified as local-first (SQLite, encrypted storage, offline mode). Sanctuary honors that:

- Journaling, council use, resonance calculation, and experiment logging on the device must not depend on a live Sanctuary session.
- When Sanctuary is unreachable, MOS `send` **Assumption:** enqueues the envelope locally (`queued_at` set, durable storage) and `connect` / flush retries it later.
- Delivery is **at-least-once**. The envelope `id` is the idempotency key. **TBD:** maximum attempts and backoff schedule. **Assumption:** exponential backoff with a cap; consent-revocation and `delete.request` are not dropped to make room for other traffic and should be sent first when a connection returns.
- `expires_at` may drop a stale non-delete, non-revoke envelope. It must not be used to silently expire a delete or revocation.
- `disconnect()` does not flush-and-fail the queue; items wait.
- Sanctuary should not treat a retry as a new consent grant or a new finding.

Transport, authentication, and pairing are **TBD**. **Assumption:** pairing is owner-controlled (a device the user already has), not a public open inbox for personal MOS data. Encryption in transit is **TBD**; MOS specs require encrypted *local* storage only.

---

## Opt-out, revocation, and delete propagation

Charter constraint 4: participants control what they share and when they step back, including withdrawal after the fact where records allow it.

1. The user may refuse consent (item never leaves the device).
2. The user may send `consent.revoke` for an item or purpose already granted. Sanctuary stops new uses immediately and will `exchange.refusal` / `consent_withdrawn` any later request for that item.
3. The user may send `delete.request` for specific `item_ids` or for all data received from that peer. Sanctuary must: stop processing; not forward the data (Exchange withdrawal); delete local copies it fully controls; return `delete.ack` listing `deleted`, `tombstoned`, and `not_found`.
4. If Sanctuary had already Exchanged a copy to a further peer, it does not forward it again and it should propagate a delete or withdrawal to that peer when a path exists. **TBD:** there is no implemented multi-peer network today, so propagation beyond this pair is a rule for future interconnects.
5. Opt-out remains available even while offline: MOS records the revoke/delete locally and sends it on the next successful `connect()`.
6. Disconnect alone is not deletion.

---

## Environmental accounting

Charter constraint 7. Every envelope includes `environmental_accounting` with the same fields as the provenance schema: required `method` and `measured`; optional energy (kWh), CO2e (kg), duration, hardware, method version, and notes. Figures are estimates unless the method statement says otherwise.

- Handshake, consent, and delete messages may use `measured: false` and `method: unmeasured` when no meter ran. That is not a claim of zero cost.
- `verify.result` and `observe.result` should, when a run actually happened, carry run-level figures on the nested provenance record as well. Envelope-level figures may be a subset or a pointer in `notes`.
- MOS-side local work (council generation, resonance calculation) is unmeasured unless MOS later records a method; if such a snapshot is consented for sending, do not invent numbers.

---

## Dart-friendly type sketch (for the existing stub to match)

The MOS stub already defines `ExternalNode`, `NodeStatus`, and `NodeMessage` at `lib/features/integrations/connectors/external_node.dart`. **Do not replace that contract.** The sketch below is the envelope model `NodeMessage` maps should conform to, plus the extra checks `SanctuaryConnector` should add on top of `StubNode`. Types can be generated with `freezed` / `json_serializable` (already in the MOS `pubspec.yaml`).

Observed stub contract (abridged, for alignment):

```dart
enum NodeStatus { disconnected, connecting, connected, error }

typedef NodeMessage = Map<String, Object?>;

abstract interface class ExternalNode {
  String get id;
  String get displayName;
  NodeStatus get status;
  Stream<NodeStatus> get statusChanges;

  Future<void> connect();
  Future<void> disconnect();
  Future<void> send(NodeMessage data);
  Stream<NodeMessage> receive();
}
```

Proposed envelope types (`NodeMessage` should encode `ExchangeEnvelope.toJson()`):

```dart
enum MessageType {
  handshakeRequest,
  handshakeResponse,
  capabilityUpdate,
  disconnectNotice,
  observeRequest,
  observeResult,
  observeRefusal,
  verifyRequest,
  verifyResult,
  verifyRefusal,
  exchangePush,
  exchangeAck,
  exchangeRefusal,
  consentGrant,
  consentRevoke,
  deleteRequest,
  deleteAck,
  deleteFailed,
  error,
}

enum SystemName { manifestationOs, sanctuaryNetwork, truthBeacon }

enum EpistemicClass { empiricalMeasurement, speculationOrInterpretation }

enum ItemType {
  none,
  journalEntry,
  manifestationRequest,
  experiment,
  resonanceSnapshot,
  councilOutput,
  claim,
  source,
  finding,
  deleteTarget,
}

enum ConsentStatus {
  notApplicable,
  informedConsentRecorded,
  pending,
  optedOut,
  withdrawn,
}

enum Purpose {
  session,
  observe,
  verify,
  exchange,
  retain,
  delete,
  capabilityNegotiation,
}

class ContentHash {
  const ContentHash({
    required this.value,
    this.algorithm = 'sha-256',
    this.canonicalization,
  });

  final String algorithm;
  final String value; // 64 hex chars
  final String? canonicalization;
}

class ConsentScope {
  const ConsentScope({
    required this.humanDataInvolved,
    required this.consentStatus,
    required this.optOutAvailable,
    required this.itemType,
    required this.purposes,
    this.itemId,
    this.grantedAt,
    this.optedOutOrWithdrawnAt,
    this.expiresAt,
    this.retentionOrDeletionNote,
  });

  final bool humanDataInvolved;
  final ConsentStatus consentStatus;
  final bool optOutAvailable;
  final ItemType itemType;
  final String? itemId;
  final List<Purpose> purposes;
  final DateTime? grantedAt;
  final DateTime? optedOutOrWithdrawnAt;
  final DateTime? expiresAt;
  final String? retentionOrDeletionNote;
}

class EnvelopeProvenance {
  const EnvelopeProvenance({
    required this.sender,
    this.provenanceId,
    this.findingId,
    this.epistemicClass,
    this.record,
  });

  final AgentRef sender;
  final String? provenanceId;
  final String? findingId;
  final EpistemicClass? epistemicClass;
  final Map<String, dynamic>? record; // full provenance record when present
}

class EnvironmentalAccounting {
  const EnvironmentalAccounting({
    required this.method,
    required this.measured,
    this.methodVersion,
    this.energyKwhEstimate,
    this.co2eKgEstimate,
    this.durationSeconds,
    this.hardwareDescription,
    this.notes,
  });

  final String method;
  final bool measured;
  final String? methodVersion;
  final double? energyKwhEstimate;
  final double? co2eKgEstimate;
  final double? durationSeconds;
  final String? hardwareDescription;
  final String? notes;
}

class ExchangeEnvelope {
  const ExchangeEnvelope({
    required this.id,
    required this.type,
    required this.senderSystem,
    required this.recipientSystem,
    required this.provenance,
    required this.consentScope,
    required this.createdAt,
    required this.contentHash,
    required this.environmentalAccounting,
    this.schemaVersion = '0.1.0',
    this.sessionId,
    this.inReplyTo,
    this.queuedAt,
    this.sentAt,
    this.expiresAt,
    this.payload = const {},
    this.error,
    this.notes,
  });

  final String schemaVersion;
  final String id;
  final MessageType type;
  final SystemName senderSystem;
  final SystemName recipientSystem;
  final String? sessionId;
  final String? inReplyTo;
  final DateTime createdAt;
  final DateTime? queuedAt;
  final DateTime? sentAt;
  final DateTime? expiresAt;
  final EnvelopeProvenance provenance;
  final ConsentScope consentScope;
  final ContentHash contentHash;
  final EnvironmentalAccounting environmentalAccounting;
  final Map<String, dynamic> payload;
  final EnvelopeError? error;
  final String? notes;
}

class EnvelopeError {
  const EnvelopeError({
    required this.code,
    required this.message,
    required this.retryable,
    this.relatedEnvelopeId,
    this.details,
  });

  final String code;
  final String message;
  final bool retryable;
  final String? relatedEnvelopeId;
  final Map<String, dynamic>? details;
}

class AgentRef {
  const AgentRef({
    required this.agentId,
    required this.agentType,
    this.displayName,
  });

  final String agentId;
  final String agentType; // human | software | organization | model
  final String? displayName;
}

class HandshakeResult {
  const HandshakeResult({
    required this.accepted,
    this.sessionId,
    this.chosenEnvelopeVersion,
    this.verifyAvailable,
    this.reason,
  });

  final bool accepted;
  final String? sessionId;
  final String? chosenEnvelopeVersion;
  final bool? verifyAvailable;
  final String? reason;
}
```

Local duties the existing `SanctuaryConnector` still needs (it currently only flips `NodeStatus` and records maps in an in-memory outbox; these are suggestions, not applied here):

- Keep implementing `ExternalNode` (`send(NodeMessage)`, `receive()` as a stream). Encode/decode `ExchangeEnvelope` as the `NodeMessage`.
- In `connect()`, set `NodeStatus.connecting`, send `handshake.request`, wait for `handshake.response`, and move to `connected` only if accepted (or `error` if not). Do not treat a local status flip as a session.
- In `disconnect()`, send `disconnect.notice` when the transport is up, then close. Do not imply deletion or consent withdrawal.
- Validate consent and epistemic class **before** enqueueing: refuse journal items without a per-item grant; mark resonance and council outputs `speculation_or_interpretation`; never attach them as Verify sources.
- Persist the outbox (the stub's in-memory `List<NodeMessage>` is lost on restart) and retry on the next successful handshake, with delete/revoke first.
- Keep the rest of the app usable while `status` is `disconnected`.

---

## Assumptions and TBD

**Assumptions** (proposed defaults, not observed behavior):

- Each MOS `NodeMessage` on this connector is an `ExchangeEnvelope` (the stub currently accepts any `Map<String, Object?>`).
- Delivery is at-least-once, idempotent on envelope `id`.
- Hash canonicalization is RFC 8785 JCS.
- Retention requires an explicit `retain` purpose.
- Goals and experiment logs follow the same per-item consent rule as other MOS data, with journals additionally private-by-default and hard-refused without a grant.
- `delete_all_from_peer` is supported for a full opt-out.
- Pairing is owner-controlled; this is not a public inbox.
- A new `connect()` mints a new `session_id`; queued envelope ids stay stable.

**TBD** (not defined in either spec; not invented here as facts):

- Transport (local socket, HTTPS, WebSocket, file drop, plugin, or event bus — MOS names several, Sanctuary implements none).
- Authentication, pairing UI, and encryption in transit.
- Whether a live Sanctuary Verify peer will exist during the 90-day Phase One experiment or only later.
- Compatibility policy after schema `0.1.0`.
- Retry schedule, maximum queue size, and default `expires_at`.
- How deletion interacts with already-published experiment exports (full erase vs tombstone).
- Propagation to peers beyond this pair (no multi-peer network is implemented).
- Shape of `peer_instance_id` and whether the user can rotate it.
- ~~Whether MOS is itself a Seer-facing Sanctuary surface~~ Resolved 2026-12-06 by the owner: yes. Charter constraint 9 (no Seer paywalls) binds the MOS UI (ADR-0013).
- Whether experiment-log sharing needs a fuller research-participation notice.
- Payload size limits.

---

## Related documents

- [README.md](README.md) — interface stub index
- [observe.md](observe.md), [exchange.md](exchange.md), [verify.md](verify.md), [spawn.md](spawn.md), [interconnect.md](interconnect.md)
- [CHARTER.md](../CHARTER.md)
- [DECISIONS.md](../DECISIONS.md) ADR-0012
- [schemas/exchange-envelope.schema.json](../schemas/exchange-envelope.schema.json)
- [docs/PROMOTION_POLICY.md](../docs/PROMOTION_POLICY.md)
