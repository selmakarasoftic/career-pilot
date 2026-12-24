# CareerPilot Mission

## Purpose

CareerPilot is an AI-powered career management and job application tracking platform for
students, recent graduates, and job seekers. It provides a centralized dashboard for
organizing job applications and the supporting information needed to manage an active
job search.

The project is a university project for IT 502 – AI-Driven Software Engineering. It must
follow Spec-Driven Development (SDD): requirements, plans, and validation criteria must
be reviewed and approved before implementation work begins.

## Target Users

- Students seeking internships or graduate opportunities.
- Recent graduates managing applications across multiple employers.
- Individual job seekers who need a clear and organized application workflow.

CareerPilot is designed for individual users, not organizations or teams. Team accounts,
shared records, collaboration, and organization-specific data management are out of scope.

## Project Goals

- Centralize application information, company details, statuses, interviews, deadlines,
  skills, and personal notes.
- Give each user a clear view of application progress and upcoming commitments.
- Provide a secure, responsive, and easy-to-use experience.
- Keep application behavior understandable and verifiable through specifications and tests.
- Build a realistic university project without unnecessary infrastructure or complexity.

## MVP Core Features

The minimum viable product must include:

- User registration, login, and secure authentication.
- A personalized dashboard with application statistics and upcoming interviews.
- Full CRUD management of job applications.
- Full CRUD management of companies.
- Application status tracking using these values:
  - Saved
  - Applied
  - Interviewing
  - Offer Received
  - Rejected
  - Withdrawn
- Saved as the default application status.
- Interview scheduling and application deadline tracking.
- Skills management and association of required skills with job applications.
- Personal notes associated with job applications.
- Job application search and filtering by company and status.
- Persistent PostgreSQL storage.
- Automated unit tests for core functionality.
- Documented local setup and startup instructions.

## Official Course Requirements

The completed project must satisfy the IT 502 project and grading requirements:

- Use at least five application-owned database tables, including the users table. Tables
  used exclusively for RAG do not count toward this requirement.
- Include at least one one-to-many relationship and one many-to-many relationship.
- Use database migrations and seed data.
- Include database tests.
- Provide registration, login, and logout.
- Store passwords using secure hashing.
- Protect API endpoints and frontend pages according to the authenticated user.
- Validate CRUD operations for the main entities through React, the FastAPI API, and
  PostgreSQL.
- Complete at least ten merged pull requests, with at least one pull request per main
  implementation phase.
- Use a dedicated feature specification and Git branch for each implementation phase.
- Add backend tests for every implementation phase, with tests running in CI on every
  pull request.
- Add at least one working n8n workflow connected to the application and commit the
  workflow export to the repository.
- Provide an MCP server with at least three working tools, including at least one write
  tool, demonstrated from an agent.
- Provide a RAG ask feature that answers questions using application data or documents
  and displays its sources.
- Make the application publicly accessible through a deployed live URL.
- Define infrastructure using Terraform.
- Configure CI/CD to run tests on every pull request, deploy every merge to `main`, and
  check the deployed health endpoint.
- Maintain a complete README with the live URL, local setup instructions, test
  instructions, and MCP connection instructions.

No secrets, real credentials, or actual `.env` files may be committed to Git.

## User Data and Security

Each user's data must be isolated from every other user's data. Users must only be able to
view, create, update, and delete their own:

- Job applications
- Companies
- Interviews
- Skills
- Personal notes

The backend must enforce ownership and prevent unauthorized access to another user's
records. Authentication and authorization will be implemented in later phases; they are
not in scope for the constitution step.

## MVP Success Criteria

The MVP is successful when:

- A user can register and securely log in.
- A user can access only their own data.
- A user can create, view, update, and delete applications and companies.
- A user can manage statuses, interviews, deadlines, skills, and notes.
- The dashboard presents accurate application statistics and upcoming interviews.
- Data remains available in PostgreSQL after an application restart.
- Unauthorized access is rejected.
- Core functionality has passing automated unit tests.
- A developer can run the complete application locally using the project documentation.

The MVP must work without external AI services.

## Deferred Features

The following features are planned for later project phases:

- n8n interview reminders and workflow automation.
- MCP server integration for selected application management operations.
- A RAG knowledge base for questions about applications, job descriptions, and notes.
- Production deployment.
- Terraform infrastructure configuration.
- CI/CD pipelines.

Detailed designs for these integrations must wait until their corresponding course
materials and implementation phases.

## Explicitly Out of Scope

The project will not include:

- Automatic job applications.
- CV or cover letter generation.
- External job board scraping.
- Team collaboration or shared workspaces.
- Organization or enterprise accounts.
- Payment systems or subscriptions.

## Scope Constraints

- Avoid over-engineering and unnecessary abstractions.
- Keep the user interface clean, functional, modern, mobile-first, and responsive.
- Divide implementation into small, manageable, independently verifiable phases.
- Follow SDD throughout the project.
- Do not implement functionality or infrastructure during constitution work.
- Never expose passwords, API keys, credentials, or actual `.env` file contents.
- Never push branches or create pull requests. Branches and pull requests are handled
  manually by the user.
