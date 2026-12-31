# Keep a decision history for each accepted service obligation

A carrier reports a circuit outage. One store lost service, a warehouse ran on backup and a clinic supplied no reading. The three buyers need separate explanations. The provider may have one claim against its supplier. A repaired circuit settles none of those questions.

## Decision

A [service decision](../service-decisions.md) ties a review to one delivery, purchase, customer duty and set of effective revisions. A shared service history preserves the [separate obligations](0003-service-boundaries.md) across changes to aliases, equipment and invoices. An acknowledgement can record a supplier response without authorizing another action or settling a customer charge.

One generic workflow would permit transitions that are unsafe for some obligations. Five independent queues would duplicate revision and audience rules. OpenMSP shares the history and keeps the transition rules separate. Storing bounded revisions costs additional space in each encrypted tenant partition.
