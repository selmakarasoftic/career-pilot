# n8n Interview Reminder Requirements

## Phase and Approval Status

- Phase: 6 - Automation (n8n)
- Specification status: Approved; implementation not started.
- Approved branch: `feature/phase-6-n8n-automation`
- Pull request creation, pushing, and merging are performed manually by the user.

## Objective

Add one minimal n8n workflow that sends email reminders for CareerPilot interviews
scheduled in the next 24 hours.

## Approved Scope

- Reuse the existing `upcoming_interview_reminders` PostgreSQL view.
- Reuse the separately provisioned read-only n8n database login.
- Query the reminder view on a scheduled n8n run.
- Filter reminder rows to interviews scheduled within the next 24 hours.
- Send one email reminder per eligible interview row.
- Commit the n8n workflow export to the repository.
- Document local n8n setup with placeholder environment values only.
- Preserve existing application API authentication and user data isolation.

## Functional Requirements

1. The workflow is scheduled once daily by n8n and performs no external database writes.
2. The workflow connects to PostgreSQL with the dedicated n8n reminder login.
3. The workflow must use only the existing read-only reminder view for interview data.
4. The workflow must not query CareerPilot application tables directly.
5. The workflow selects only `scheduled` interviews from the existing view that are due
   within the next 24 hours.
6. The workflow excludes interview rows that are in the past or more than 24 hours away.
7. The workflow sends email to `recipient_email`.
8. The email identifies the interview time, application title, company name, and optional
   location or meeting link when present.
9. One reminder is produced for each eligible reminder row.
10. Duplicate scheduling runs must not assume delivery guarantees beyond n8n run behavior.
11. The workflow export contains no live database credentials or email credentials.
12. Credentials and connection values are supplied through n8n environment variables or
    n8n credentials using placeholders or local values only.
13. The committed README or n8n setup documentation lists setup steps and placeholder
    values only.
14. Existing backend migrations, seed data, APIs, authentication, and the read-only
    reminder role remain compatible.

## Security and Isolation

15. The n8n login is granted only `CONNECT`, schema `USAGE`, and `SELECT` on
    `upcoming_interview_reminders`.
16. The workflow must not expose passwords, password hashes, personal notes, or unrelated
    application fields.
17. Database credentials and email credentials remain outside Git and source exports.
18. The workflow is allowed to read centralized reminder rows only through the dedicated
    read-only integration contract.
19. Application API authorization continues to isolate normal user-owned operations.

## Explicitly Out of Scope

- Creating or changing reminder data in CareerPilot tables or APIs.
- Reminder delivery channels other than email.
- Reminder windows other than a 24-hour fixed window.
- A user-facing reminder-settings UI.
- Reminder delivery acknowledgment, delivery status storage, or retry-state tables.
- Duplicate suppression beyond n8n scheduling behavior.
- MCP, RAG, Terraform, deployment, or CI/CD behavior.
- A new application API endpoint.
- Modification of the existing reminder view unless a separate approved specification
    identifies a required data change.

## Dependencies

- Approved constitution:
  - `specs/mission.md`
  - `specs/tech-stack.md`
  - `specs/roadmap.md`
- Phase 2 database schema and `upcoming_interview_reminders` view.
- Existing read-only n8n reminder role provisioning and tests.
- Explicit user approval of this specification before implementation.
