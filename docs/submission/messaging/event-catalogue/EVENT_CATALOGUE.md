# Event catalogue — v1

All events use the shared envelope (`id`, `type`, `version`, `time`, `correlation_id`, `data`). Schemas are in `messaging/schemas/`.

| Event | Producer | Consumers / expected reaction |
|---|---|---|
| PatientRegistered | Patient Service | Appointment, EMR, Notification |
| PatientCheckedIn | Appointment Service | EMR, Operations |
| AppointmentBooked | Appointment Service | Notification, Operations |
| LabOrdered | EMR Service | Lab Service, Notification |
| CriticalLabValueDetected | Lab Service | Doctor notification, Approval queue, Operations |
| PrescriptionIssued | EMR Service | Pharmacy Service, Approval queue |
| PrescriptionDispensed | Pharmacy Service | EMR, Billing, Operations |
| PatientAdmitted | Bed & Ward Service | EMR, Billing, Operations |
| PatientDischarged | Bed & Ward Service | Billing, Notification, Operations |
| InvoiceGenerated | Billing Service | Notification, Patient portal |
| NotificationRequested | Domain services | Notification Service |

**Runtime status:** local database outboxes are implemented in the core API and generic service runtime. This catalogue and schema set define the intended contracts. Azure Service Bus topics/subscriptions, publisher relay, consumer handlers, retry/backoff, DLQ replay, idempotency store and saga orchestration are not yet implemented or verified.
