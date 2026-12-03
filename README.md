# SecureVuln — Secure Vulnerability Management Tracker

## 1. Project Overview

SecureVuln is a web application developed for the Secure Web Development module at the National College of Ireland.

The application allows security analysts to manually record, view, update and track vulnerabilities identified within an organisation. Administrators have additional permissions, including the ability to delete vulnerability records.

The main purpose of this project is to demonstrate secure web development practices. Rather than building an automated vulnerability scanner, SecureVuln focuses on protecting user accounts, controlling access to sensitive functionality and handling submitted information securely.

## 2. Technologies Used

| Technology         | Purpose                               |
|--------------------|---------------------------------------|
| Python             | Backend programming language          |
| Flask              | Web application framework             |
| SQLite             | Local database                        |
| SQLAlchemy         | Database models and queries           |
| Flask-Login        | Authentication and session management |
| Flask-WTF          | CSRF protection                       |
| Werkzeug           | Password hashing                      |
| HTML and Jinja2    | User interface and templates          |
| Bandit and Semgrep | Static security analysis              |

Flask was chosen because it is lightweight and provides enough functionality for this project without requiring a complicated architecture. SQLite was selected because the application runs locally and does not require a separate database server.

## 3. Application Features

**Vulnerability Management**

- Manually submit vulnerability reports.
- View existing vulnerabilities.
- Edit vulnerability details and severity levels.
- Update remediation status to Open, In Progress or Resolved.
- Delete vulnerability records using an administrator account.
- View dashboard statistics showing vulnerability totals and statuses.

**User Roles**

SecureVuln supports two roles:

- **Administrator:** Can create, view, edit and delete vulnerability reports and access the administrator page.
- **Security Analyst:** Can create, view and edit vulnerability reports but cannot delete records or access administrator-only pages.

## 4. Security Features

Security was considered throughout the development process.

**Authentication and Password Hashing**

Flask-Login manages authenticated sessions. Passwords are hashed using Werkzeug before they are stored in the database, rather than being saved in plaintext.

**Role-Based Access Control (RBAC)**

Restricted operations are protected by server-side role checks. For example, an analyst attempting to access an administrator-only page or delete a vulnerability receives an HTTP 403 Forbidden response.

**Input Validation and SQL Injection Prevention**

Submitted vulnerability information is validated on the server. Required fields, input lengths, severity levels and status values are checked before database operations take place.

SQLAlchemy is used for database queries, avoiding unsafe construction of SQL statements using user input.

**Cross-Site Scripting (XSS) Protection**

Jinja2 automatically escapes untrusted HTML when displaying vulnerability records in templates. This helps prevent stored JavaScript from executing in the browser.

**CSRF Protection**

Flask-WTF provides CSRF protection for forms that modify application data, including creating, editing and deleting vulnerabilities.

**Session and Browser Security**

The application configures HTTPOnly and SameSite cookie settings and includes the following HTTP security headers:

- X-Content-Type-Options: nosniff
- X-Frame-Options: DENY
- Referrer-Policy: strict-origin-when-cross-origin

HTTPS-only cookies must be enabled before production deployment.

**Audit Logging**

The application records important vulnerability operations, including CREATE, UPDATE and DELETE. Each audit record contains the user ID, action, affected record ID and timestamp.


## 5. Project Structure

