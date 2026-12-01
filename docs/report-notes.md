# SecureVuln — Development Notes

## Application Overview

SecureVuln is a web application designed to help security analysts manually record, track and manage vulnerabilities identified within an organisation.

The application will support vulnerability CRUD operations, authentication, role-based authorisation and security auditing.

## Technology Decisions

- **Python and Flask:** Selected because they provide a lightweight framework for developing the application's backend.
- **SQLite:** Selected because the application requires a relatively small local database and does not need a separate database server for demonstration.
- **SQLAlchemy:** Used to define database models and handle database operations without manually concatenating SQL queries.
- **HTML, CSS and JavaScript:** Used to build the application interface.

## Database Design

Three database tables are planned:

1. Users — stores account details, password hashes and assigned roles.
2. Vulnerabilities — stores manually submitted security findings and their status.
3. Audit Logs — records important user actions.

## Security Considerations

- Passwords will be stored using secure password hashing.
- Different user roles will have different permissions.
- Database operations will use SQLAlchemy to help prevent SQL injection.
- Form inputs will be validated on the server.
- Sensitive configuration and database files will not be committed to GitHub.

## Testing Evidence

Database creation and table verification will be documented with screenshots.

-----------------------------------------------------------------

### Authentication Implementation

- Implemented user authentication using Flask-Login.
- Used Werkzeug to hash passwords before storing them in SQLite.
- Protected the dashboard using `@login_required`.
- Implemented logout using POST requests with CSRF protection.
- Used generic error messages for incorrect login attempts.

### Authentication Testing

- Verify successful administrator login.
- Verify successful analyst login.
- Verify incorrect-password handling.
- Verify logout and unauthenticated access restrictions.
- Inspect database records to confirm passwords are hashed.

**Evidence:** Screenshots 02–06, with test outcomes recorded after execution.

----------------------------------------------------

### Role-Based Access Control (RBAC)

SecureVuln uses two user roles: administrator and security analyst. The application checks user permissions on the server before allowing access to restricted functionality.

The administrator route is protected using Flask-Login and an explicit role check. Users without administrator privileges receive an HTTP 403 Forbidden response.

**Testing:** Verify that administrators can access `/admin`, analysts receive a 403 response, and unauthenticated users are redirected to the login page.

**Security benefit:** This helps prevent broken access control and privilege escalation through direct URL access.

--------------------------------------------------------------------


### Vulnerability Management — Create and Read

SecureVuln allows authenticated users to manually submit vulnerability reports containing a title, affected system, severity and description.

Submitted information is validated by the Flask backend before being stored in SQLite using SQLAlchemy.

New vulnerability records are automatically assigned an Open status and linked to the authenticated user.

The dashboard retrieves and displays vulnerability records using Jinja2 templates, which escape untrusted HTML by default.

**Security considerations:** Authentication checks, server-side validation, CSRF protection, safe database operations and HTML escaping.

**Testing:** Verify successful submission, database storage, dashboard display, rejection of invalid inputs and restrictions on unauthenticated access.

------------------------------------------------------------------------

### Vulnerability Management — Update and Delete

SecureVuln allows authenticated administrators and analysts to edit vulnerability reports, including their title, description, affected system, severity and remediation status.

Server-side validation checks submitted data before changes are committed to the SQLite database.

Vulnerability deletion is restricted to administrators. The delete route uses a POST request, checks the user's role on the server and is protected by a CSRF token.

### Functional and Security Testing

The following test cases were planned:

- Create a vulnerability and verify database storage.
- Display existing reports on the dashboard.
- Update vulnerability severity and remediation status.
- Delete a test vulnerability as an administrator.
- Attempt deletion as an analyst and verify HTTP 403 Forbidden.
- Submit an invalid status and verify server-side rejection.

**Security considerations:** Authentication, role-based authorisation, CSRF protection, server-side validation and safe database access.

**Evidence:** Screenshots 11–14 and recorded test outcomes.


---------------------------------------------------
### Threat Modelling — STRIDE

The STRIDE framework was used to identify security threats affecting SecureVuln.

The analysis considered user impersonation, unauthorised data modification, repudiation, information disclosure, denial of service and privilege escalation.

Existing controls include password hashing, authentication, role-based access control, input validation, CSRF protection and audit logging.

The analysis also identified limitations. In particular, the application does not currently implement login rate limiting or dedicated denial-of-service protection. Audit logs are stored in the same database as application records.

These areas would require further consideration before deploying SecureVuln in a production environment.