# OpenMSP

## Platform

Web. The workspace, API, local commands and workers use Blood. See [the execution model](docs/architecture.md) and [runtime guide](docs/runtime.md).

## Users

A provider operator coordinates work across suppliers and customer organizations. A company administrator registers sites and delegates rights. People at those sites need service health, support and purchasing information they are authorized to see. Buyers, signatories, responders and finance staff make different decisions, sometimes about the same service.

## Purpose

OpenMSP is a greenfield service management platform for providers and businesses. Its first use case is multi-vendor managed networks. Keep equipment, service delivery, customer agreements, billing and support useful outside that industry. Use [the acceptance journeys](docs/service-platform.md#acceptance-journeys) to test both connectivity and cold storage.

## Decisions to preserve

- A company owns its sites. Reporting groups and departments organize work. Explicit grants determine access.
- A failed resource can leave a service operating on backup capacity. An interruption, a customer report and a supplier obligation have separate evidence and lifecycles.
- Show people the current facts, the decisions they can make and the consequences of each action. Keep private correspondence out of shared updates.
- Recheck authority when acting. A preview cannot approve itself. An uncertain supplier effect needs accountable review before any repeat.
- Follow [AGENTS.md](AGENTS.md) and [SECURITY.md](SECURITY.md). Verify on synthetic systems. A successful local run grants no authority for production changes.

[Service boundaries](docs/adr/0003-service-boundaries.md) and the [glossary](GLOSSARY.md) define the records. Check [verification](docs/verification.md) for implemented coverage and limits.
