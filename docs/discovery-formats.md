# Inventory snapshot formats

[openmsp.discovery.decode](../domains/discovery/read.blood) turns one authenticated feed document into positive observations. The function has no host capabilities. It never connects to a device, changes a baseline, authorizes a source or infers disposal from silence.

## Bind the source first

Follow the [reconciliation guide](inventory.md) to register the profile and map purchased units to positions.

Give each approved profile a tenant, site, stable source ID and revision. Pin its transport endpoint, expected peer identity and allowed post-quantum transport in trusted configuration. Follow the [security policy](../SECURITY.md). Keep redirects disabled. The sender cannot choose these values through the document. At receipt, recheck the authenticated worker, source revision, site status and acquisition time before committing any evidence.

Call `openmsp.discovery.decode(profile,payload)` with the original UTF-8 JSON text. Re-encoding an untrusted object before decoding it can erase duplicate keys. Use the [typed Profile](../domains/discovery/types.blood). `format` is required. `skip_unserialized_logical` defaults to false.

- Limit the document to **262,144 bytes**, including whitespace. Cap the feed body while receiving it. Enforce the outer request limit separately for a command that wraps a document. The [transport](../transport/socket.blood) allows at most 4 MiB including any JSON envelope.
- The decoder permits at most 24 nested containers and 1,024 positions before filtering. A reverse child list has the same limit. A failed decode returns a typed `Problem` and no partial rows.
- Persist the authenticated source, profile revision, observation and receipt times alongside the resulting `Snapshot`. Reconcile the entire result in one authorized transaction. Keep counts and failure reasons visible without logging raw reports.
- Match each `source_key` **within the bound source and site**. It identifies a position. A different serial at the same position is replacement evidence for review. Enroll only feeds with stable, position-based names. If a supplier embeds a serial or generates new names at boot, configure a stable mapping upstream first.

## Supported payloads

