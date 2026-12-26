# n8n Interview Reminder Implementation Plan

This specification is approved. Implementation has not started.
Work on `feature/phase-6-n8n-automation` one numbered task group at a time.
Validate and commit each completed group before moving to the next.

## 1. Verify the existing read-only reminder integration

- Reuse the existing reminder view and provisioning script.
- Confirm that only the approved reminder fields and future scheduled interviews are
  returned.
- Run focused existing read-only role and view tests.
- Do not change application tables or APIs.

**Commit after validation:** only an approved test correction or documentation adjustment
is committed in this task group.

## 2. Configure the workflow in the existing n8n local UI

- Reuse the existing n8n workflow in the local UI.
- Configure it to run once daily.
- Configure it to select interviews within the next 24 hours.
- Reuse the existing PostgreSQL read-only reminder login and
  `public.upcoming_interview_reminders` view.
- Configure controlled email delivery for the browser-based workflow test.
- Map the final exported email recipient to the dynamic `recipient_email` field; do not
  hardcode a test recipient.
- Export the working workflow JSON to `automations/`.
- Keep database and email credentials outside the workflow export and repository.

**Commit after validation:** the workflow export and manual secret review pass.

## 3. Add focused integration validation

- Reuse existing backend tests for the reminder view and read-only role.
- Add new tests only if a real coverage gap is identified during implementation.
- If a test gap is found, keep any addition limited to the affected integration
  behavior.

**Commit after validation:** existing and focused integration tests pass.

## 4. Document setup and run final validation

- Document local n8n setup with placeholder database and email values only.
- Perform a real browser-based workflow execution in the local n8n UI.
- Complete a controlled email delivery test.
- Check the JSON export under `automations/` for secrets without adding a new automated
  validation framework.
- Run the existing backend test suite and review direct-table access, write operations,
  live credentials, and out-of-scope behavior.

**Commit after validation:** final documentation or test correction is committed before
branch handoff.