```
SecureVuln/
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── routes.py
│   └── templates/
│       ├── login.html
│       ├── dashboard.html
│       ├── admin.html
│       ├── add_vulnerability.html
│       └── edit_vulnerability.html
├── docs/
│   ├── screenshots/
│   ├── diagrams/
│   ├── test-results/
│   └── report-notes.md
├── create_users.py
├── init_db.py
├── run.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

The `app` directory contains the Flask application, database models, routes and HTML templates. The `docs` directory contains development documentation and testing evidence.

The database and environment files containing local configuration are excluded from Git using `.gitignore`.

## 6. Installation and Setup

**Prerequisites**

- Python 3
- Git
- A web browser

**Step 1 — Clone the repository**

```bash
git clone https://github.com/BradiLugembaCS/SecureVuln.git
cd SecureVuln
```

**Step 2 — Create a virtual environment**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Step 3 — Install dependencies**

```powershell
python -m pip install -r requirements.txt
```

**Step 4 — Configure the application**

Create a `.env` file in the project root using `.env.example` as a reference.

Generate a random secret key:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Add the generated value to `.env`:

```dotenv
SECRET_KEY=your_generated_secret_key
```

Do not commit the real `.env` file to GitHub.

**Step 5 — Initialise the database**

```powershell
python init_db.py
```

This creates the SQLite database tables required by the application.

**Step 6 — Create test accounts**

```powershell
python create_users.py
```

The script creates administrator and analyst accounts and prompts for their passwords. Each password must contain at least 12 characters.

**Step 7 — Run the application**

```powershell
python run.py
```

Open the following address in your browser:

`http://127.0.0.1:5000`

The application is intended for local development and academic demonstration, not public production deployment in its current configuration.

## 7. How to Use SecureVuln

1. Log in using an administrator or analyst account.
2. View the vulnerability summary on the dashboard.
3. Select **Add Vulnerability** to submit a new report.
4. Enter the title, affected system, severity and description.
5. Submit the report to save it in the database.
6. Select **Edit** to update a vulnerability's details or remediation status.
7. Administrators can use **Delete** to remove a vulnerability record.
8. Select **Logout** to end the authenticated session.

Vulnerabilities are submitted manually. SecureVuln does not automatically scan networks or detect vulnerabilities.

## 8. Security Testing

Manual security testing and Static Application Security Testing (SAST) were performed.

### Manual Security Tests

| Test                      | Result                                                                 |
|---------------------------|------------------------------------------------------------------------|
| SQL Injection             | Test payload was stored as ordinary data without visible SQL execution |
| Stored XSS                | Script payload was displayed as text instead of executing              |
| Role-Based Access Control | Analyst deletion request returned HTTP 403 Forbidden                   |

These results describe the specific test cases performed and do not guarantee that all possible vulnerabilities have been eliminated.

### Bandit

Bandit was used to analyse Python source code for potentially insecure programming practices.

Command:

```powershell
bandit -r app run.py init_db.py create_users.py
```

**Results:** 235 lines of Python code scanned, with zero findings.

### Semgrep

Semgrep was used to analyse source code using Python and Flask rulesets.

Command:

```powershell
semgrep scan --config p/python --config p/flask app run.py
```

**Results:** 151 rules executed against four Git-tracked source files, with zero findings.

The scan did not include dependency vulnerability analysis or advanced cross-file analysis.

The results of both scans are documented in the project's testing evidence.

## 9. Threat Modelling

STRIDE was used to consider potential threats, including user impersonation, unauthorised modification, repudiation, information disclosure, denial of service and privilege escalation.

Implemented controls include authentication, password hashing, access restrictions, input validation, CSRF protection and audit logging.

Some limitations remain, including the absence of login rate limiting and dedicated denial-of-service protection. Further security work would be required before deploying the application publicly.

## 10. Development Approach

SecureVuln was developed incrementally. The project began with application setup and database design, followed by authentication, role-based access control, vulnerability CRUD functionality and security improvements.

Functionality was tested as it was implemented, with additional manual security testing and SAST performed towards the end of development.

Git was used throughout the project to record meaningful changes and demonstrate development progress.

## 11. Contributions and References

This project was developed as an individual academic assignment.

The implementation uses open-source libraries, including Flask, SQLAlchemy, Flask-Login, Flask-WTF and Werkzeug.

Relevant documentation:

- Flask: https://flask.palletsprojects.com/
- SQLAlchemy: https://www.sqlalchemy.org/
- Flask-Login: https://flask-login.readthedocs.io/
- Flask-WTF: https://flask-wtf.readthedocs.io/
- OWASP: https://owasp.org/
- Bandit: https://bandit.readthedocs.io/
- Semgrep: https://semgrep.dev/docs/


