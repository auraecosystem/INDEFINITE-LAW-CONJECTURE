# .notify — notification intent

**Status:** proposed declarative integration contract.

## Purpose
Describe a notification template, delivery channel, recipient reference, and triggering workflow event.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: notify
channel: email
recipient_ref: secret:team-notification-list
template: workflow-completed
trigger: workflow.success
```

## Safety
Use secret references, avoid sensitive payloads, rate-limit delivery, and audit externally visible notifications.
