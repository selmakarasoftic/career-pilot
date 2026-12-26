# Database Schema Requirements

## Phase and Approval Status

- Phase: 2 — Database Schema
- Specification status: Draft; implementation is not approved to begin.
- Approved branch: `feature/phase-2-database-schema`
- Pull request creation, pushing, and merging are performed manually by the user.

## Objective

Define and validate CareerPilot's PostgreSQL 17 relational schema, SQLAlchemy models,
Alembic migrations, meaningful development seed data, and database tests. The design
must preserve per-user ownership, support the MVP domains in the approved constitution,
and provide narrowly scoped, read-only database access for future n8n interview
reminders.

## Approved Design Decisions

- Company records belong to individual users; company names are unique per user.
- An application may have multiple deadline records, stored in a separate `deadlines`
  table.
- Use Alembic for schema migrations and a separate, repeatable command for synthetic
  development seed data.
- Store the fixed application statuses in a seeded lookup table.
- Give a dedicated future n8n database login only the database `CONNECT`, schema
  `USAGE`, and reminder-view `SELECT` privileges it needs, not effective access to
  underlying tables.
- Use a dedicated disposable PostgreSQL test database named `careerpilot_test`.

## Functional Requirements

### Relational model

1. The schema must use PostgreSQL 17 and SQLAlchemy and include at least these
   application-owned tables:
   - `users`
   - `companies`
   - `applications`
   - `application_statuses`
   - `interviews`
   - `deadlines`
   - `skills`
   - `application_skills`
   - `personal_notes`
2. The schema must meet the course requirement of at least five application-owned
   tables, including `users`. RAG-specific tables do not count toward this requirement.
3. Use database-generated integer primary keys for entity tables;
   `application_statuses` uses its stable status code as the primary key. User-owned
   entity tables must include `created_at`; mutable user-owned records must also include
   `updated_at`. The status lookup and pure association table do not require timestamps.
4. Include these minimum fields and relationships:
   - `users`: `id`, unique `email`, and timestamps. Password fields and authentication
     behavior are deferred to Phase 3.
   - `companies`: `id`, `user_id`, `name`, optional `website`, and timestamps.
   - `applications`: `id`, `user_id`, `company_id`, `status_code`, `job_title`,
     optional `job_url`, optional job `description`, optional `applied_at`, and
     timestamps. The status defaults to `saved`.
   - `application_statuses`: stable `code`, display `label`, and `display_order`.
   - `interviews`: `id`, `user_id`, `application_id`, timezone-aware `scheduled_at`,
     interview `status` (`scheduled`, `completed`, or `cancelled`), optional
     `interview_type`, optional `location`, optional `meeting_url`, and timestamps.
   - `deadlines`: `id`, `user_id`, `application_id`, `title`, timezone-aware `due_at`,
     optional `description`, and timestamps.
   - `skills`: `id`, `user_id`, `name`, and timestamps.
   - `application_skills`: `user_id`, `application_id`, and `skill_id`, with the
     application/skill pair unique.
   - `personal_notes`: `id`, `user_id`, `application_id`, `content`, and timestamps.
5. Each user-owned record must carry an ownership relationship to `users`. Company,
   application, interview, deadline, skill, association, and note relationships must
   prevent records belonging to one user from being attached to another user's data.
   Where needed, composite foreign keys must enforce same-owner references in the
   database, independently of future API authorization.
6. Each user's company names must be unique within that user's records. A company may
   have multiple applications belonging to the same user.
7. An application must reference one company and one application status. It may have
   multiple interviews, deadlines, and personal notes.
8. Skills must be user-owned. Applications and skills must have a many-to-many
   relationship through `application_skills`, with duplicate links prevented.
9. Date/time values used for interviews and deadlines must preserve timezone-aware
   instants and be stored/handled consistently in UTC.
10. Foreign keys, uniqueness constraints, check constraints where appropriate, and
   indexes for ownership, relationship, and reminder-time lookups must be defined and
   tested. The schema must not permit orphaned relationship records.

