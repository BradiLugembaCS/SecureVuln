
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash

from app.models import User, Vulnerability, AuditLog

from app import db
from app.models import Vulnerability

main = Blueprint("main", __name__)


def record_audit(action, target_id):
    # Keep a record of who changed a vulnerability.
    log = AuditLog(
        user_id=current_user.id,
        action=action,
        target_id=target_id
    )

    db.session.add(log)



@main.route("/")
@login_required
def home():
    # Load the newest reports first.
    vulnerabilities = Vulnerability.query.order_by(
        Vulnerability.created_at.desc()
    ).all()

    # Count vulnerabilities by their current status.
    total = len(vulnerabilities)
    open_count = sum(v.status == "Open" for v in vulnerabilities)
    progress_count = sum(v.status == "In Progress" for v in vulnerabilities)
    resolved_count = sum(v.status == "Resolved" for v in vulnerabilities)

    return render_template(
        "dashboard.html",
        vulnerabilities=vulnerabilities,
        total=total,
        open_count=open_count,
        progress_count=progress_count,
        resolved_count=resolved_count
    )




@main.route("/login", methods=["GET", "POST"])
def login():
    # Logged-in users don't need to sign in again.
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        # Look up the account using a safe database query.
        user = User.query.filter_by(username=username).first()

        # Verify the password against its stored hash.
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for("main.home"))

        # Use the same error for incorrect usernames and passwords.
        flash("Invalid username or password.")

    return render_template("login.html")


@main.route("/logout", methods=["POST"])
@login_required
def logout():
    # End the session so the user must log in again.
    logout_user()
    return redirect(url_for("main.login"))



@main.route("/admin")
@login_required
def admin():
    # Only administrators should be able to access this page.
    if current_user.role != "admin":
        abort(403)

    return render_template("admin.html")



@main.route("/vulnerabilities/add", methods=["GET", "POST"])
@login_required
def add_vulnerability():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        affected_system = request.form.get("affected_system", "").strip()
        severity = request.form.get("severity", "")

        # Check the input on the server, not just in the HTML form.
        if not all([title, description, affected_system]):
            flash("All fields are required.")
        elif len(title) > 150 or len(affected_system) > 100:
            flash("Title or affected system is too long.")
        elif len(description) > 2000:
            flash("Description must be 2000 characters or fewer.")
        elif severity not in ["Low", "Medium", "High", "Critical"]:
            flash("Invalid severity selected.")
        else:
            # Store the report and link it to the logged-in user.
            vulnerability = Vulnerability(
                title=title,
                description=description,
                affected_system=affected_system,
                severity=severity,
                status="Open",
                created_by=current_user.id
            )

            # Save the vulnerability first so it receives a database ID.
            db.session.add(vulnerability)
            db.session.flush()

            # Record who submitted the new vulnerability.
            record_audit("CREATE", vulnerability.id)

            # Save the vulnerability and its audit record together.
            db.session.commit()

            flash("Vulnerability added successfully.")
            return redirect(url_for("main.home"))

    return render_template("add_vulnerability.html")




@main.route("/vulnerabilities/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit_vulnerability(id):
    # Find the vulnerability or return 404 if it doesn't exist.
    vulnerability = db.get_or_404(Vulnerability, id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        affected_system = request.form.get("affected_system", "").strip()
        severity = request.form.get("severity", "")
        status = request.form.get("status", "")

        # Check the submitted values before updating the database.
        if not all([title, description, affected_system]):
            flash("All fields are required.")
        elif len(title) > 150 or len(affected_system) > 100:
            flash("Title or affected system is too long.")
        elif len(description) > 2000:
            flash("Description must be 2000 characters or fewer.")
        elif severity not in ["Low", "Medium", "High", "Critical"]:
            flash("Invalid severity selected.")
        elif status not in ["Open", "In Progress", "Resolved"]:
            flash("Invalid status selected.")
        else:
            # Only save the changes after all checks have passed.
            vulnerability.title = title
            vulnerability.description = description
            vulnerability.affected_system = affected_system
            vulnerability.severity = severity
            vulnerability.status = status

            #Record the edit before committing the changes.
            record_audit("UPDATE", vulnerability.id)
            db.session.commit()

            flash("Vulnerability updated successfully.")
            return redirect(url_for("main.home"))

    return render_template(
        "edit_vulnerability.html",
        vulnerability=vulnerability
    )


@main.route("/vulnerabilities/<int:id>/delete", methods=["POST"])
@login_required
def delete_vulnerability(id):
    # Analysts must never be allowed to delete reports.
    if current_user.role != "admin":
        abort(403)

    # Check that the vulnerability exists before deleting it.
    vulnerability = db.get_or_404(Vulnerability, id)


    # Keep the vulnerability ID in the audit log before deleting it.
    record_audit("DELETE", vulnerability.id)

    db.session.delete(vulnerability)
    db.session.commit()

    flash("Vulnerability deleted successfully.")
    return redirect(url_for("main.home"))