All examples are synthetic. Select a single schema. The outer object must contain exactly its expected container. The two YANG adapters read a projection of operational data using [RFC 7951 JSON](https://www.rfc-editor.org/rfc/rfc7951). They check consumed objects for duplicate keys, tolerate unconsumed leaves and extensions, and reject unknown component identities. They do not validate every YANG constraint.

### DECLARED

Use this closed format for equipment that needs no network-specific fields. A cold store can report a compressor and its monitor in either order.

```json
{"equipment":[
  {"source_key":"building A/cooler","manufacturer":"Polar","model":"R-30","serial":"0007","description":"Main cold room"},
  {"source_key":"A/monitor","manufacturer":"Nord","model":"NT3","serial":"022","parent_key":"building A/cooler"}
]}
```

Only `description` and `parent_key` may be omitted. Unknown fields, duplicate keys and null values are rejected. This format has no filtering exception.

### IETF_HARDWARE

The [IETF decoder](../domains/discovery/ietf.blood) uses [RFC 8348 sections 7.1 and 7.2](https://www.rfc-editor.org/rfc/rfc8348#section-7.1). Supply `name`, a qualified `class`, `mfg-name`, `model-name` and `serial-num`. The RFC permits omission of unknown labels. A physical component missing a label cannot establish an identity here.

```json
{"ietf-hardware:hardware":{"component":[
  {"name":"rack","class":"iana-hardware:chassis","mfg-name":"North","model-name":"CX4",
   "serial-num":"N4","description":"Distribution","contains-child":["card"]},
  {"name":"card","class":"iana-hardware:module","mfg-name":"South","model-name":"SM",
   "serial-num":"S1","parent":"rack"}
]}}
```

Only the concrete classes listed in the decoder are supported. `iana-hardware:stack` is a grouping for this profile. A `container`, fan, sensor or port with an unknown serial still fails identity checks. The source must supply the whole selected hierarchy, even when a YANG leaf reference would allow an omitted parent.

### OPEN_CONFIG

The [OpenConfig decoder](../domains/discovery/openconfig.blood) follows [openconfig-platform](https://github.com/openconfig/public/blob/master/release/models/platform/openconfig-platform.yang) (2026-07-08) and [openconfig-platform-types](https://github.com/openconfig/public/blob/master/release/models/platform/openconfig-platform-types.yang) (2026-08-29). Supply the list key `name` and operational `state`. Any echoed `config/name` and `state/name` must match the key, including on child references.

```json
{"openconfig-platform:components":{"component":[
  {"name":"rack","state":{"type":"openconfig-platform-types:CHASSIS","mfg-name":"North",
   "model-name":"CX4","serial-no":"N4","description":"Distribution"},
   "subcomponents":{"subcomponent":[{"name":"card"}]}},
  {"name":"card","state":{"type":"openconfig-platform-types:LINECARD","mfg-name":"South",
   "model-name":"SM","serial-no":"S1","parent":"rack","removable":true}}
]}}
```

`state/type` must be a supported fully qualified identity. A chassis or removable component requires `model-name`. Other hardware may use `part-no` when the catalog model is absent. `empty: true` describes an unpopulated position and fails this positive inventory profile. A software component is eligible for explicit filtering only when `serial-no` is omitted.

## Identity and hierarchy

Both YANG examples produce the same two normalized records, sorted by source key. The parent of `card` is `rack`. Each physical row requires a manufacturer, model and serial.

- Source and parent keys are exact case-sensitive strings of 1–128 UTF-8 bytes. Descriptions allow 1–512 bytes. The [single-line check](../kernel/identifier.blood) rejects surrounding Unicode whitespace, C0 and C1 controls, DEL and Unicode line and paragraph separators. For example, `ø` takes two bytes. A key with 65 copies exceeds the limit even though the same text fits a printed label.
- [Shared asset rules](../domains/assets/identity.blood) allow 1–128 Unicode scalars per printed label after removing ordinary space padding. Duplicate identity means the same manufacturer and serial after simple Unicode case folding. Punctuation, internal spacing and leading zeroes matter. Different manufacturers may reuse a serial.
- A missing parent field denotes a root. A supplied parent must exist. Multiple roots are allowed. When present, `contains-child` or `subcomponents/subcomponent` must name each direct child exactly once. Contradictory reverse links, duplicate keys, self-links and longer cycles fail the whole report.
- With explicit filtering, only an unserialized IETF stack or a recognized OpenConfig software identity is skipped. The entire hierarchy is checked before filtering. A retained item cannot lose its parent. Malformed fields and serialized logical items still fail. Check `Snapshot.skipped_logical` on success. An entirely filtered report fails with `Problem.OnlyLogical(count)`. A zero-row report fails with `Problem.Empty`.

Even a valid snapshot contains **no evidence of removal**. Keep prior inventory until a separate approved reconciliation establishes the change. A failing or incomplete source should generate a visible collection problem.

## Verify or extend

Run `BLOOD_NO_VERDICT_CACHE=1 blood test tests/discovery tests/state/discovery tests/assets/identity.blood tests/state/assets/identity.blood --engine native`. [Examples](../tests/discovery/) cover schema differences, exact byte and scalar limits, malformed and duplicate fields, and a full 1,024-position chain. [Finite Blood models](../tests/state/discovery/) call the production decoder, require `Proved`, and assert exact counts.

| Model | Invariant and bounds | States | Edges |
| --- | --- | ---: | ---: |
| DiscoveryForest | Three positions per format, five choices per parent. Every accepted chain reaches a root with its original links. | 375 | 6,750 |
| DiscoveryReverse | Two YANG formats, two possible owners for each of two children, six reverse claims per owner. Every supplied list agrees. | 288 | 4,320 |
| DiscoveryIdentity | Three formats, twelve changes and both listing orders. Replacement and collision outcomes preserve source positions. | 72 | 1,152 |
| DiscoveryFilter | Two YANG formats, two policies and twelve variants. Only valid logical omissions can be counted. | 48 | 672 |

Add a schema by mapping its consumed fields into [Component](../domains/discovery/component.blood) and reusing [containment validation](../domains/discovery/containment.blood). The decoder searches a sorted index of positions, checks sorted identifiers for duplicates and drains leaves iteratively. The lookup bounds are independent of how a source chooses its keys. The algorithm stores the bounded JSON document, rows and links. It does not recurse along equipment chains. The finite cases do not establish source truth, authorization or storage durability. See [service boundaries](adr/0003-service-boundaries.md) for the separation of observations and reviewed baselines.