### Statuses and seed data

11. `application_statuses` must contain the fixed values and display labels approved by
   the constitution:
   - `saved` — `Saved`
   - `applied` — `Applied`
   - `interviewing` — `Interviewing`
   - `offer_received` — `Offer Received`
   - `rejected` — `Rejected`
   - `withdrawn` — `Withdrawn`
12. New applications must default to `Saved` at the database persistence boundary.
    The fixed status records must be inserted by a versioned migration so the status
    foreign key and default are valid on a newly migrated database.
13. A separate seed command must load useful, synthetic development data and be safe to
    run repeatedly without creating duplicate records. Seed data must not contain real
    personal information, credentials, or secrets.

### Migrations and database behavior

14. All schema changes must be represented by reviewed, versioned Alembic migrations;
    SQLAlchemy `metadata.create_all` must not be used as a substitute for migrations.
15. Migrations must support applying the complete schema to an empty PostgreSQL 17
    database and provide documented downgrade behavior.
16. Database tests must verify migration behavior, status reference data, repeatable
    seed behavior, persistence, relationships, constraints, and same-user ownership
    enforcement.
17. The schema phase does not implement authentication, API CRUD routes, frontend
    functionality, or application-level authorization. The `users` table is an
    ownership root; password handling and authentication belong to Phase 3.
18. PostgreSQL-backed database tests and destructive migration validation must use a
    dedicated disposable database named exactly `careerpilot_test`, selected through
    explicit test-database configuration. Tests must not fall back to the application's
    `DATABASE_URL`.
19. Before any destructive migration, downgrade, or reset action, the configured
    connection must be verified to target `careerpilot_test`; the operation must fail
    before making changes if it targets the main `careerpilot` database or any other
    database. The test database must be provisioned separately and must not be created
    or dropped implicitly by the test suite.
20. Safety checks must be tested with configurations targeting `careerpilot` and an
    unrelated database name, proving destructive operations are rejected before DDL or
    data changes.

### Future n8n reminder access

21. Provide a database view for future interview reminders through a versioned Alembic
    migration. It must return only the
    minimum information needed to identify an upcoming scheduled interview and its
    reminder recipient, such as the user's email, interview time, application title,
    company name, and optional meeting location or link.
22. The view must exclude past or non-scheduled interviews and must not expose password
    data, personal notes, or unrelated user records or fields.
23. A separately provisioned PostgreSQL login principal for the future n8n integration
    must receive only the necessary database `CONNECT`, schema `USAGE`, and `SELECT` on
    the reminder view. It must have no effective direct table access, write privileges,
    schema creation privileges, or role-management privileges, including through
    `PUBLIC` grants or inherited role memberships. Provision and validate the role
    after the reminder view exists.
24. The login secret must be supplied out-of-band. Real credentials must never be
    committed, printed in logs or command output, or requested or pasted in the AI
    conversation. Tracked examples must use placeholders only.
25. The reminder view intentionally allows the trusted, centralized reminder integration
    to read eligible reminder rows across users. This is a narrow exception for the
    reminder purpose only; it does not change the requirement that the application API
    isolate each user's data.
26. This phase provides the database-side view and least-privilege access contract only.
    The n8n workflow, scheduling behavior, reminder delivery, and course-specific
    integration details remain deferred to Phase 6.

## Out of Scope

- Registration, login, logout, password hashing, and API authorization.
- Application or company CRUD endpoints and frontend screens.
- n8n workflow implementation or reminder delivery.
- MCP, RAG, deployment, Terraform, or CI/CD implementation.
- Production credentials or committed `.env` files.

## Dependencies

- Approved constitution: `specs/mission.md`, `specs/tech-stack.md`, and
  `specs/roadmap.md`.
- Completed Phase 1 Constitution and Skeleton.
- Explicit user approval of this specification before implementation starts.

