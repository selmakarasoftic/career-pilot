# n8n Interview Reminder Validation

No validation item is considered passed until it is run and reviewed.

## Database and Read-only Access

Verify with the existing reminder integration:

- `upcoming_interview_reminders` exists after migration.
- The view returns only future rows with `status = scheduled`.
- Returned fields are limited to interview identity and reminder recipient/content fields.
- The view does not expose passwords, password hashes, personal notes, or unrelated fields.
- The dedicated n8n login can `SELECT` from the reminder view.
- The n8n login cannot read CareerPilot application tables directly.
- The n8n login cannot insert, update, delete, create objects, or manage roles.
- Provisioning works from an out-of-band password environment variable and never prints
  or commits that password.

## Workflow Behavior

Verify in the local n8n UI:

- The existing n8n workflow runs successfully in a real browser-based execution.
- A daily schedule is configured.
- The workflow uses the dedicated read-only database login.
- The workflow queries only `public.upcoming_interview_reminders`.
- The workflow excludes past interviews.
- The workflow excludes interviews more than 24 hours away.
- The workflow includes interviews scheduled within the next 24 hours.
- One email item is produced for each eligible row.
- Email content contains the dynamic `recipient_email`, interview time, application
  title, company name, and optional location or meeting link where available.
- The final exported workflow uses `recipient_email` from the reminder view rather than a
  hardcoded test recipient.
- The workflow performs no database writes.
- A controlled email delivery test succeeds with a test recipient.
- The workflow is exported to `automations/`.

## Credential and Export Safety

Verify:

- The committed workflow export under `automations/` contains no live database passwords
  or email credentials.
- Database and email setup values use placeholders or n8n credential references.
- Documentation names placeholders only and does not request or include real secrets.
- The repository contains no real `.env` file or credential value.
- The JSON export is manually checked for secrets; no new automated validation framework
  is added.

## Backend Tests

Reuse the existing reminder integration tests during implementation and final validation:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m pytest tests/test_n8n_reminder_access.py
.\.venv\Scripts\python.exe -m pytest
```

Add new backend tests only if implementation identifies an actual coverage gap.

## Completed Results

- Task Group 1: 10 focused reminder and migrated-schema tests passed.
- Task Group 3: 3 existing `test_n8n_reminder_access.py` tests passed.
- Final backend suite: 82 tests passed, with 5 existing dependency or framework warnings.
- No new backend tests were added because the existing reminder integration tests
  covered the read-only role and view behavior.
- The workflow was executed successfully in the local n8n browser UI.
- All three workflow nodes completed successfully.
- A controlled email delivery test received the reminder.
- The exported workflow uses `recipient_email` and contains credential references only,
  not live database or email credentials.
- Scope and secret review found no direct-table SQL, write operations, live credentials,
  or out-of-scope implementation changes.

## Migration Validation

Reuse the existing migration and reminder-view validation results. No schema change is
planned, so no destructive migration commands or migration downgrades are required.

## Secret and Scope Review

Verify:

- No n8n credentials, SMTP passwords, or PostgreSQL passwords are committed.
- No direct-table SQL exists in the workflow.
- No write nodes or mutations are added.
- No API, MCP, RAG, Terraform, deployment, or CI/CD behavior is added.
- The workflow remains limited to daily 24-hour interview email reminders.
