# Core Backend Requirements

## Phase and Approval Status

- Phase: 4 - Core Backend
- Specification status: Approved; implementation not started.
- Approved branch: `feature/phase-4-core-backend`
- Pull request creation, pushing, and merging are performed manually by the user.

## Objective

Implement and validate the MVP REST API for authenticated user-owned CareerPilot
resources.

## Approved Scope

- Implement authenticated CRUD operations for:
  - Companies
  - Applications
  - Interviews
  - Deadlines
  - Skills
  - Personal notes
- Implement application-skill association management.
- Implement application search and filtering by company and status.
- Reuse the existing authentication dependency and database schema.
- Preserve `Saved` as the default application status.
- Treat application statuses as fixed read-only lookup data.
- Require `GET /api/statuses` to be authenticated.

## Functional Requirements

1. All implemented resource endpoints require a valid authenticated JWT.
2. Every response is limited to the authenticated user's owned records.
3. Every create operation derives ownership from the authenticated user and never
   accepts a conflicting ownership identifier.
4. Every read, update, and delete operation verifies ownership before returning or
   changing a record.
5. Requests for another user's resource consistently return `404 Not Found`.
6. Companies use plural `/api/companies` routes and standard REST methods.
7. Applications use `/api/applications` routes and standard REST methods.
8. Interviews use `/api/interviews` routes and standard REST methods.
9. Deadlines use `/api/deadlines` routes and standard REST methods.
10. Skills use `/api/skills` routes and standard REST methods.
11. Personal notes use `/api/notes` routes and standard REST methods.
12. Application-skill associations use the existing composite relationship and are
    accessible only through routes tied to the authenticated user's application and
    skill records.
13. Fixed application statuses are read-only.
14. `GET /api/statuses` is authenticated and exposes the existing status lookup.
15. Applications accept a status code but cannot create or alter status definitions.
16. Application status values are the existing fixed values:
    `Saved`, `Applied`, `Interviewing`, `Offer Received`, `Rejected`, and `Withdrawn`.
17. Applications support search/filtering by company and status:
    - Company filtering uses an owned company identifier.
    - Status filtering uses an existing status code.
18. Application validation preserves the existing database constraints and status
    default behavior.
19. Pydantic schemas validate requests and return public JSON response models.
20. FastAPI uses meaningful HTTP status codes and standard validation responses.
21. Password and password-hash fields are never included in resource responses.
22. `GET /health` remains public and unchanged.

## Ownership and Authorization

23. Ownership checks use only the authenticated JWT identity and existing database
    relationships.
24. A user cannot create or update a resource with another user's company or
    application identifier.
25. Application-skill associations reject mismatched user, application, or skill
    ownership.
26. Cross-user access tests prove that valid tokens cannot read or alter another
    user's records and receive `404`.
27. Deleted or nonexistent authenticated users remain rejected by the authentication
    dependency.

## Explicitly Out of Scope

- Status CRUD or status-definition mutations.
- Dashboard statistics or dashboard business endpoints.
- Frontend implementation.
- n8n, MCP, RAG, deployment, Terraform, or CI/CD behavior.
- Refresh tokens, server-side sessions, account administration, or role systems.
- Bulk import/export.
- Search beyond company and status filtering.

## Dependencies

- Approved constitution:
  - `specs/mission.md`
  - `specs/tech-stack.md`
  - `specs/roadmap.md`
- Phase 1 repository skeleton.
- Phase 2 database schema and seed data.
- Phase 3 authentication and reusable JWT dependency.
- Explicit user approval of this specification before implementation.
