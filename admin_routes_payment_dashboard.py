# =========================================================
# ADMIN ROUTES
# LegalEase - Advocate Case & Appointment Management System
# =========================================================

from flask import (
    Blueprint,
    request,
    render_template,
    redirect,
    url_for,
    jsonify,
    send_file,
    session,
    flash
)

import os
import secrets

from datetime import datetime, timedelta

from bson import ObjectId


from database.db import (
    users,
    appointments,
    cases,
    hearings,
    documents,
    notifications,
    contacts,
    availability_settings,
    blocked_dates,
    payments
)
# =========================================================
# ADMIN BLUEPRINT
# =========================================================

admin = Blueprint(
    "admin",
    __name__,
    url_prefix="/admin"
)


@admin.after_request
def add_admin_no_cache_headers(response):
    """Prevent browser cache/back-button from exposing protected admin pages."""
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


# =========================================================
# COMMON HELPERS
# =========================================================

def is_admin_logged_in():

    return session.get(
        "admin_logged_in"
    ) is True


def admin_login_redirect():

    return redirect(
        url_for(
            "admin.admin_login"
        )
    )


def to_object_id(value):

    if isinstance(
        value,
        ObjectId
    ):
        return value

    if value is None:
        return None

    value = str(
        value
    ).strip()

    if not value:
        return None

    try:

        return ObjectId(
            value
        )

    except Exception:

        return None


def get_client_name(client):

    if not client:
        return "Unknown Client"

    return (
        client.get("full_name")
        or client.get("name")
        or client.get("username")
        or client.get("email")
        or "Unknown Client"
    )


def get_client_phone(client):

    if not client:
        return ""

    return (
        client.get("mobile")
        or client.get("phone")
        or client.get("phone_number")
        or ""
    )



# =========================================================
# ADMIN NOTIFICATION COUNT
# SAME SOURCE USED BY SIDEBAR + BELL
# =========================================================

def get_admin_notification_count():

    return notifications.count_documents({
        "user_id": "admin",
        "sender": "system",
        "status": "unread"
    })


def get_unread_messages_count():

    return contacts.count_documents({
        "$or": [
            {
                "status": "Unread"
            },
            {
                "status": "unread"
            },
            {
                "status": {
                    "$exists": False
                }
            }
        ]
    })


def get_pending_appointments_count():

    return appointments.count_documents({
        "status": "Pending"
    })


def normalize_date_value(value):
    if value is None or value == "":
        return ""
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d")
    raw = str(value).strip()
    if not raw:
        return ""
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(raw, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00")).strftime("%Y-%m-%d")
    except ValueError:
        return raw[:10] if len(raw) >= 10 else raw


def get_upcoming_hearings(limit=None):
    today = datetime.now().strftime("%Y-%m-%d")
    raw = list(hearings.find().sort([("hearing_date", 1), ("hearing_time", 1)]))
    upcoming = []
    for item in raw:
        item = dict(item)
        normalized = normalize_date_value(item.get("hearing_date") or item.get("date"))
        if not normalized or normalized < today:
            continue
        item["hearing_date"] = normalized
        item["hearing_time"] = str(item.get("hearing_time") or item.get("time") or "")
        item["client_name"] = item.get("client_name") or item.get("client") or "Client"
        item["case_title"] = item.get("case_title") or item.get("case") or "Case"
        item["case_code"] = item.get("case_code") or item.get("case_number") or ""
        item["_id"] = str(item["_id"])
        upcoming.append(item)
    return upcoming[:limit] if limit is not None else upcoming


def get_user_by_id(user_id):

    object_id = to_object_id(
        user_id
    )

    if not object_id:
        return None

    return users.find_one({
        "_id": object_id
    })


# =========================================================
# CASE ID GENERATOR
# =========================================================

def generate_case_id():

    year = datetime.utcnow().strftime(
        "%Y"
    )

    last_case = cases.find_one(
        {
            "case_id": {
                "$regex":
                    f"^LE-{year}-"
            }
        },
        sort=[
            (
                "created_at",
                -1
            )
        ]
    )

    if not last_case:

        number = 1

    else:

        try:

            old_case_id = last_case.get(
                "case_id",
                ""
            )

            last_number = int(
                old_case_id.split("-")[-1]
            )

            number = last_number + 1

        except Exception:

            number = (
                cases.count_documents({})
                + 1
            )

    return (
        f"LE-{year}-{number:04d}"
    )


# =========================================================
# ADMIN LOGIN
# =========================================================

@admin.route(
    "/login",
    methods=["GET", "POST"]
)
def admin_login():

    if is_admin_logged_in():

        return redirect(
            url_for(
                "admin.dashboard"
            )
        )

    if request.method == "GET":

        return render_template(
            "admin/admin-login.html"
        )

    username = request.form.get(
        "username",
        ""
    ).strip()

    password = request.form.get(
        "password",
        ""
    )

    if not username:

        return render_template(
            "admin/admin-login.html",
            error="Please enter username."
        )

    if not password:

        return render_template(
            "admin/admin-login.html",
            error="Please enter password."
        )

    admin_username = os.getenv(
        "ADMIN_USERNAME",
        "admin"
    )

    admin_password = os.getenv(
        "ADMIN_PASSWORD",
        "Admin@12345"
    )

    if (
        username == admin_username
        and
        password == admin_password
    ):

        session["admin_logged_in"] = True
        session["admin_username"] = username

        return redirect(
            url_for(
                "admin.dashboard"
            )
        )

    return render_template(
        "admin/admin-login.html",
        error="Invalid username or password."
    )


# =========================================================
# ADMIN LOGOUT
# =========================================================

@admin.route(
    "/logout"
)
def admin_logout():

    session.pop(
        "admin_logged_in",
        None
    )

    session.pop(
        "admin_username",
        None
    )

    response = redirect(
        url_for(
            "admin.admin_login"
        )
    )
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


# =========================================================
# DASHBOARD
# =========================================================

@admin.route("/")
@admin.route("/dashboard")
def dashboard():

    if not is_admin_logged_in():

        return admin_login_redirect()

    total_clients = users.count_documents({})

    total_appointments = (
        appointments.count_documents({})
    )

    total_cases = cases.count_documents({})

    total_messages = (
        contacts.count_documents({})
    )

    notification_count = (
        get_admin_notification_count()
    )

    unread_messages = (
        get_unread_messages_count()
    )

    pending_appointments = (
        get_pending_appointments_count()
    )

    recent_appointments = list(
        appointments.find()
        .sort(
            "created_at",
            -1
        )
        .limit(5)
    )

    recent_cases = list(
        cases.find()
        .sort(
            "created_at",
            -1
        )
        .limit(5)
    )

    recent_messages = list(
        contacts.find()
        .sort(
            "created_at",
            -1
        )
        .limit(5)
    )

    today = datetime.now().strftime("%Y-%m-%d")

    todays_hearings = list(
        hearings.find({
            "hearing_date": today
        })
        .sort(
            "hearing_time",
            1
        )
    )

    todays_appointments = list(
        appointments.find({
            "appointment_date": today
        })
        .sort(
            "appointment_time",
            1
        )
    )

    # -----------------------------------------------------
    # MONTHLY APPOINTMENTS
    # -----------------------------------------------------

    monthly_appointments = []

    current_year = datetime.utcnow().year

    for month in range(1, 13):

        start_date = datetime(
            current_year,
            month,
            1
        )

        if month == 12:

            next_month = datetime(
                current_year + 1,
                1,
                1
            )

        else:

            next_month = datetime(
                current_year,
                month + 1,
                1
            )

        count = appointments.count_documents({

            "created_at": {
                "$gte":
                    start_date,

                "$lt":
                    next_month
            }

        })

        monthly_appointments.append(
            count
        )

    # -----------------------------------------------------
    # APPOINTMENT STATUS
    # -----------------------------------------------------

    appointment_status = {
        "pending": appointments.count_documents({
            "status": "Pending"
        }),
        "approved": appointments.count_documents({
            "status": "Approved"
        }),
        "rejected": appointments.count_documents({
            "status": "Rejected"
        }),
        "completed": appointments.count_documents({
            "status": "Completed"
        })
    }

    # -----------------------------------------------------
    # CASE STATUS
    # -----------------------------------------------------

    case_status = {
        "active": cases.count_documents({
            "status": "Active"
        }),
        "pending": cases.count_documents({
            "status": "Pending"
        }),
        "closed": cases.count_documents({
            "status": {
                "$in": ["Closed", "Won", "Lost"]
            }
        }),
        "completed": cases.count_documents({
            "status": "Completed"
        })
    }

    # -----------------------------------------------------
    # CASE TYPES
    # -----------------------------------------------------

    case_types = [

        cases.count_documents({
            "case_type":
                "Criminal"
        }),

        cases.count_documents({
            "case_type":
                "Family"
        }),

        cases.count_documents({
            "case_type":
                "Civil"
        }),

        cases.count_documents({
            "case_type":
                "Property"
        }),

        cases.count_documents({
            "case_type":
                "Corporate"
        }),

        cases.count_documents({
            "case_type":
                "Consumer"
        })
    ]

    return render_template(

        "admin/dashboard.html",

        total_clients=
            total_clients,

        total_appointments=
            total_appointments,

        total_cases=
            total_cases,

        total_messages=
            total_messages,

        notification_count=
            notification_count,

        unread_messages=
            unread_messages,

        pending_appointments=
            pending_appointments,

        recent_appointments=
            recent_appointments,

        recent_cases=
            recent_cases,

        recent_messages=
            recent_messages,

        todays_hearings=
            todays_hearings,

        todays_appointments=
            todays_appointments,

        monthly_appointments=
            monthly_appointments,

        case_types=
            case_types,

        appointment_status=
            appointment_status,

        case_status=
            case_status
    )


# =========================================================
# APPOINTMENTS PAGE
# =========================================================

@admin.route(
    "/appointments"
)
def admin_appointments():

    if not is_admin_logged_in():

        return admin_login_redirect()


    try:

        # ================================================
        # GET ALL APPOINTMENTS
        # ================================================

        all_appointments = list(

            appointments.find()
            .sort(
                "created_at",
                -1
            )

        )


        # Payment records are joined to appointments for the Generate Payment
        # action shown in the Appointment table.
        payment_records = {
            str(record.get("appointment_id", "")): record
            for record in payments.find()
        }


        # ================================================
        # TODAY DATE
        # ================================================

        today = datetime.now().strftime(
            "%Y-%m-%d"
        )


        # ================================================
        # DATE NORMALIZE FUNCTION
        # ================================================

        def normalize_appointment_date(
            date_value
        ):

            if not date_value:
                return ""


            # --------------------------------------------
            # DATETIME OBJECT
            # --------------------------------------------

            if isinstance(
                date_value,
                datetime
            ):

                return date_value.strftime(
                    "%Y-%m-%d"
                )


            # --------------------------------------------
            # STRING
            # --------------------------------------------

            date_string = str(
                date_value
            ).strip()


            # YYYY-MM-DD
            try:

                parsed_date = datetime.strptime(

                    date_string,

                    "%Y-%m-%d"

                )

                return parsed_date.strftime(
                    "%Y-%m-%d"
                )

            except ValueError:
                pass


            # DD-MM-YYYY
            try:

                parsed_date = datetime.strptime(

                    date_string,

                    "%d-%m-%Y"

                )

                return parsed_date.strftime(
                    "%Y-%m-%d"
                )

            except ValueError:
                pass


            # DD/MM/YYYY
            try:

                parsed_date = datetime.strptime(

                    date_string,

                    "%d/%m/%Y"

                )

                return parsed_date.strftime(
                    "%Y-%m-%d"
                )

            except ValueError:
                pass


            # YYYY/MM/DD
            try:

                parsed_date = datetime.strptime(

                    date_string,

                    "%Y/%m/%d"

                )

                return parsed_date.strftime(
                    "%Y-%m-%d"
                )

            except ValueError:
                pass


            # ISO DATETIME
            try:

                parsed_date = datetime.fromisoformat(

                    date_string.replace(
                        "Z",
                        "+00:00"
                    )

                )

                return parsed_date.strftime(
                    "%Y-%m-%d"
                )

            except ValueError:
                pass


            return date_string


        # ================================================
        # ADD CLIENT INFORMATION
        # ================================================

        prepared_appointments = []


        for appointment in all_appointments:


            appointment = dict(
                appointment
            )


            payment_record = payment_records.get(
                str(appointment.get("_id", "")),
                {}
            )
            appointment["payment_code"] = (
                appointment.get("payment_code")
                or payment_record.get("payment_code")
            )
            appointment["payment_status"] = (
                payment_record.get("status")
                or appointment.get("payment_status")
                or "Not Required"
            )
            appointment["payment_amount"] = (
                appointment.get("payment_amount")
                or payment_record.get("amount")
                or 0
            )
            normalized_payment_status = str(
                appointment.get("payment_status", "")
            ).strip().lower()
            appointment["payment_is_paid"] = normalized_payment_status == "paid"
            appointment_payment_method = (
                appointment.get("payment_method")
                or payment_record.get("payment_method")
                or ""
            )
            appointment["payment_is_cash_pending"] = (
                str(appointment_payment_method).lower() == "cash"
                and normalized_payment_status in {"pending", "cash pending"}
            )
            appointment["payment_is_generated"] = bool(
                appointment.get("payment_code")
                or normalized_payment_status in {"generated", "pending", "cash pending", "paid"}
            )


            # ============================================
            # USER ID
            # ============================================

            user_id = appointment.get(
                "user_id"
            )


            client = None


            client_object_id = to_object_id(
                user_id
            )


            if client_object_id:

                client = users.find_one({

                    "_id":
                        client_object_id

                })


            # ============================================
            # CLIENT NAME
            # ============================================

            appointment["full_name"] = (

                appointment.get(
                    "full_name"
                )

                or

                appointment.get(
                    "client_name"
                )

                or

                (

                    client.get(
                        "full_name"
                    )

                    if client

                    else ""

                )

                or

                "Unknown Client"

            )


            # ============================================
            # MOBILE
            # ============================================

            appointment["mobile"] = (

                appointment.get(
                    "mobile"
                )

                or

                appointment.get(
                    "phone"
                )

                or

                (

                    client.get(
                        "mobile"
                    )

                    if client

                    else ""

                )

                or

                ""

            )


            # ============================================
            # EMAIL
            # ============================================

            appointment["email"] = (

                appointment.get(
                    "email"
                )

                or

                (

                    client.get(
                        "email"
                    )

                    if client

                    else ""

                )

                or

                ""

            )


            # ============================================
            # DEFAULT STATUS
            # ============================================

            if not appointment.get(
                "status"
            ):

                appointment["status"] = (
                    "Pending"
                )


            # ============================================
            # NORMALIZE APPOINTMENT DATE
            # IMPORTANT
            # ============================================

            original_date = appointment.get(
                "appointment_date",
                ""
            )


            normalized_date = (
                normalize_appointment_date(
                    original_date
                )
            )


            appointment[
                "appointment_date"
            ] = normalized_date


            # ============================================
            # CONVERT ID
            # ============================================

            appointment["_id"] = str(

                appointment["_id"]

            )


            prepared_appointments.append(

                appointment

            )


        # ================================================
        # COUNTS
        # ================================================

        total_count = len(
            prepared_appointments
        )


        # ================================================
        # TODAY COUNT
        # ================================================

        today_count = sum(

            1

            for appointment
            in prepared_appointments

            if appointment.get(
                "appointment_date",
                ""
            ) == today

        )


        # ================================================
        # PENDING COUNT
        # ================================================

        pending_count = sum(

            1

            for appointment
            in prepared_appointments

            if appointment.get(
                "status",
                "Pending"
            ) == "Pending"

        )


        # ================================================
        # APPROVED COUNT
        # ================================================

        approved_count = sum(

            1

            for appointment
            in prepared_appointments

            if appointment.get(
                "status"
            ) == "Approved"

        )


        # ================================================
        # REJECTED COUNT
        # ================================================

        rejected_count = sum(

            1

            for appointment
            in prepared_appointments

            if appointment.get(
                "status"
            ) == "Rejected"

        )


        # ================================================
        # COMPLETED COUNT
        # ================================================

        completed_count = sum(

            1

            for appointment
            in prepared_appointments

            if appointment.get(
                "status"
            ) == "Completed"

        )


        # ================================================
        # DEBUG
        # ================================================

        print(
            "================================"
        )

        print(
            "TODAY:",
            today
        )

        print(
            "TODAY COUNT:",
            today_count
        )

        print(
            "APPOINTMENT DATES:"
        )


        for appointment in prepared_appointments:

            print(

                appointment.get(
                    "appointment_date"
                )

            )


        print(
            "================================"
        )


        # ================================================
        # RENDER
        # ================================================

        return render_template(

            "admin/admin_appointments.html",

            appointments=
                prepared_appointments,

            total_count=
                total_count,

            today_count=
                today_count,

            pending_count=
                pending_count,

            approved_count=
                approved_count,

            rejected_count=
                rejected_count,

            completed_count=
                completed_count,

            notification_count=
                get_admin_notification_count(),

            unread_messages=
                get_unread_messages_count(),

            pending_appointments=
                pending_count

        )


    except Exception as e:


        print(
            "APPOINTMENTS PAGE ERROR:",
            e
        )


        return render_template(

            "admin/admin_appointments.html",

            appointments=[],

            total_count=0,

            today_count=0,

            pending_count=0,

            approved_count=0,

            rejected_count=0,

            completed_count=0,

            notification_count=0,

            unread_messages=0,

            pending_appointments=0

        )

# =========================================================
# UPDATE APPOINTMENT STATUS
# =========================================================

@admin.route(
    "/api/appointments/<appointment_id>/status",
    methods=["POST"]
)
def update_appointment_status_api(
    appointment_id
):

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message":
                "Unauthorized access."
        }), 401

    try:

        appointment_object_id = (
            to_object_id(
                appointment_id
            )
        )

        if not appointment_object_id:

            return jsonify({
                "success": False,
                "message":
                    "Invalid appointment ID."
            }), 400

        data = (
            request.get_json(
                silent=True
            )
            or
            {}
        )

        new_status = str(
            data.get(
                "status",
                ""
            )
        ).strip()

        allowed_statuses = [
            "Approved",
            "Rejected",
            "Completed"
        ]

        if new_status not in allowed_statuses:

            return jsonify({
                "success": False,
                "message":
                    "Invalid appointment status."
            }), 400

        appointment = appointments.find_one({
            "_id":
                appointment_object_id
        })

        if not appointment:

            return jsonify({
                "success": False,
                "message":
                    "Appointment not found."
            }), 404

        current_status = appointment.get(
            "status",
            "Pending"
        )

        if current_status == "Pending":

            if new_status not in [
                "Approved",
                "Rejected"
            ]:

                return jsonify({
                    "success": False,
                    "message":
                        "Pending appointment can only be Approved or Rejected."
                }), 400

        elif current_status == "Approved":

            if new_status != "Completed":

                return jsonify({
                    "success": False,
                    "message":
                        "Approved appointment can only be marked Completed."
                }), 400

        else:

            return jsonify({
                "success": False,
                "message":
                    f"{current_status} appointment cannot be changed."
            }), 400

        now = datetime.utcnow()

        appointments.update_one(

            {
                "_id":
                    appointment_object_id
            },

            {
                "$set": {

                    "status":
                        new_status,

                    "updated_at":
                        now
                }
            }
        )

        user_id = appointment.get(
            "user_id"
        )

        client_object_id = to_object_id(
            user_id
        )

        appointment_date = appointment.get(
            "appointment_date",
            ""
        )

        appointment_time = appointment.get(
            "appointment_time",
            ""
        )

        client = None


        if client_object_id:

            client = users.find_one({
                "_id":
                    client_object_id
            })

        client_name = (

    appointment.get(
        "full_name"
    )

    or

    appointment.get(
        "client_name"
    )

    or

    get_client_name(
        client
    )

    or

    "Client"

)
        # -------------------------------------------------
        # NOTIFICATION CONTENT
        # -------------------------------------------------

        if new_status == "Approved":

            title = (
                "Appointment Approved"
            )

            message = (
                f"Your appointment for "
                f"{appointment_date} at "
                f"{appointment_time} "
                f"has been approved."
            )

        elif new_status == "Rejected":

            title = (
                "Appointment Rejected"
            )

            message = (
                f"Your appointment for "
                f"{appointment_date} at "
                f"{appointment_time} "
                f"has been rejected."
            )

        else:

            title = (
                "Appointment Completed"
            )

            message = (
                f"Your appointment for "
                f"{appointment_date} at "
                f"{appointment_time} "
                f"has been marked as completed."
            )

        # -------------------------------------------------
        # CLIENT NOTIFICATION
        # -------------------------------------------------

        if client_object_id:

            notifications.insert_one({

                "user_id":
                    client_object_id,

                "recipient_user_id":
                    client_object_id,

                "client_name":
                    client_name,

                "appointment_id":
                    appointment_object_id,

                "title":
                    title,

                "message":
                    message,

                "type":
                    "Appointment",

                "related_to":
                    (
                        f"{appointment_date} "
                        f"{appointment_time}"
                    ),

                "status":
                    "unread",

                "sender":
                    "admin",

                "created_at":
                    now,

                "updated_at":
                    now
            })

        # -------------------------------------------------
        # ADMIN HISTORY
        # -------------------------------------------------

        notifications.insert_one({

            "user_id":
                "admin",

            "recipient_user_id":
                client_object_id,

            "client_name":
                client_name,

            "appointment_id":
                appointment_object_id,

            "title":
                f"Appointment {new_status}",

            "message":
                (
                    f"Appointment status "
                    f"changed from "
                    f"{current_status} "
                    f"to {new_status}."
                ),

            "type":
                "Appointment",

            "related_to":
                (
                    f"{appointment_date} "
                    f"{appointment_time}"
                ),

            "status":
                "unread",

            "sender":
                "system",

            "created_at":
                now,

            "updated_at":
                now
        })

        return jsonify({

            "success":
                True,

            "message":
                (
                    f"Appointment marked "
                    f"as {new_status}."
                ),

            "status":
                new_status
        })

    except Exception as e:

        print(
            "APPOINTMENT STATUS ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message":
                "Unable to update appointment."
        }), 500


# =========================================================
# DELETE APPOINTMENT
# =========================================================

@admin.route(
    "/api/appointments/<appointment_id>",
    methods=["DELETE"]
)
def delete_appointment(
    appointment_id
):

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message":
                "Unauthorized access."
        }), 401

    try:

        object_id = to_object_id(
            appointment_id
        )

        if not object_id:

            return jsonify({
                "success": False,
                "message":
                    "Invalid appointment ID."
            }), 400

        result = appointments.delete_one({
            "_id":
                object_id
        })

        if result.deleted_count == 0:

            return jsonify({
                "success": False,
                "message":
                    "Appointment not found."
            }), 404

        notifications.delete_many({
            "appointment_id":
                object_id
        })

        return jsonify({
            "success": True,
            "message":
                "Appointment deleted successfully."
        })

    except Exception as e:

        print(
            "DELETE APPOINTMENT ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message":
                "Unable to delete appointment."
        }), 500


# =========================================================
# CASES PAGE
# =========================================================

@admin.route(
    "/cases"
)
def admin_cases():
    if not is_admin_logged_in():
        return admin_login_redirect()

    try:
        # -------------------------------------------------
        # SHOW ONLY NON-ARCHIVED CASES
        # Deleted/archived cases remain in MongoDB so that
        # Reports can keep the complete historical record.
        # -------------------------------------------------
        visible_case_filter = {
            "is_deleted": {
                "$ne": True
            }
        }

        all_cases = list(
            cases.find(visible_case_filter)
            .sort("created_at", -1)
        )

        clients = list(
            users.find({
                "role": {
                    "$ne": "admin"
                }
            }).sort(
                "full_name",
                1
            )
        )

        upcoming_hearings = get_upcoming_hearings()

        return render_template(
            "admin/admin_cases.html",
            cases=all_cases,
            clients=clients,
            total_cases=cases.count_documents(
                visible_case_filter
            ),
            active_cases=cases.count_documents({
                **visible_case_filter,
                "status": "Active"
            }),
            pending_cases=cases.count_documents({
                **visible_case_filter,
                "status": "Pending"
            }),
            hearing_cases=cases.count_documents({
                **visible_case_filter,
                "status": "Hearing"
            }),
            closed_cases=cases.count_documents({
                **visible_case_filter,
                "status": {
                    "$in": [
                        "Closed",
                        "Won",
                        "Lost"
                    ]
                }
            }),
            upcoming_hearings=upcoming_hearings,
            upcoming_hearing_count=len(upcoming_hearings),
            upcoming_count=len(upcoming_hearings),
            pending_appointments=get_pending_appointments_count(),
            unread_messages=get_unread_messages_count(),
            notification_count=get_admin_notification_count()
        )

    except Exception as e:

        print(
            "CASES PAGE ERROR:",
            e
        )

        return render_template(
            "admin/admin_cases.html",
            cases=[],
            clients=[],
            total_cases=0,
            active_cases=0,
            pending_cases=0,
            hearing_cases=0,
            closed_cases=0,
            upcoming_hearings=[],
            upcoming_hearing_count=0,
            upcoming_count=0,
            pending_appointments=0,
            unread_messages=0,
            notification_count=0,
            error="Unable to load cases."
        )


# =========================================================
# GET CASE
# =========================================================

@admin.route(
    "/api/cases/<case_id>",
    methods=["GET"]
)
def get_case(case_id):

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message":
                "Unauthorized access."
        }), 401

    try:

        object_id = to_object_id(
            case_id
        )

        if not object_id:

            return jsonify({
                "success": False,
                "message":
                    "Invalid case ID."
            }), 400

        case = cases.find_one({
            "_id":
                object_id
        })

        if not case:

            return jsonify({
                "success": False,
                "message":
                    "Case not found."
            }), 404

        case["_id"] = str(
            case["_id"]
        )

        for field in [
            "client_id",
            "user_id"
        ]:

            if isinstance(
                case.get(field),
                ObjectId
            ):

                case[field] = str(
                    case[field]
                )

        for field in [
            "created_at",
            "updated_at"
        ]:

            if isinstance(
                case.get(field),
                datetime
            ):

                case[field] = (
                    case[field].isoformat()
                )

        return jsonify({
            "success":
                True,
            "case":
                case
        })

    except Exception as e:

        print(
            "GET CASE ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message":
                "Unable to load case."
        }), 500


# =========================================================
# CASE DUPLICATE CHECK
# =========================================================

@admin.route(
    "/api/cases/check-duplicate",
    methods=["GET"]
)
def check_duplicate_case():

    if not is_admin_logged_in():

        return jsonify({
            "exists":
                False,
            "message":
                "Unauthorized access."
        }), 401

    try:

        client_id = request.args.get(
            "client_id",
            ""
        ).strip()

        case_number = request.args.get(
            "case_number",
            ""
        ).strip()

        exclude_id = request.args.get(
            "exclude_id",
            ""
        ).strip()

        if (
            not client_id
            or
            not case_number
        ):

            return jsonify({
                "exists":
                    False
            })

        client_object_id = to_object_id(
            client_id
        )

        if not client_object_id:

            return jsonify({
                "exists":
                    False
            })

        query = {

            "$or": [

                {
                    "client_id":
                        client_object_id
                },

                {
                    "client_id":
                        str(
                            client_object_id
                        )
                },

                {
                    "user_id":
                        client_object_id
                },

                {
                    "user_id":
                        str(
                            client_object_id
                        )
                }

            ],

            "case_number":
                case_number
        }

        exclude_object_id = to_object_id(
            exclude_id
        )

        if exclude_object_id:

            query["_id"] = {
                "$ne":
                    exclude_object_id
            }

        existing = cases.find_one(
            query
        )

        return jsonify({
            "exists":
                existing is not None
        })

    except Exception as e:

        print(
            "CASE DUPLICATE ERROR:",
            e
        )

        return jsonify({
            "exists":
                False
        }), 500


# =========================================================
# CASE VALIDATION
# =========================================================

def validate_case_data(
    data,
    exclude_case_id=None
):

    client_id = str(
        data.get(
            "client_id",
            ""
        )
    ).strip()

    case_title = str(
        data.get(
            "case_title",
            ""
        )
    ).strip()

    case_number = str(
        data.get(
            "case_number",
            ""
        )
    ).strip()

    case_type = str(
        data.get(
            "case_type",
            ""
        )
    ).strip()

    court = str(
        data.get(
            "court",
            ""
        )
    ).strip()

    court_number = str(
        data.get(
            "court_number",
            ""
        )
    ).strip()

    filing_date = str(
        data.get(
            "filing_date",
            ""
        )
    ).strip()

    next_hearing = str(
        data.get(
            "next_hearing",
            ""
        )
    ).strip()

    hearing_time = str(
        data.get(
            "hearing_time",
            ""
        )
    ).strip()

    status = str(
        data.get(
            "status",
            "Pending"
        )
    ).strip()

    opponent = str(
        data.get(
            "opponent",
            ""
        )
    ).strip()

    opponent_advocate = str(
        data.get(
            "opponent_advocate",
            ""
        )
    ).strip()

    description = str(
        data.get(
            "description",
            ""
        )
    ).strip()

    if not client_id:

        return (
            None,
            "Please select a client."
        )

    client_object_id = to_object_id(
        client_id
    )

    if not client_object_id:

        return (
            None,
            "Invalid client."
        )

    if not case_title:

        return (
            None,
            "Case title is required."
        )

    if not case_type:

        return (
            None,
            "Case type is required."
        )

    if len(case_title) > 200:

        return (
            None,
            "Case title cannot exceed 200 characters."
        )

    if len(case_number) > 50:

        return (
            None,
            "Case number cannot exceed 50 characters."
        )

    if case_number:

        if not all(
            character.isalnum()
            or
            character in "/-. "
            for character in case_number
        ):

            return (
                None,
                "Invalid characters in case number."
            )

        duplicate_query = {

            "$or": [

                {
                    "client_id":
                        client_object_id
                },

                {
                    "client_id":
                        str(
                            client_object_id
                        )
                },

                {
                    "user_id":
                        client_object_id
                },

                {
                    "user_id":
                        str(
                            client_object_id
                        )
                }

            ],

            "case_number":
                case_number
        }

        if exclude_case_id:

            duplicate_query["_id"] = {
                "$ne":
                    exclude_case_id
            }

        if cases.find_one(
            duplicate_query
        ):

            return (
                None,
                "This case number already exists for the selected client."
            )

    filing_object = None
    hearing_object = None

    if filing_date:

        try:

            filing_object = datetime.strptime(
                filing_date,
                "%Y-%m-%d"
            )

        except ValueError:

            return (
                None,
                "Invalid filing date."
            )

    if next_hearing:

        try:

            hearing_object = datetime.strptime(
                next_hearing,
                "%Y-%m-%d"
            )

        except ValueError:

            return (
                None,
                "Invalid hearing date."
            )

    if (
        filing_object
        and
        hearing_object
    ):

        if hearing_object < filing_object:

            return (
                None,
                "Next hearing date cannot be earlier than filing date."
            )

    allowed_statuses = [
        "Pending",
        "Active",
        "Hearing",
        "Won",
        "Lost",
        "Closed"
    ]

    if status not in allowed_statuses:

        return (
            None,
            "Invalid case status."
        )

    client = users.find_one({
        "_id":
            client_object_id
    })

    if not client:

        return (
            None,
            "Client not found."
        )

    client_name = get_client_name(
        client
    )

    payload = {

        "client_id":
            client_object_id,

        "user_id":
            client_object_id,

        "client_name":
            client_name,

        "client_phone":
            get_client_phone(
                client
            ),

        "client_email":
            client.get(
                "email",
                ""
            ),

        "case_title":
            case_title,

        "case_number":
            case_number,

        "case_type":
            case_type,

        "court":
            court,

        "court_number":
            court_number,

        "filing_date":
            filing_date,

        "next_hearing":
            next_hearing,

        "hearing_time":
            hearing_time,

        "status":
            status,

        "opponent":
            opponent,

        "opponent_advocate":
            opponent_advocate,

        "description":
            description
    }

    return (
        payload,
        None
    )


# =========================================================
# CREATE CASE
# =========================================================

@admin.route(
    "/api/cases",
    methods=["POST"]
)
def create_case():

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message":
                "Unauthorized access."
        }), 401

    try:

        data = (
            request.get_json(
                silent=True
            )
            or
            {}
        )

        payload, error = (
            validate_case_data(
                data
            )
        )

        if error:

            return jsonify({
                "success": False,
                "message":
                    error
            }), 400

        now = datetime.utcnow()

        case_code = generate_case_id()

        payload["case_id"] = case_code

        payload["created_at"] = now

        payload["updated_at"] = now

        result = cases.insert_one(
            payload
        )

        # -------------------------------------------------
        # CREATE HEARING
        # -------------------------------------------------

        if payload.get(
            "next_hearing"
        ):

            hearings.insert_one({

                "user_id":
                    payload["client_id"],

                "client_id":
                    payload["client_id"],

                "case_id":
                    result.inserted_id,

                "case_code":
                    case_code,

                "case_title":
                    payload["case_title"],

                "client_name":
                    payload["client_name"],

                "hearing_date":
                    payload["next_hearing"],

                "hearing_time":
                    payload["hearing_time"],

                "court":
                    payload["court"],

                "court_number":
                    payload["court_number"],

                "purpose":
                    "Next Hearing",

                "status":
                    "Scheduled",

                "notes":
                    "",

                "created_at":
                    now,

                "updated_at":
                    now
            })

        # -------------------------------------------------
        # CLIENT NOTIFICATION
        # -------------------------------------------------

        notifications.insert_one({

            "user_id":
                payload["client_id"],

            "recipient_user_id":
                payload["client_id"],

            "client_name":
                payload["client_name"],

            "case_id":
                result.inserted_id,

            "title":
                "New Case Added",

            "message":
                (
                    f"A new case "
                    f"'{payload['case_title']}' "
                    f"({case_code}) "
                    f"has been added to your profile."
                ),

            "type":
                "Case",

            "related_to":
                case_code,

            "status":
                "unread",

            "sender":
                "admin",

            "created_at":
                now,

            "updated_at":
                now
        })

        # -------------------------------------------------
        # ADMIN NOTIFICATION
        # -------------------------------------------------

        notifications.insert_one({

            "user_id":
                "admin",

            "recipient_user_id":
                payload["client_id"],

            "client_name":
                payload["client_name"],

            "case_id":
                result.inserted_id,

            "title":
                "New Case Created",

            "message":
                (
                    f"Case {case_code} "
                    f"has been created for "
                    f"{payload['client_name']}."
                ),

            "type":
                "Case",

            "related_to":
                case_code,

            "status":
                "unread",

            "sender":
                "system",

            "created_at":
                now,

            "updated_at":
                now
        })

        return jsonify({

            "success":
                True,

            "message":
                "Case added successfully.",

            "case_id":
                str(
                    result.inserted_id
                ),

            "case_code":
                case_code

        }), 201

    except Exception as e:

        print(
            "CREATE CASE ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message":
                "Unable to create case."
        }), 500


# =========================================================
# UPDATE CASE
# =========================================================

@admin.route(
    "/api/cases/<case_id>",
    methods=["PUT"]
)
def update_case(case_id):

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message":
                "Unauthorized access."
        }), 401

    try:

        object_id = to_object_id(
            case_id
        )

        if not object_id:

            return jsonify({
                "success": False,
                "message":
                    "Invalid case ID."
            }), 400

        existing_case = cases.find_one({
            "_id":
                object_id
        })

        if not existing_case:

            return jsonify({
                "success": False,
                "message":
                    "Case not found."
            }), 404

        data = (
            request.get_json(
                silent=True
            )
            or
            {}
        )

        payload, error = (
            validate_case_data(
                data,
                exclude_case_id=
                    object_id
            )
        )

        if error:

            return jsonify({
                "success": False,
                "message":
                    error
            }), 400

        now = datetime.utcnow()

        case_code = existing_case.get(
            "case_id",
            f"LE-{datetime.utcnow().year}-0000"
        )

        payload["case_id"] = case_code

        payload["created_at"] = (
            existing_case.get(
                "created_at",
                now
            )
        )

        payload["updated_at"] = now

        cases.update_one(

            {
                "_id":
                    object_id
            },

            {
                "$set":
                    payload
            }
        )

        # -------------------------------------------------
        # HEARING SYNC
        # -------------------------------------------------
        #
        # Hearing is managed from CASE UPDATE.
        # Only the current scheduled/rescheduled hearing is
        # updated or removed. Completed/cancelled hearings
        # remain as history.
        #
        scheduled_hearing = hearings.find_one(
            {
                "$or": [
                    {"case_id": object_id},
                    {"case_id": str(object_id)}
                ],
                "status": {
                    "$in": ["Scheduled", "Rescheduled"]
                }
            },
            sort=[("hearing_date", 1), ("hearing_time", 1)]
        )

        if payload.get("next_hearing"):

            hearing_data = {
                "user_id": payload["client_id"],
                "client_id": payload["client_id"],
                "case_id": object_id,
                "case_code": case_code,
                "case_number": payload.get("case_number", ""),
                "case_title": payload["case_title"],
                "client_name": payload["client_name"],
                "hearing_date": payload["next_hearing"],
                "hearing_time": payload.get("hearing_time", ""),
                "court": payload.get("court", ""),
                "court_number": payload.get("court_number", ""),
                "purpose": "Next Hearing",
                "status": "Scheduled",
                "notes": "",
                "updated_at": now
            }

            if scheduled_hearing:
                hearings.update_one(
                    {
                        "_id": scheduled_hearing["_id"]
                    },
                    {
                        "$set": hearing_data
                    }
                )
            else:
                hearing_data["created_at"] = now
                hearings.insert_one(
                    hearing_data
                )

        elif scheduled_hearing:

            hearings.delete_one(
                {
                    "_id": scheduled_hearing["_id"]
                }
            )

        # -------------------------------------------------
        # CLIENT NOTIFICATION
        # -------------------------------------------------

        notifications.insert_one({

            "user_id":
                payload["client_id"],

            "recipient_user_id":
                payload["client_id"],

            "client_name":
                payload["client_name"],

            "case_id":
                object_id,

            "title":
                "Case Updated",

            "message":
                (
                    f"Your case "
                    f"'{payload['case_title']}' "
                    f"has been updated."
                ),

            "type":
                "Case",

            "related_to":
                case_code,

            "status":
                "unread",

            "sender":
                "admin",

            "created_at":
                now,

            "updated_at":
                now
        })

        # -------------------------------------------------
        # ADMIN NOTIFICATION
        # -------------------------------------------------

        notifications.insert_one({

            "user_id":
                "admin",

            "recipient_user_id":
                payload["client_id"],

            "client_name":
                payload["client_name"],

            "case_id":
                object_id,

            "title":
                "Case Updated",

            "message":
                (
                    f"Case {case_code} "
                    f"has been updated "
                    f"for {payload['client_name']}."
                ),

            "type":
                "Case",

            "related_to":
                case_code,

            "status":
                "unread",

            "sender":
                "system",

            "created_at":
                now,

            "updated_at":
                now
        })

        return jsonify({

            "success":
                True,

            "message":
                "Case updated successfully."

        })

    except Exception as e:

        print(
            "UPDATE CASE ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message":
                "Unable to update case."
        }), 500


# =========================================================
# DELETE CASE
# =========================================================

@admin.route(
    "/api/cases/<case_id>",
    methods=["DELETE"]
)
def delete_case(case_id):

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message":
                "Unauthorized access."
        }), 401

    try:

        object_id = to_object_id(
            case_id
        )

        if not object_id:

            return jsonify({
                "success": False,
                "message":
                    "Invalid case ID."
            }), 400

        case = cases.find_one({
            "_id":
                object_id
        })

        if not case:

            return jsonify({
                "success": False,
                "message":
                    "Case not found."
            }), 404

        client_id = (
            case.get("client_id")
            or
            case.get("user_id")
        )

        # -------------------------------------------------
        # ARCHIVE CASE INSTEAD OF HARD DELETE
        # -------------------------------------------------
        # The case disappears from the Cases page, but the
        # original case record stays in MongoDB so Reports,
        # hearings, documents and historical information remain
        # available.
        # -------------------------------------------------

        now = datetime.utcnow()

        result = cases.update_one(
            {
                "_id": object_id
            },
            {
                "$set": {
                    "is_deleted": True,
                    "deleted_at": now,
                    "status": "Archived",
                    "updated_at": now
                }
            }
        )

        if result.matched_count == 0:

            return jsonify({
                "success": False,
                "message":
                    "Case could not be deleted."
            }), 500

        # -------------------------------------------------
        # KEEP RELATED DATA
        # -------------------------------------------------
        # Do NOT delete hearings, documents, appointments or
        # notification history. They are part of the case record.
        # -------------------------------------------------

        # -------------------------------------------------
        # CLIENT NOTIFICATION
        # -------------------------------------------------

        client_object_id = to_object_id(
            client_id
        )

        if client_object_id:

            client = users.find_one({
                "_id": client_object_id
            })

            notifications.insert_one({
                "user_id":
                    client_object_id,

                "recipient_user_id":
                    client_object_id,

                "client_name":
                    get_client_name(
                        client
                    ),

                "case_id":
                    object_id,

                "title":
                    "Case Removed",

                "message":
                    (
                        f"Case "
                        f"'{case.get('case_title', '')}' "
                        f"has been removed from your active cases."
                    ),

                "type":
                    "Case",

                "related_to":
                    case.get(
                        "case_id",
                        ""
                    ),

                "status":
                    "unread",

                "sender":
                    "admin",

                "created_at":
                    now,

                "updated_at":
                    now
            })

        return jsonify({
            "success":
                True,
            "message":
                "Case deleted successfully."
        })

    except Exception as e:

        print(
            "DELETE CASE ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message":
                "Unable to delete case."
        }), 500


# =========================================================
# CLIENTS PAGE
# =========================================================

@admin.route(
    "/clients"
)
def admin_clients():

    if not is_admin_logged_in():

        return admin_login_redirect()

    all_users = list(
        users.find()
        .sort(
            "_id",
            -1
        )
    )

    clients_data = []

    now = datetime.utcnow()

    total_clients = 0
    active_clients = 0
    clients_with_cases = 0
    new_clients = 0

    for user in all_users:

        user_id = user["_id"]

        case_count = cases.count_documents({

            "$or": [

                {
                    "client_id":
                        user_id
                },

                {
                    "client_id":
                        str(
                            user_id
                        )
                },

                {
                    "user_id":
                        user_id
                },

                {
                    "user_id":
                        str(
                            user_id
                        )
                }

            ]

        })

        created_at = user.get(
            "created_at"
        )

        joined = ""

        if isinstance(
            created_at,
            datetime
        ):

            joined = created_at.strftime(
                "%Y-%m-%d"
            )

            if (
                created_at.month
                ==
                now.month
                and
                created_at.year
                ==
                now.year
            ):

                new_clients += 1

        elif created_at:

            joined = str(
                created_at
            )

        updated_at = user.get(
            "updated_at"
        )

        updated = ""

        if isinstance(
            updated_at,
            datetime
        ):

            updated = updated_at.isoformat()

        elif updated_at:

            updated = str(
                updated_at
            )

        status = user.get(
            "status",
            "Active"
        )

        if not status:

            status = "Active"

        total_clients += 1

        if (
            str(status).lower()
            ==
            "active"
        ):

            active_clients += 1

        if case_count > 0:

            clients_with_cases += 1

        clients_data.append({

            "id":
                str(user_id),

            "name":
                get_client_name(
                    user
                ),

            "email":
                user.get(
                    "email",
                    ""
                ),

            "phone":
                get_client_phone(
                    user
                ),

            "alternate_phone":
                user.get(
                    "alternate_phone",
                    ""
                ),

            "city":
                user.get(
                    "city",
                    ""
                ),

            "state":
                user.get(
                    "state",
                    ""
                ),

            "address":
                user.get(
                    "address",
                    ""
                ),

            "dob":
                user.get(
                    "dob",
                    ""
                ),

            "gender":
                user.get(
                    "gender",
                    ""
                ),

            "status":
                status,

            "case_count":
                case_count,

            "joined":
                joined,

            "updated":
                updated
        })

    return render_template(

        "admin/admin_clients.html",

        clients=
            clients_data,

        total_clients=
            total_clients,

        active_clients=
            active_clients,

        clients_with_cases=
            clients_with_cases,

        new_clients=
            new_clients,

        notification_count=
            get_admin_notification_count(),

        unread_messages=
            get_unread_messages_count(),

        pending_appointments=
            get_pending_appointments_count()
    )

# =========================================================
# GET ALL REGISTERED CLIENTS
# FOR SEND NOTIFICATION DROPDOWN / CLIENT LIST
# =========================================================

@admin.route(
    "/api/clients",
    methods=["GET"]
)
def get_all_clients():

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message": "Unauthorized access."
        }), 401

    try:

        # =====================================================
        # GET ALL USERS EXCEPT ADMIN
        # =====================================================

        client_documents = list(
            users.find({
                "role": {
                    "$ne": "admin"
                }
            }).sort(
                "full_name",
                1
            )
        )


        client_list = []


        # =====================================================
        # PREPARE CLIENT DATA
        # =====================================================

        for client in client_documents:

            client_name = (
                client.get("full_name")
                or client.get("name")
                or client.get("username")
                or client.get("email")
                or "Client"
            )


            client_list.append({

                # MongoDB ID
                "id":
                    str(
                        client["_id"]
                    ),


                # Basic Information
                "name":
                    client_name,

                "full_name":
                    client.get(
                        "full_name",
                        ""
                    ),

                "email":
                    client.get(
                        "email",
                        ""
                    ),

                "mobile":
                    client.get(
                        "mobile",
                        ""
                    ),


                # Personal Information
                "dob":
                    client.get(
                        "dob",
                        ""
                    ),

                "gender":
                    client.get(
                        "gender",
                        ""
                    ),


                # Address Information
                "address":
                    client.get(
                        "address",
                        ""
                    ),

                "city":
                    client.get(
                        "city",
                        ""
                    ),

                "state":
                    client.get(
                        "state",
                        ""
                    ),


                # Account Information
                "status":
                    client.get(
                        "status",
                        "Active"
                    ),

                "registered_on":
                    str(
                        client.get(
                            "registered_on",
                            ""
                        )
                    ),

                "last_updated":
                    str(
                        client.get(
                            "last_updated",
                            ""
                        )
                    )

            })


        # =====================================================
        # DEBUG
        # =====================================================

        print(
            "REGISTERED CLIENTS FOR NOTIFICATION:",
            len(client_list)
        )


        # =====================================================
        # RETURN RESPONSE
        # =====================================================

        return jsonify({

            "success":
                True,

            "clients":
                client_list

        })


    except Exception as e:

        print(
            "GET ALL CLIENTS ERROR:",
            e
        )

        return jsonify({

            "success":
                False,

            "message":
                "Unable to load clients."

        }), 500


# =========================================================
# SINGLE CLIENT
# =========================================================

@admin.route(
    "/api/clients/<client_id>",
    methods=["GET"]
)
def get_client(client_id):

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message":
                "Unauthorized access."
        }), 401

    try:

        client_object_id = to_object_id(
            client_id
        )

        if not client_object_id:

            return jsonify({
                "success": False,
                "message":
                    "Invalid client ID."
            }), 400

        client = users.find_one({
            "_id":
                client_object_id
        })

        if not client:

            return jsonify({
                "success": False,
                "message":
                    "Client not found."
            }), 404

        client_cases = list(
            cases.find({

                "$or": [

                    {
                        "client_id":
                            client_object_id
                    },

                    {
                        "client_id":
                            str(
                                client_object_id
                            )
                    },

                    {
                        "user_id":
                            client_object_id
                    },

                    {
                        "user_id":
                            str(
                                client_object_id
                            )
                    }

                ]

            }).sort(
                "created_at",
                -1
            )
        )

        case_list = []

        for case in client_cases:

            case_list.append({

                "id":
                    case.get(
                        "case_id",
                        str(
                            case["_id"]
                        )
                    ),

                "title":
                    case.get(
                        "case_title",
                        "Case"
                    ),

                "type":
                    case.get(
                        "case_type",
                        ""
                    ),

                "status":
                    case.get(
                        "status",
                        "Pending"
                    )
            })

        created_at = client.get(
            "created_at"
        )

        updated_at = client.get(
            "updated_at"
        )

        if isinstance(
            created_at,
            datetime
        ):

            created_at = (
                created_at.isoformat()
            )

        elif created_at:

            created_at = str(
                created_at
            )

        else:

            created_at = ""

        if isinstance(
            updated_at,
            datetime
        ):

            updated_at = (
                updated_at.isoformat()
            )

        elif updated_at:

            updated_at = str(
                updated_at
            )

        else:

            updated_at = ""

        return jsonify({

            "success":
                True,

            "client": {

                "id":
                    str(
                        client["_id"]
                    ),

                "name":
                    get_client_name(
                        client
                    ),

                "email":
                    client.get(
                        "email",
                        ""
                    ),

                "phone":
                    get_client_phone(
                        client
                    ),

                "alternate_phone":
                    client.get(
                        "alternate_phone",
                        ""
                    ),

                "dob":
                    client.get(
                        "dob",
                        ""
                    ),

                "gender":
                    client.get(
                        "gender",
                        ""
                    ),

                "status":
                    client.get(
                        "status",
                        "Active"
                    ),

                "address":
                    client.get(
                        "address",
                        ""
                    ),

                "city":
                    client.get(
                        "city",
                        ""
                    ),

                "state":
                    client.get(
                        "state",
                        ""
                    ),

                "joined":
                    created_at,

                "updated":
                    updated_at,

                "cases":
                    case_list
            }
        })

    except Exception as e:

        print(
            "GET CLIENT ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message":
                "Unable to load client."
        }), 500


# =========================================================
# DOCUMENTS PAGE
# =========================================================

@admin.route(
    "/documents"
)
def admin_documents():

    if not is_admin_logged_in():

        return admin_login_redirect()

    raw_documents = list(
        documents.find()
        .sort(
            "uploaded_at",
            -1
        )
    )

    documents_data = []

    total_documents = 0
    pdf_documents = 0
    case_documents = 0
    monthly_documents = 0

    now = datetime.utcnow()

    for document in raw_documents:

        total_documents += 1

        file_name = (
            document.get("file_name")
            or
            document.get("filename")
            or
            document.get("name")
            or
            "Document"
        )

        extension = ""

        if "." in file_name:

            extension = (
                file_name
                .rsplit(
                    ".",
                    1
                )[-1]
                .lower()
            )

        if extension == "pdf":

            file_type = "PDF"

            pdf_documents += 1

        elif extension in [
            "doc",
            "docx"
        ]:

            file_type = "Word"

        elif extension in [
            "jpg",
            "jpeg",
            "png",
            "gif",
            "webp"
        ]:

            file_type = "Image"

        elif extension in [
            "xls",
            "xlsx",
            "csv"
        ]:

            file_type = "Excel"

        else:

            file_type = "Other"

        if document.get(
            "case_id"
        ):

            case_documents += 1

        client_name = document.get(
            "client_name",
            ""
        )

        if not client_name:

            user_id = document.get(
                "user_id"
            )

            client_object_id = to_object_id(
                user_id
            )

            if client_object_id:

                client = users.find_one({
                    "_id":
                        client_object_id
                })

                if client:

                    client_name = (
                        get_client_name(
                            client
                        )
                    )

        if not client_name:

            client_name = "Unknown Client"

        uploaded_at = document.get(
            "uploaded_at"
        )

        uploaded_string = ""

        if isinstance(
            uploaded_at,
            datetime
        ):

            uploaded_string = (
                uploaded_at.isoformat()
            )

            if (
                uploaded_at.month
                ==
                now.month
                and
                uploaded_at.year
                ==
                now.year
            ):

                monthly_documents += 1

        elif uploaded_at:

            uploaded_string = str(
                uploaded_at
            )

        try:

            file_size = int(
                document.get(
                    "size",
                    0
                )
            )

        except Exception:

            file_size = 0

        documents_data.append({

            "_id":
                str(
                    document["_id"]
                ),

            "name":
                file_name,

            "file_name":
                file_name,

            "client_name":
                client_name,

            "case_number":
                (
                    document.get(
                        "case_number"
                    )
                    or
                    document.get(
                        "case_code"
                    )
                    or
                    ""
                ),

            "case_title":
                document.get(
                    "case_title",
                    ""
                ),

            "file_type":
                file_type,

            "document_type":
                document.get(
                    "document_type",
                    "Other"
                ),

            "extension":
                extension,

            "size":
                file_size,

            "uploaded_at":
                uploaded_string
        })

    return render_template(

        "admin/admin_documents.html",

        documents=
            documents_data,

        clients=
            list(
                users.find().sort(
                    "full_name",
                    1
                )
            ),

        cases=
            list(
                cases.find().sort(
                    "created_at",
                    -1
                )
            ),

        total_documents=
            total_documents,

        pdf_documents=
            pdf_documents,

        case_documents=
            case_documents,

        monthly_documents=
            monthly_documents,

        notification_count=
            get_admin_notification_count(),

        unread_messages=
            get_unread_messages_count(),

        pending_appointments=
            get_pending_appointments_count()
    )


# =========================================================
# DOCUMENT PATH
# =========================================================

def resolve_document_path(
    document
):

    saved_file_path = document.get(
        "file_path"
    )

    stored_filename = document.get(
        "stored_filename"
    )

    if (
        saved_file_path
        and
        os.path.isfile(
            saved_file_path
        )
    ):

        return saved_file_path

    if stored_filename:

        upload_folder = os.path.join(
            os.getcwd(),
            "uploads"
        )

        possible_path = os.path.join(
            upload_folder,
            stored_filename
        )

        if os.path.isfile(
            possible_path
        ):

            return possible_path

    return None


# =========================================================
# PREVIEW DOCUMENT
# =========================================================

@admin.route(
    "/api/documents/<document_id>/preview",
    methods=["GET"]
)
def preview_document(
    document_id
):

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message":
                "Unauthorized access."
        }), 401

    try:

        object_id = to_object_id(
            document_id
        )

        if not object_id:

            return jsonify({
                "success": False,
                "message":
                    "Invalid document ID."
            }), 400

        document = documents.find_one({
            "_id":
                object_id
        })

        if not document:

            return jsonify({
                "success": False,
                "message":
                    "Document not found."
            }), 404

        file_path = resolve_document_path(
            document
        )

        if not file_path:

            return jsonify({
                "success": False,
                "message":
                    "Physical file not found."
            }), 404

        extension = os.path.splitext(
            file_path
        )[1].lower()

        mime_type = {

            ".pdf":
                "application/pdf",

            ".png":
                "image/png",

            ".jpg":
                "image/jpeg",

            ".jpeg":
                "image/jpeg",

            ".gif":
                "image/gif",

            ".webp":
                "image/webp",

            ".txt":
                "text/plain",

            ".doc":
                "application/msword",

            ".docx":
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

        }.get(
            extension,
            "application/octet-stream"
        )

        return send_file(

            file_path,

            mimetype=
                mime_type,

            as_attachment=
                False,

            download_name=(
                document.get(
                    "file_name"
                )
                or
                os.path.basename(
                    file_path
                )
            )
        )

    except Exception as e:

        print(
            "PREVIEW DOCUMENT ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message":
                "Unable to preview document."
        }), 500


# =========================================================
# DOWNLOAD DOCUMENT
# =========================================================

@admin.route(
    "/api/documents/<document_id>/download",
    methods=["GET"]
)
def download_document(
    document_id
):

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message":
                "Unauthorized access."
        }), 401

    try:

        object_id = to_object_id(
            document_id
        )

        if not object_id:

            return jsonify({
                "success": False,
                "message":
                    "Invalid document ID."
            }), 400

        document = documents.find_one({
            "_id":
                object_id
        })

        if not document:

            return jsonify({
                "success": False,
                "message":
                    "Document not found."
            }), 404

        file_path = resolve_document_path(
            document
        )

        if not file_path:

            return jsonify({
                "success": False,
                "message":
                    "Physical file not found."
            }), 404

        return send_file(

            file_path,

            as_attachment=
                True,

            download_name=(
                document.get(
                    "file_name"
                )
                or
                document.get(
                    "filename"
                )
                or
                os.path.basename(
                    file_path
                )
            )
        )

    except Exception as e:

        print(
            "DOWNLOAD DOCUMENT ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message":
                "Unable to download document."
        }), 500


# =========================================================
# DELETE DOCUMENT
# =========================================================

@admin.route(
    "/api/documents/<document_id>",
    methods=["DELETE"]
)
def delete_document(
    document_id
):

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message":
                "Unauthorized access."
        }), 401

    try:

        object_id = to_object_id(
            document_id
        )

        if not object_id:

            return jsonify({
                "success": False,
                "message":
                    "Invalid document ID."
            }), 400

        document = documents.find_one({
            "_id":
                object_id
        })

        if not document:

            return jsonify({
                "success": False,
                "message":
                    "Document not found."
            }), 404

        file_path = resolve_document_path(
            document
        )

        result = documents.delete_one({
            "_id":
                object_id
        })

        if result.deleted_count == 0:

            return jsonify({
                "success": False,
                "message":
                    "Document could not be deleted."
            }), 500

        if file_path:

            try:

                os.remove(
                    file_path
                )

            except Exception as file_error:

                print(
                    "FILE DELETE ERROR:",
                    file_error
                )

        notifications.delete_many({
            "document_id":
                object_id
        })

        return jsonify({
            "success":
                True,

            "message":
                "Document deleted successfully."
        })

    except Exception as e:

        print(
            "DELETE DOCUMENT ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message":
                "Unable to delete document."
        }), 500


# =========================================================
# HEARINGS PAGE
# =========================================================

@admin.route(
    "/hearings"
)
def admin_hearings():

    if not is_admin_logged_in():

        return admin_login_redirect()

    return render_template(

        "admin/admin_hearings.html",

        hearings=
            list(
                hearings.find()
                .sort(
                    [
                        (
                            "hearing_date",
                            1
                        ),
                        (
                            "hearing_time",
                            1
                        )
                    ]
                )
            ),

        clients=
            list(
                users.find().sort(
                    "full_name",
                    1
                )
            ),

        cases=
            list(
                cases.find().sort(
                    "created_at",
                    -1
                )
            ),

        notification_count=
            get_admin_notification_count(),

        unread_messages=
            get_unread_messages_count(),

        pending_appointments=
            get_pending_appointments_count()
    )


# =========================================================
# ADD HEARING
# =========================================================
#
# Hearings are created/updated from the CASE UPDATE screen.
# Manual hearing creation from /admin/hearings/add is disabled
# intentionally so that the Case -> Next Hearing fields remain
# the single source of truth.
#
@admin.route(
    "/hearings/add",
    methods=["POST"]
)
def add_hearing():

    if not is_admin_logged_in():
        return admin_login_redirect()

    return redirect(
        url_for(
            "admin.admin_hearings",
            error="Please add or update the hearing from the Case Update page."
        )
    )


# =========================================================
# AVAILABILITY CONSTANTS
# =========================================================

WEEK_DAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]

MIN_WORK_TIME = "09:00"

MAX_WORK_TIME = "19:00"

ALLOWED_SLOT_DURATIONS = [
    15,
    30,
    45,
    60,
    90
]

ALLOWED_ADVANCE_BOOKING = [
    7,
    15,
    30,
    60,
    90
]

ALLOWED_BUFFER_TIME = [
    0,
    10,
    15,
    30
]

ALLOWED_REMINDER = [
    1,
    6,
    24,
    48
]

ALLOWED_BLOCK_TYPES = [
    "Holiday",
    "Leave",
    "Personal"
]


# =========================================================
# DEFAULT WEEKLY SCHEDULE
# =========================================================

def default_weekly_schedule():

    return [

        {
            "day":
                "Monday",
            "available":
                True,
            "start_time":
                "09:00",
            "end_time":
                "19:00"
        },

        {
            "day":
                "Tuesday",
            "available":
                True,
            "start_time":
                "09:00",
            "end_time":
                "19:00"
        },

        {
            "day":
                "Wednesday",
            "available":
                True,
            "start_time":
                "09:00",
            "end_time":
                "19:00"
        },

        {
            "day":
                "Thursday",
            "available":
                True,
            "start_time":
                "09:00",
            "end_time":
                "19:00"
        },

        {
            "day":
                "Friday",
            "available":
                True,
            "start_time":
                "09:00",
            "end_time":
                "19:00"
        },

        {
            "day":
                "Saturday",
            "available":
                True,
            "start_time":
                "09:00",
            "end_time":
                "19:00"
        },

        {
            "day":
                "Sunday",
            "available":
                False,
            "start_time":
                "",
            "end_time":
                ""
        }
    ]


# =========================================================
# TIME TO MINUTES
# =========================================================

def time_to_minutes(
    time_value
):

    try:

        hour, minute = map(
            int,
            str(
                time_value
            ).split(":")
        )

        return (
            hour * 60
            +
            minute
        )

    except Exception:

        return None


# =========================================================
# VALIDATE WORKING TIME
# =========================================================

def validate_working_time(
    start_time,
    end_time
):

    if (
        not start_time
        or
        not end_time
    ):

        return (
            False,
            "Start time and end time are required."
        )

    start_minutes = time_to_minutes(
        start_time
    )

    end_minutes = time_to_minutes(
        end_time
    )

    min_minutes = time_to_minutes(
        MIN_WORK_TIME
    )

    max_minutes = time_to_minutes(
        MAX_WORK_TIME
    )

    if (
        start_minutes is None
        or
        end_minutes is None
    ):

        return (
            False,
            "Invalid time format."
        )

    if start_minutes < min_minutes:

        return (
            False,
            "Working time cannot start before 09:00 AM."
        )

    if end_minutes > max_minutes:

        return (
            False,
            "Working time cannot end after 07:00 PM."
        )

    if start_minutes >= end_minutes:

        return (
            False,
            "End time must be later than start time."
        )

    return (
        True,
        ""
    )


# =========================================================
# SCHEDULE STATISTICS
# =========================================================

def calculate_schedule_stats(
    schedule
):

    working_days = 0

    total_minutes = 0

    for day in schedule:

        if not day.get(
            "available"
        ):

            continue

        start = time_to_minutes(
            day.get(
                "start_time"
            )
        )

        end = time_to_minutes(
            day.get(
                "end_time"
            )
        )

        if (
            start is not None
            and
            end is not None
            and
            end > start
        ):

            working_days += 1

            total_minutes += (
                end - start
            )

    if working_days:

        daily_hours = (
            total_minutes
            /
            working_days
            /
            60
        )

        if daily_hours.is_integer():

            daily_hours = int(
                daily_hours
            )

    else:

        daily_hours = 0

    return (
        working_days,
        daily_hours
    )


# =========================================================
# GET AVAILABILITY SETTINGS
# =========================================================

def get_availability_settings():

    settings = availability_settings.find_one({
        "_id":
            "admin_availability"
    })

    if not settings:

        settings = {

            "_id":
                "admin_availability",

            "weekly_schedule":
                default_weekly_schedule(),

            "slot_duration":
                30,

            "advance_booking":
                30,

            "buffer_time":
                0,

            "reminder":
                24,

            "created_at":
                datetime.utcnow(),

            "updated_at":
                datetime.utcnow()
        }

        availability_settings.insert_one(
            settings
        )

    return settings


# =========================================================
# AVAILABILITY PAGE
# =========================================================

@admin.route(
    "/availability"
)
def admin_availability():

    if not is_admin_logged_in():

        return admin_login_redirect()

    settings = (
        get_availability_settings()
    )

    schedule = settings.get(
        "weekly_schedule",
        default_weekly_schedule()
    )

    blocked = list(
        blocked_dates.find()
        .sort(
            "date",
            1
        )
    )

    blocked_data = []

    for item in blocked:

        blocked_data.append({

            "id":
                str(
                    item["_id"]
                ),

            "date":
                item.get(
                    "date",
                    ""
                ),

            "type":
                item.get(
                    "type",
                    ""
                ),

            "reason":
                item.get(
                    "reason",
                    ""
                ),

            "notes":
                item.get(
                    "notes",
                    ""
                )
        })

    working_days, daily_hours = (
        calculate_schedule_stats(
            schedule
        )
    )

    return render_template(

        "admin/admin_availability.html",

        weekly_schedule=
            schedule,

        working_days=
            working_days,

        daily_hours=
            daily_hours,

        slot_duration=
            settings.get(
                "slot_duration",
                30
            ),

        advance_booking=
            settings.get(
                "advance_booking",
                30
            ),

        buffer_time=
            settings.get(
                "buffer_time",
                0
            ),

        reminder=
            settings.get(
                "reminder",
                24
            ),

        blocked_dates=
            blocked_data,

        blocked_count=
            blocked_dates.count_documents({}),

        notification_count=
            get_admin_notification_count(),

        unread_messages=
            get_unread_messages_count(),

        pending_appointments=
            get_pending_appointments_count()
    )


# =========================================================
# SAVE WEEKLY SCHEDULE
# =========================================================

@admin.route(
    "/api/availability/schedule",
    methods=["POST"]
)
def save_availability_schedule():

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message":
                "Unauthorized access."
        }), 401

    try:

        data = (
            request.get_json(
                silent=True
            )
            or
            {}
        )

        received_schedule = data.get(
            "schedule"
        )

        if not isinstance(
            received_schedule,
            list
        ):

            return jsonify({
                "success": False,
                "message":
                    "Invalid schedule data."
            }), 400

        if len(
            received_schedule
        ) != 7:

            return jsonify({
                "success": False,
                "message":
                    "All 7 days are required."
            }), 400

        schedule = []

        received_days = set()

        for item in received_schedule:

            if not isinstance(
                item,
                dict
            ):

                return jsonify({
                    "success": False,
                    "message":
                        "Invalid day data."
                }), 400

            day = str(
                item.get(
                    "day",
                    ""
                )
            ).strip()

            available = bool(
                item.get(
                    "available",
                    False
                )
            )

            start_time = str(
                item.get(
                    "start_time",
                    ""
                )
            ).strip()

            end_time = str(
                item.get(
                    "end_time",
                    ""
                )
            ).strip()

            if day not in WEEK_DAYS:

                return jsonify({
                    "success": False,
                    "message":
                        f"Invalid day: {day}."
                }), 400

            if day in received_days:

                return jsonify({
                    "success": False,
                    "message":
                        f"Duplicate day: {day}."
                }), 400

            received_days.add(
                day
            )

            # IMPORTANT: Admin controls every weekday.
            # No weekday is hard-coded as Closed.
            if available:
                valid, error_message = (
                    validate_working_time(
                        start_time,
                        end_time
                    )
                )

                if not valid:
                    return jsonify({
                        "success": False,
                        "message":
                            (
                                f"{day}: "
                                f"{error_message}"
                            )
                    }), 400

            else:
                start_time = ""
                end_time = ""

            schedule.append({

                "day":
                    day,

                "available":
                    available,

                "start_time":
                    start_time,

                "end_time":
                    end_time
            })

        schedule.sort(
            key=lambda item:
                WEEK_DAYS.index(
                    item["day"]
                )
        )

        now = datetime.utcnow()

        availability_settings.update_one(

            {
                "_id":
                    "admin_availability"
            },

            {

                "$set": {

                    "weekly_schedule":
                        schedule,

                    "updated_at":
                        now
                },

                "$setOnInsert": {

                    "created_at":
                        now,

                    "slot_duration":
                        30,

                    "advance_booking":
                        30,

                    "buffer_time":
                        0,

                    "reminder":
                        24
                }

            },

            upsert=True
        )

        working_days, daily_hours = (
            calculate_schedule_stats(
                schedule
            )
        )

        return jsonify({

            "success":
                True,

            "message":
                "Weekly schedule saved successfully.",

            "working_days":
                working_days,

            "daily_hours":
                daily_hours
        })

    except Exception as e:

        print(
            "SAVE SCHEDULE ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message":
                "Unable to save weekly schedule."
        }), 500


# =========================================================
# SAVE AVAILABILITY SETTINGS
# =========================================================

@admin.route(
    "/api/availability/settings",
    methods=["POST"]
)
def save_availability_settings():

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message":
                "Unauthorized access."
        }), 401

    try:

        data = (
            request.get_json(
                silent=True
            )
            or
            {}
        )

        try:

            slot_duration = int(
                data.get(
                    "slot_duration"
                )
            )

            advance_booking = int(
                data.get(
                    "advance_booking"
                )
            )

            buffer_time = int(
                data.get(
                    "buffer_time"
                )
            )

            reminder = int(
                data.get(
                    "reminder"
                )
            )

        except (
            TypeError,
            ValueError
        ):

            return jsonify({
                "success": False,
                "message":
                    "Invalid appointment settings."
            }), 400

        if slot_duration not in (
            ALLOWED_SLOT_DURATIONS
        ):

            return jsonify({
                "success": False,
                "message":
                    "Invalid slot duration."
            }), 400

        if advance_booking not in (
            ALLOWED_ADVANCE_BOOKING
        ):

            return jsonify({
                "success": False,
                "message":
                    "Invalid advance booking value."
            }), 400

        if buffer_time not in (
            ALLOWED_BUFFER_TIME
        ):

            return jsonify({
                "success": False,
                "message":
                    "Invalid buffer time."
            }), 400

        if reminder not in (
            ALLOWED_REMINDER
        ):

            return jsonify({
                "success": False,
                "message":
                    "Invalid reminder value."
            }), 400

        now = datetime.utcnow()

        availability_settings.update_one(

            {
                "_id":
                    "admin_availability"
            },

            {

                "$set": {

                    "slot_duration":
                        slot_duration,

                    "advance_booking":
                        advance_booking,

                    "buffer_time":
                        buffer_time,

                    "reminder":
                        reminder,

                    "updated_at":
                        now
                },

                "$setOnInsert": {

                    "created_at":
                        now,

                    "weekly_schedule":
                        default_weekly_schedule()
                }

            },

            upsert=True
        )

        return jsonify({

            "success":
                True,

            "message":
                "Appointment settings saved successfully."
        })

    except Exception as e:

        print(
            "SAVE AVAILABILITY SETTINGS ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message":
                "Unable to save appointment settings."
        }), 500


# =========================================================
# ADD BLOCKED DATE
# =========================================================

@admin.route(
    "/api/availability/blocked",
    methods=["POST"]
)
def add_blocked_date():

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message":
                "Unauthorized access."
        }), 401

    try:

        data = (
            request.get_json(
                silent=True
            )
            or
            {}
        )

        date_value = str(
            data.get(
                "date",
                ""
            )
        ).strip()

        block_type = str(
            data.get(
                "type",
                ""
            )
        ).strip()

        reason = str(
            data.get(
                "reason",
                ""
            )
        ).strip()

        notes = str(
            data.get(
                "notes",
                ""
            )
        ).strip()

        if not date_value:

            return jsonify({
                "success": False,
                "message":
                    "Date is required."
            }), 400

        try:

            selected_date = (
                datetime.strptime(
                    date_value,
                    "%Y-%m-%d"
                ).date()
            )

        except ValueError:

            return jsonify({
                "success": False,
                "message":
                    "Invalid date format."
            }), 400

        if (
            selected_date
            <
            datetime.utcnow().date()
        ):

            return jsonify({
                "success": False,
                "message":
                    "Past dates cannot be blocked."
            }), 400

        if block_type not in (
            ALLOWED_BLOCK_TYPES
        ):

            return jsonify({
                "success": False,
                "message":
                    "Please select a valid blocked date type."
            }), 400

        if not reason:

            return jsonify({
                "success": False,
                "message":
                    "Reason is required."
            }), 400

        if len(reason) > 150:

            return jsonify({
                "success": False,
                "message":
                    "Reason cannot exceed 150 characters."
            }), 400

        if len(notes) > 500:

            return jsonify({
                "success": False,
                "message":
                    "Notes cannot exceed 500 characters."
            }), 400

        if blocked_dates.find_one({
            "date":
                date_value
        }):

            return jsonify({
                "success": False,
                "message":
                    "This date is already blocked."
            }), 400

        now = datetime.utcnow()

        result = blocked_dates.insert_one({

            "date":
                date_value,

            "type":
                block_type,

            "reason":
                reason,

            "notes":
                notes,

            "created_at":
                now,

            "updated_at":
                now
        })

        return jsonify({

            "success":
                True,

            "message":
                "Blocked date added successfully.",

            "id":
                str(
                    result.inserted_id
                )
        })

    except Exception as e:

        print(
            "ADD BLOCKED DATE ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message":
                "Unable to add blocked date."
        }), 500


# =========================================================
# GET BLOCKED DATE
# =========================================================

@admin.route(
    "/api/availability/blocked/<blocked_id>",
    methods=["GET"]
)
def get_blocked_date(
    blocked_id
):

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message":
                "Unauthorized access."
        }), 401

    try:

        object_id = to_object_id(
            blocked_id
        )

        if not object_id:

            return jsonify({
                "success": False,
                "message":
                    "Invalid blocked date ID."
            }), 400

        item = blocked_dates.find_one({
            "_id":
                object_id
        })

        if not item:

            return jsonify({
                "success": False,
                "message":
                    "Blocked date not found."
            }), 404

        return jsonify({

            "success":
                True,

            "blocked_date": {

                "id":
                    str(
                        item["_id"]
                    ),

                "date":
                    item.get(
                        "date",
                        ""
                    ),

                "type":
                    item.get(
                        "type",
                        ""
                    ),

                "reason":
                    item.get(
                        "reason",
                        ""
                    ),

                "notes":
                    item.get(
                        "notes",
                        ""
                    )
            }
        })

    except Exception as e:

        print(
            "GET BLOCKED DATE ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message":
                "Unable to load blocked date."
        }), 500


# =========================================================
# UPDATE BLOCKED DATE
# =========================================================

@admin.route(
    "/api/availability/blocked/<blocked_id>",
    methods=["PUT"]
)
def update_blocked_date(
    blocked_id
):

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message":
                "Unauthorized access."
        }), 401

    try:

        object_id = to_object_id(
            blocked_id
        )

        if not object_id:

            return jsonify({
                "success": False,
                "message":
                    "Invalid blocked date ID."
            }), 400

        existing = blocked_dates.find_one({
            "_id":
                object_id
        })

        if not existing:

            return jsonify({
                "success": False,
                "message":
                    "Blocked date not found."
            }), 404

        data = (
            request.get_json(
                silent=True
            )
            or
            {}
        )

        date_value = str(
            data.get(
                "date",
                ""
            )
        ).strip()

        block_type = str(
            data.get(
                "type",
                ""
            )
        ).strip()

        reason = str(
            data.get(
                "reason",
                ""
            )
        ).strip()

        notes = str(
            data.get(
                "notes",
                ""
            )
        ).strip()

        try:

            selected_date = (
                datetime.strptime(
                    date_value,
                    "%Y-%m-%d"
                ).date()
            )

        except ValueError:

            return jsonify({
                "success": False,
                "message":
                    "Invalid date."
            }), 400

        if (
            selected_date
            <
            datetime.utcnow().date()
        ):

            return jsonify({
                "success": False,
                "message":
                    "Past dates cannot be blocked."
            }), 400

        if block_type not in (
            ALLOWED_BLOCK_TYPES
        ):

            return jsonify({
                "success": False,
                "message":
                    "Invalid blocked date type."
            }), 400

        if not reason:

            return jsonify({
                "success": False,
                "message":
                    "Reason is required."
            }), 400

        if len(reason) > 150:

            return jsonify({
                "success": False,
                "message":
                    "Reason cannot exceed 150 characters."
            }), 400

        if len(notes) > 500:

            return jsonify({
                "success": False,
                "message":
                    "Notes cannot exceed 500 characters."
            }), 400

        duplicate = blocked_dates.find_one({

            "date":
                date_value,

            "_id": {
                "$ne":
                    object_id
            }

        })

        if duplicate:

            return jsonify({
                "success": False,
                "message":
                    "Another blocked date already exists for this date."
            }), 400

        blocked_dates.update_one(

            {
                "_id":
                    object_id
            },

            {
                "$set": {

                    "date":
                        date_value,

                    "type":
                        block_type,

                    "reason":
                        reason,

                    "notes":
                        notes,

                    "updated_at":
                        datetime.utcnow()
                }
            }
        )

        return jsonify({
            "success":
                True,

            "message":
                "Blocked date updated successfully."
        })

    except Exception as e:

        print(
            "UPDATE BLOCKED DATE ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message":
                "Unable to update blocked date."
        }), 500


# =========================================================
# DELETE BLOCKED DATE
# =========================================================

@admin.route(
    "/api/availability/blocked/<blocked_id>",
    methods=["DELETE"]
)
def delete_blocked_date(
    blocked_id
):

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message":
                "Unauthorized access."
        }), 401

    try:

        object_id = to_object_id(
            blocked_id
        )

        if not object_id:

            return jsonify({
                "success": False,
                "message":
                    "Invalid blocked date ID."
            }), 400

        result = blocked_dates.delete_one({
            "_id":
                object_id
        })

        if result.deleted_count == 0:

            return jsonify({
                "success": False,
                "message":
                    "Blocked date not found."
            }), 404

        return jsonify({
            "success":
                True,

            "message":
                "Blocked date deleted successfully."
        })

    except Exception as e:

        print(
            "DELETE BLOCKED DATE ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message":
                "Unable to delete blocked date."
        }), 500


# =========================================================
# CONTACT PAGE
# =========================================================

@admin.route(
    "/contact"
)
def admin_contact():
    if not is_admin_logged_in():
        return admin_login_redirect()
    try:
        raw_contacts = list(contacts.find().sort("created_at", -1))
        prepared_contacts = []
        for item in raw_contacts:
            item = dict(item)
            item["_id"] = str(item["_id"])
            item["name"] = (item.get("name") or item.get("full_name") or item.get("client_name") or item.get("username") or item.get("email") or "Unknown")
            item["full_name"] = item.get("full_name") or item["name"]
            item["email"] = item.get("email") or item.get("client_email") or ""
            item["phone"] = item.get("phone") or item.get("mobile") or item.get("phone_number") or ""
            item["mobile"] = item.get("mobile") or item["phone"]
            item["subject"] = item.get("subject") or item.get("title") or "Contact Message"
            item["message"] = item.get("message") or item.get("description") or item.get("content") or ""
            item["status"] = str(item.get("status") or "Unread").strip().title()
            prepared_contacts.append(item)
        total_messages = len(prepared_contacts)
        unread_messages = sum(1 for item in prepared_contacts if str(item.get("status", "")).lower() == "unread")
        return render_template(
            "admin/admin_contact.html", contacts=prepared_contacts,
            total_messages=total_messages, unread_messages=unread_messages,
            read_messages=total_messages-unread_messages,
            notification_count=get_admin_notification_count(),
            pending_appointments=get_pending_appointments_count()
        )
    except Exception as e:
        print("CONTACT PAGE ERROR:", e)
        return render_template(
            "admin/admin_contact.html", contacts=[], total_messages=0, unread_messages=0,
            read_messages=0, notification_count=0, pending_appointments=0,
            error="Unable to load contact messages."
        )


# =========================================================
# MARK CONTACT READ
# =========================================================

@admin.route(
    "/contact/read/<message_id>",
    methods=["POST"]
)
def mark_contact_read(
    message_id
):

    if not is_admin_logged_in():

        return admin_login_redirect()

    try:

        object_id = to_object_id(
            message_id
        )

        if not object_id:

            return redirect(
                url_for(
                    "admin.admin_contact",
                    error=
                        "Invalid message ID."
                )
            )

        result = contacts.update_one(

            {
                "_id":
                    object_id
            },

            {
                "$set": {

                    "status":
                        "Read",

                    "updated_at":
                        datetime.utcnow()
                }
            }
        )

        if result.matched_count == 0:

            return redirect(
                url_for(
                    "admin.admin_contact",
                    error=
                        "Message not found."
                )
            )

        return redirect(
            url_for(
                "admin.admin_contact",
                success=
                    "Message marked as read."
            )
        )

    except Exception as e:

        print(
            "MARK CONTACT READ ERROR:",
            e
        )

        return redirect(
            url_for(
                "admin.admin_contact",
                error=
                    "Unable to update message."
            )
        )


# =========================================================
# DELETE CONTACT
# =========================================================

@admin.route(
    "/api/contact/<message_id>",
    methods=["DELETE"]
)
def delete_contact_message(
    message_id
):

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message":
                "Unauthorized access."
        }), 401

    try:

        object_id = to_object_id(
            message_id
        )

        if not object_id:

            return jsonify({
                "success": False,
                "message":
                    "Invalid message ID."
            }), 400

        result = contacts.delete_one({
            "_id":
                object_id
        })

        if result.deleted_count == 0:

            return jsonify({
                "success": False,
                "message":
                    "Contact message not found."
            }), 404

        return jsonify({

            "success":
                True,

            "message":
                "Contact message deleted successfully."
        })

    except Exception as e:

        print(
            "DELETE CONTACT ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message":
                "Unable to delete contact message."
        }), 500


# =========================================================
# NOTIFICATION CONSTANTS
# =========================================================

ALLOWED_NOTIFICATION_TYPES = [
    "General",
    "Case Update",
    "Appointment Update",
    "Hearing Update",
    "Document Update"
]


# =========================================================
# NORMALIZE NOTIFICATION TYPE
# =========================================================

def normalize_notification_type(value):

    value = str(
        value or ""
    ).strip().lower()

    mapping = {
        "appointment": "Appointment",
        "case": "Case",
        "document": "Document",
        "general": "General",
        "hearing": "General"
    }

    return mapping.get(
        value,
        "General"
    )


# =========================================================
# PREPARE NOTIFICATION FOR PAGE
# =========================================================

def prepare_notification_for_page(item):

    notification = dict(item)

    notification["_id"] = str(
        notification["_id"]
    )

    # -----------------------------------------------------
    # CLIENT NAME
    # -----------------------------------------------------

    client_name = (
        notification.get("client_name")
        or ""
    )

    if not client_name:

        recipient_id = notification.get(
            "recipient_user_id"
        )

        recipient_object_id = to_object_id(
            recipient_id
        )

        if recipient_object_id:

            client = users.find_one({
                "_id": recipient_object_id
            })

            if client:

                client_name = get_client_name(
                    client
                )

    notification["client_name"] = (
        client_name
        or "Client"
    )

    notification["title"] = (
        notification.get("title")
        or "Notification"
    )

    notification["message"] = (
        notification.get("message")
        or ""
    )

    notification["related_to"] = (
        notification.get("related_to")
        or "—"
    )

    notification["type"] = (
        normalize_notification_type(
            notification.get("type")
        )
    )

    notification["status"] = str(
        notification.get("status", "unread")
    ).lower()

    return notification


# =========================================================
# PREPARE NOTIFICATION FOR JSON API
# =========================================================

def prepare_notification_for_api(item):

    notification = prepare_notification_for_page(
        item
    )

    for field in [
        "created_at",
        "updated_at"
    ]:

        if isinstance(
            notification.get(field),
            datetime
        ):

            notification[field] = (
                notification[field].isoformat()
            )

        elif notification.get(field):

            notification[field] = str(
                notification[field]
            )

        else:

            notification[field] = ""

    for field in [
        "recipient_user_id",
        "appointment_id",
        "case_id",
        "document_id",
        "hearing_id",
        "client_notification_id"
    ]:

        if isinstance(
            notification.get(field),
            ObjectId
        ):

            notification[field] = str(
                notification[field]
            )

    return notification


# =========================================================
# SIDEBAR NOTIFICATION HISTORY
# =========================================================

def get_admin_sent_history():

    # =====================================================
    # ADMIN SENT HISTORY
    #
    # 1. Manual notifications sent by Admin
    #    -> notification_history = True
    #
    # 2. Automatic notifications sent to a specific client
    #    -> Admin-side system copy has recipient_user_id
    #
    # Incoming/admin-bell notifications without a recipient
    # are NOT shown in this table.
    # =====================================================

    raw_notifications = list(

        notifications.find({

            "user_id": "admin",

            "$or": [

                {
                    "notification_history": True
                },

                {
                    "sender": "system",

                    "recipient_user_id": {
                        "$exists": True,
                        "$ne": None
                    }
                }

            ]

        }).sort(

            "created_at",

            -1

        )

    )

    return [

        prepare_notification_for_page(
            item
        )

        for item in raw_notifications

    ]


# =========================================================
# BELL NOTIFICATIONS
# =========================================================

def get_admin_bell_notifications():

    raw_notifications = list(

        notifications.find({

            "user_id": "admin",

            "notification_history": {
                "$ne": True
            }

        }).sort(

            "created_at",

            -1

        )

    )

    return [

        prepare_notification_for_page(
            item
        )

        for item in raw_notifications

    ]


# =========================================================
# ADMIN NOTIFICATIONS PAGE
# =========================================================

@admin.route(
    "/notifications"
)
def admin_notifications():

    if not is_admin_logged_in():

        return admin_login_redirect()

    try:

        notification_data = (
            get_admin_sent_history()
        )

        clients = list(

            users.find({

                "role": {
                    "$ne": "admin"
                }

            }).sort(

                "full_name",

                1

            )

        )

        return render_template(

            "admin/admin_notificathions.html",

            notifications=notification_data,

            clients=clients,

            notification_count=
                get_admin_notification_count(),

            today_count=sum(
                1 for item in notification_data
                if isinstance(item.get("created_at"), datetime)
                and item.get("created_at").date() == datetime.utcnow().date()
            ),

            case_count=sum(
                1 for item in notification_data
                if "case" in str(item.get("type", "")).lower()
            ),

            appointment_count=sum(
                1 for item in notification_data
                if "appointment" in str(item.get("type", "")).lower()
            ),

            unread_messages=
                get_unread_messages_count(),

            pending_appointments=
                get_pending_appointments_count()

        )

    except Exception as e:

        print(
            "ADMIN NOTIFICATION HISTORY PAGE ERROR:",
            e
        )

        return render_template(

            "admin/admin_notificathions.html",

            notifications=[],

            clients=[],

            notification_count=0,

            today_count=0,

            case_count=0,

            appointment_count=0,

            unread_messages=0,

            pending_appointments=0,

            error=(
                "Unable to load notification history."
            )

        )


# =========================================================
# BELL PAGE
# =========================================================

@admin.route(
    "/bell"
)
def bell():

    if not is_admin_logged_in():

        return admin_login_redirect()

    try:

        bell_notifications = (
            get_admin_bell_notifications()
        )

        unread_count = (
            get_admin_notification_count()
        )

        return render_template(

            "admin/bell.html",

            notifications=bell_notifications,

            unread_count=unread_count,

            notification_count=unread_count

        )

    except Exception as e:

        print(
            "BELL PAGE ERROR:",
            e
        )

        return render_template(

            "admin/bell.html",

            notifications=[],

            unread_count=0,

            notification_count=0,

            error="Unable to load bell notifications."

        )


# =========================================================
# BELL NOTIFICATION API
# =========================================================

@admin.route(
    "/api/bell-notifications",
    methods=["GET"]
)
def bell_notifications_api():

    if not is_admin_logged_in():

        return jsonify({

            "success": False,

            "message": "Unauthorized access."

        }), 401

    try:

        notification_data = [

            prepare_notification_for_api(item)

            for item in notifications.find({

                "user_id": "admin",

                "sender": "system"

            }).sort(

                "created_at",

                -1

            )

        ]

        unread_count = (
            get_admin_notification_count()
        )

        return jsonify({

            "success": True,

            "notifications": notification_data,

            "unread_count": unread_count

        })

    except Exception as e:

        print(
            "BELL NOTIFICATION API ERROR:",
            e
        )

        return jsonify({

            "success": False,

            "message":
                "Unable to load bell notifications.",

            "notifications": [],

            "unread_count": 0

        }), 500


# =========================================================
# BACKWARD COMPATIBILITY API
# =========================================================

@admin.route(
    "/api/notifications",
    methods=["GET"]
)
def admin_notifications_api():

    return bell_notifications_api()


# =========================================================
# BELL COUNT API
# =========================================================

@admin.route(
    "/api/bell-count",
    methods=["GET"]
)
def bell_count_api():

    if not is_admin_logged_in():

        return jsonify({

            "success": False,

            "count": 0

        }), 401

    try:

        count = get_admin_notification_count()

        return jsonify({

            "success": True,

            "count": count

        })

    except Exception as e:

        print(
            "BELL COUNT ERROR:",
            e
        )

        return jsonify({

            "success": False,

            "count": 0

        }), 500


# =========================================================
# BACKWARD COMPATIBILITY COUNT API
# =========================================================

@admin.route(
    "/api/notifications/count",
    methods=["GET"]
)
def admin_notification_count_api():

    return bell_count_api()


# =========================================================
# SEND NOTIFICATION TO CLIENT
# =========================================================

@admin.route(
    "/notifications/send",
    methods=["POST"]
)
def admin_send_notification():

    if not is_admin_logged_in():

        return redirect(

            url_for(
                "admin.admin_login"
            )

        )

    try:

        # ---------------------------------------------------
        # FIXED: form field is named "user_id" (see the
        # <select name="user_id" id="client_id"> in the
        # Send Notification modal), not "client_id".
        # ---------------------------------------------------

        client_id = request.form.get(
            "user_id",
            ""
        ).strip()

        notification_type = request.form.get(
            "type",
            ""
        ).strip()

        related_to = request.form.get(
            "related_to",
            ""
        ).strip()

        title = request.form.get(
            "title",
            ""
        ).strip()

        message = request.form.get(
            "message",
            ""
        ).strip()

        # =================================================
        # CLIENT
        # =================================================

        if not client_id:

            return redirect(

                url_for(
                    "admin.admin_notifications",
                    error="Please select a client."
                )

            )

        client_object_id = to_object_id(
            client_id
        )

        if not client_object_id:

            return redirect(

                url_for(
                    "admin.admin_notifications",
                    error="Invalid client selected."
                )

            )

        client = users.find_one({

            "_id": client_object_id

        })

        if not client:

            return redirect(

                url_for(
                    "admin.admin_notifications",
                    error="Selected client was not found."
                )

            )

        # =================================================
        # TYPE
        # =================================================

        if notification_type not in (

            ALLOWED_NOTIFICATION_TYPES

        ):

            return redirect(

                url_for(
                    "admin.admin_notifications",
                    error=(
                        "Please select a valid notification type."
                    )
                )

            )

        # =================================================
        # RELATED TO
        # =================================================

        if len(related_to) > 200:

            return redirect(

                url_for(
                    "admin.admin_notifications",
                    error=(
                        "Related information cannot exceed 200 characters."
                    )
                )

            )

        # =================================================
        # TITLE
        # =================================================

        if not title:

            return redirect(

                url_for(
                    "admin.admin_notifications",
                    error="Notification title is required."
                )

            )

        if len(title) < 2:

            return redirect(

                url_for(
                    "admin.admin_notifications",
                    error=(
                        "Notification title must contain at least 2 characters."
                    )
                )

            )

        if len(title) > 150:

            return redirect(

                url_for(
                    "admin.admin_notifications",
                    error=(
                        "Notification title cannot exceed 150 characters."
                    )
                )

            )

        # =================================================
        # MESSAGE
        # =================================================

        if not message:

            return redirect(

                url_for(
                    "admin.admin_notifications",
                    error="Notification message is required."
                )

            )

        if len(message) < 5:

            return redirect(

                url_for(
                    "admin.admin_notifications",
                    error=(
                        "Notification message must contain at least 5 characters."
                    )
                )

            )

        if len(message) > 1000:

            return redirect(

                url_for(
                    "admin.admin_notifications",
                    error=(
                        "Notification message cannot exceed 1000 characters."
                    )
                )

            )

        # =================================================
        # CLIENT NAME
        # =================================================

        client_name = get_client_name(
            client
        )

        now = datetime.utcnow()

        # =================================================
        # 1. CLIENT COPY
        # =================================================

        client_notification = {

            "user_id":
                client_object_id,

            "recipient_user_id":
                client_object_id,

            "client_name":
                client_name,

            "title":
                title,

            "message":
                message,

            "type":
                notification_type,

            "related_to":
                related_to,

            "status":
                "unread",

            "sender":
                "admin",

            "created_at":
                now,

            "updated_at":
                now

        }

        client_result = notifications.insert_one(

            client_notification

        )

        # =================================================
        # 2. ADMIN SENT HISTORY COPY
        # =================================================

        admin_history = {

            "user_id":
                "admin",

            "notification_history":
                True,

            "recipient_user_id":
                client_object_id,

            "client_name":
                client_name,

            "client_email":
                client.get(
                    "email",
                    ""
                ),

            "title":
                title,

            "message":
                message,

            "type":
                notification_type,

            "related_to":
                related_to,

            "status":
                "sent",

            "sender":
                "admin",

            "client_notification_id":
                client_result.inserted_id,

            "created_at":
                now,

            "updated_at":
                now

        }

        admin_result = notifications.insert_one(

            admin_history

        )

        print(
            "CLIENT NOTIFICATION ID:",
            client_result.inserted_id
        )

        print(
            "ADMIN HISTORY ID:",
            admin_result.inserted_id
        )

        return redirect(

            url_for(

                "admin.admin_notifications",

                success=(
                    f"Notification sent successfully "
                    f"to {client_name}."
                )

            )

        )

    except Exception as e:

        print(
            "SEND NOTIFICATION ERROR:",
            e
        )

        return redirect(

            url_for(

                "admin.admin_notifications",

                error=(
                    "Unable to send notification. Please try again."
                )

            )

        )


# =========================================================
# DELETE ADMIN NOTIFICATION
# Works for BOTH sent-history and system/bell notifications
# =========================================================

def _delete_admin_notification_record(notification_id):

    object_id = to_object_id(notification_id)

    if not object_id:
        return False, "Invalid notification ID."

    notification = notifications.find_one({
        "_id": object_id,
        "user_id": "admin"
    })

    if not notification:
        return False, "Notification not found."

    result = notifications.delete_one({
        "_id": object_id,
        "user_id": "admin"
    })

    if result.deleted_count != 1:
        return False, "Notification could not be deleted."

    return True, "Notification deleted successfully."


@admin.route(
    "/notifications/delete/<notification_id>",
    methods=["POST", "DELETE"]
)
@admin.route(
    "/bell/delete/<notification_id>",
    methods=["POST", "DELETE"]
)
@admin.route(
    "/api/bell-notifications/<notification_id>",
    methods=["POST", "DELETE"]
)
@admin.route(
    "/api/notifications/<notification_id>",
    methods=["POST", "DELETE"]
)
def delete_notification(notification_id):

    if not is_admin_logged_in():

        if request.path.startswith("/admin/api/"):
            return jsonify({
                "success": False,
                "message": "Unauthorized access."
            }), 401

        return redirect(
            url_for("admin.admin_login")
        )

    try:

        success, message = (
            _delete_admin_notification_record(
                notification_id
            )
        )

        if (
            request.method == "DELETE"
            or request.path.startswith("/admin/api/")
        ):

            return jsonify({
                "success": success,
                "message": message
            }), (200 if success else 404)

        if request.path.startswith("/admin/bell/"):

            return redirect(
                url_for(
                    "admin.bell",
                    success=message
                )
            )

        return redirect(
            url_for(
                "admin.admin_notifications",
                success=message
            )
        )

    except Exception as e:

        print(
            "DELETE ADMIN NOTIFICATION ERROR:",
            e
        )

        if (
            request.method == "DELETE"
            or request.path.startswith("/admin/api/")
        ):

            return jsonify({
                "success": False,
                "message": (
                    "Unable to delete notification."
                )
            }), 500

        return redirect(
            url_for(
                "admin.admin_notifications",
                error=(
                    "Unable to delete notification."
                )
            )
        )


# =========================================================
# MARK ALL BELL/SYSTEM NOTIFICATIONS READ
# =========================================================

@admin.route(
    "/bell/read-all",
    methods=["POST"]
)
@admin.route(
    "/notifications/read-all",
    methods=["POST"]
)
def mark_notifications_read():

    if not is_admin_logged_in():

        return admin_login_redirect()

    try:

        notifications.update_many(

            {

                "user_id": "admin",

                "sender": "system",

                "status": "unread"

            },

            {

                "$set": {

                    "status": "read",

                    "updated_at":
                        datetime.utcnow()

                }

            }

        )

        if request.path.endswith(
            "/notifications/read-all"
        ):

            return redirect(
                url_for(
                    "admin.admin_notifications"
                )
            )

        return redirect(

            url_for(
                "admin.bell"
            )

        )

    except Exception as e:

        print(
            "MARK BELL NOTIFICATIONS ERROR:",
            e
        )

        if request.path.endswith(
            "/notifications/read-all"
        ):

            return redirect(
                url_for(
                    "admin.admin_notifications"
                )
            )

        return redirect(

            url_for(
                "admin.bell"
            )

        )

# =========================================================
# VIEW HEARING DETAILS PAGE (HTML)
# =========================================================


# =========================================================
# COMPLETE HEARING
# =========================================================

@admin.route(
    "/api/hearings/<hearing_id>/complete",
    methods=["POST"]
)
def complete_hearing(hearing_id):

    if not is_admin_logged_in():
        return jsonify({
            "success": False,
            "message": "Unauthorized access."
        }), 401

    try:
        object_id = to_object_id(hearing_id)

        if not object_id:
            return jsonify({
                "success": False,
                "message": "Invalid hearing ID."
            }), 400

        hearing = hearings.find_one({
            "_id": object_id
        })

        if not hearing:
            return jsonify({
                "success": False,
                "message": "Hearing not found."
            }), 404

        current_status = str(
            hearing.get("status") or "Scheduled"
        ).strip()

        if current_status == "Completed":
            return jsonify({
                "success": False,
                "message": "Hearing is already completed."
            }), 400

        if current_status == "Cancelled":
            return jsonify({
                "success": False,
                "message": "Cancelled hearing cannot be completed."
            }), 400

        now = datetime.utcnow()

        result = hearings.update_one(
            {
                "_id": object_id
            },
            {
                "$set": {
                    "status": "Completed",
                    "updated_at": now,
                    "completed_at": now
                }
            }
        )

        if result.modified_count == 0:
            return jsonify({
                "success": False,
                "message": "Hearing status could not be updated."
            }), 500

        # Clear next hearing from the case only when this
        # completed hearing is the case's current next hearing.
        case_id = to_object_id(hearing.get("case_id"))

        if case_id:
            cases.update_one(
                {
                    "_id": case_id,
                    "next_hearing": hearing.get("hearing_date")
                },
                {
                    "$set": {
                        "next_hearing": "",
                        "hearing_time": "",
                        "updated_at": now
                    }
                }
            )

        user_object_id = to_object_id(
            hearing.get("user_id")
            or hearing.get("client_id")
        )

        client = (
            users.find_one({"_id": user_object_id})
            if user_object_id
            else None
        )

        client_name = (
            hearing.get("client_name")
            or get_client_name(client)
            or "Client"
        )

        if user_object_id:
            notifications.insert_one({
                "user_id": user_object_id,
                "recipient_user_id": user_object_id,
                "client_name": client_name,
                "hearing_id": object_id,
                "case_id": case_id,
                "title": "Hearing Completed",
                "message": (
                    f"Your hearing for "
                    f"'{hearing.get('case_title', 'Case')}' "
                    f"on {hearing.get('hearing_date', '')} "
                    f"at {hearing.get('hearing_time', '')} "
                    f"has been marked as completed."
                ),
                "type": "Hearing",
                "related_to": hearing.get("case_code", ""),
                "status": "unread",
                "sender": "admin",
                "created_at": now,
                "updated_at": now
            })

        notifications.insert_one({
            "user_id": "admin",
            "recipient_user_id": user_object_id,
            "client_name": client_name,
            "hearing_id": object_id,
            "case_id": case_id,
            "title": "Hearing Completed",
            "message": (
                f"Hearing {hearing.get('case_code', '')} "
                f"for {client_name} has been completed."
            ),
            "type": "Hearing",
            "related_to": hearing.get("case_code", ""),
            "status": "unread",
            "sender": "system",
            "created_at": now,
            "updated_at": now
        })

        return jsonify({
            "success": True,
            "message": "Hearing marked as completed.",
            "status": "Completed"
        })

    except Exception as e:

        print(
            "COMPLETE HEARING ERROR:",
            repr(e)
        )

        return jsonify({
            "success": False,
            "message": "Unable to complete hearing."
        }), 500


# =========================================================
# CANCEL HEARING
# =========================================================

@admin.route(
    "/api/hearings/<hearing_id>/cancel",
    methods=["POST"]
)
def cancel_hearing(hearing_id):

    if not is_admin_logged_in():
        return jsonify({
            "success": False,
            "message": "Unauthorized access."
        }), 401

    try:
        object_id = to_object_id(hearing_id)

        if not object_id:
            return jsonify({
                "success": False,
                "message": "Invalid hearing ID."
            }), 400

        hearing = hearings.find_one({
            "_id": object_id
        })

        if not hearing:
            return jsonify({
                "success": False,
                "message": "Hearing not found."
            }), 404

        current_status = str(
            hearing.get("status") or "Scheduled"
        ).strip()

        if current_status == "Cancelled":
            return jsonify({
                "success": False,
                "message": "Hearing is already cancelled."
            }), 400

        if current_status == "Completed":
            return jsonify({
                "success": False,
                "message": "Completed hearing cannot be cancelled."
            }), 400

        now = datetime.utcnow()

        result = hearings.update_one(
            {
                "_id": object_id
            },
            {
                "$set": {
                    "status": "Cancelled",
                    "updated_at": now,
                    "cancelled_at": now
                }
            }
        )

        if result.modified_count == 0:
            return jsonify({
                "success": False,
                "message": "Hearing status could not be updated."
            }), 500

        # Remove this hearing from the case's next-hearing fields,
        # but keep the cancelled hearing in the hearings collection
        # as history.
        case_id = to_object_id(hearing.get("case_id"))

        if case_id:
            cases.update_one(
                {
                    "_id": case_id,
                    "next_hearing": hearing.get("hearing_date")
                },
                {
                    "$set": {
                        "next_hearing": "",
                        "hearing_time": "",
                        "updated_at": now
                    }
                }
            )

        user_object_id = to_object_id(
            hearing.get("user_id")
            or hearing.get("client_id")
        )

        client = (
            users.find_one({"_id": user_object_id})
            if user_object_id
            else None
        )

        client_name = (
            hearing.get("client_name")
            or get_client_name(client)
            or "Client"
        )

        if user_object_id:
            notifications.insert_one({
                "user_id": user_object_id,
                "recipient_user_id": user_object_id,
                "client_name": client_name,
                "hearing_id": object_id,
                "case_id": case_id,
                "title": "Hearing Cancelled",
                "message": (
                    f"Your hearing for "
                    f"'{hearing.get('case_title', 'Case')}' "
                    f"on {hearing.get('hearing_date', '')} "
                    f"at {hearing.get('hearing_time', '')} "
                    f"has been cancelled."
                ),
                "type": "Hearing",
                "related_to": hearing.get("case_code", ""),
                "status": "unread",
                "sender": "admin",
                "created_at": now,
                "updated_at": now
            })

        notifications.insert_one({
            "user_id": "admin",
            "recipient_user_id": user_object_id,
            "client_name": client_name,
            "hearing_id": object_id,
            "case_id": case_id,
            "title": "Hearing Cancelled",
            "message": (
                f"Hearing {hearing.get('case_code', '')} "
                f"for {client_name} has been cancelled."
            ),
            "type": "Hearing",
            "related_to": hearing.get("case_code", ""),
            "status": "unread",
            "sender": "system",
            "created_at": now,
            "updated_at": now
        })

        return jsonify({
            "success": True,
            "message": "Hearing cancelled successfully.",
            "status": "Cancelled"
        })

    except Exception as e:

        print(
            "CANCEL HEARING ERROR:",
            repr(e)
        )

        return jsonify({
            "success": False,
            "message": "Unable to cancel hearing."
        }), 500


@admin.route("/hearings/<hearing_id>/view")
def view_hearing(hearing_id):
    """
    Display full hearing details in an HTML page.
    This is what the "eye" button should link to.
    """
    if not is_admin_logged_in():
        return admin_login_redirect()
    
    try:
        hearing_object_id = to_object_id(hearing_id)
        if not hearing_object_id:
            return redirect(url_for("admin.admin_hearings", error="Invalid hearing ID."))
        
        hearing = hearings.find_one({"_id": hearing_object_id})
        if not hearing:
            return redirect(url_for("admin.admin_hearings", error="Hearing not found."))
        
        # Get client details
        client = None
        client_id = hearing.get("user_id") or hearing.get("client_id")
        if client_id:
            client_obj_id = to_object_id(client_id)
            if client_obj_id:
                client = users.find_one({"_id": client_obj_id})
        
        # Get case details
        case = None
        case_id = hearing.get("case_id")
        if case_id:
            case_obj_id = to_object_id(case_id)
            if case_obj_id:
                case = cases.find_one({"_id": case_obj_id})
        
        # Get all hearings for this case
        case_hearings = []
        if case:
            case_hearings = list(
                hearings.find({
                    "case_id": case.get("_id")
                }).sort("hearing_date", -1)
            )
        
        return render_template(
            "admin/view_hearing.html",
            hearing=hearing,
            client=client,
            case=case,
            case_hearings=case_hearings,
            get_client_name=get_client_name,
            notification_count=get_admin_notification_count(),
            unread_messages=get_unread_messages_count(),
            pending_appointments=get_pending_appointments_count()
        )
    
    except Exception as e:
        print("VIEW HEARING ERROR:", e)
        return redirect(url_for("admin.admin_hearings", error="Unable to load hearing details."))
# =========================================================
# EXIT ADMIN SESSION WHEN GOING TO HOME PAGE
# =========================================================

@admin.route("/exit-to-home")
def exit_to_home():
    session.pop("admin_logged_in", None)
    session.pop("admin_id", None)
    session.pop("admin_email", None)
    session.pop("admin_username", None)
    response = redirect(url_for("admin.admin_login"))
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


# =========================================================
# GET HEARING DETAILS
# =========================================================

@admin.route(
    "/api/hearings/<hearing_id>",
    methods=["GET"]
)
def get_hearing_details(hearing_id):

    if not is_admin_logged_in():
        return jsonify({
            "success": False,
            "message": "Unauthorized access."
        }), 401

    try:

        hearing_object_id = to_object_id(
            hearing_id
        )

        if not hearing_object_id:
            return jsonify({
                "success": False,
                "message": "Invalid hearing ID."
            }), 400

        hearing = hearings.find_one({
            "_id": hearing_object_id
        })

        if not hearing:
            return jsonify({
                "success": False,
                "message": "Hearing not found."
            }), 404

        # -------------------------------------------------
        # CREATE JSON-SAFE RESPONSE
        # -------------------------------------------------

        hearing_data = {

            "id": str(
                hearing.get("_id")
            ),

            "case_number":
                str(
                    hearing.get("case_number")
                    or hearing.get("case_code")
                    or ""
                ),

            "case_title":
                str(
                    hearing.get("case_title")
                    or ""
                ),

            "client":
                str(
                    hearing.get("client")
                    or hearing.get("client_name")
                    or ""
                ),

            "client_name":
                str(
                    hearing.get("client_name")
                    or hearing.get("client")
                    or ""
                ),

            "date":
                str(
                    hearing.get("date")
                    or hearing.get("hearing_date")
                    or ""
                ),

            "hearing_date":
                str(
                    hearing.get("hearing_date")
                    or hearing.get("date")
                    or ""
                ),

            "time":
                str(
                    hearing.get("time")
                    or hearing.get("hearing_time")
                    or ""
                ),

            "hearing_time":
                str(
                    hearing.get("hearing_time")
                    or hearing.get("time")
                    or ""
                ),

            "court":
                str(
                    hearing.get("court")
                    or ""
                ),

            "room":
                str(
                    hearing.get("room")
                    or hearing.get("court_number")
                    or ""
                ),

            "court_number":
                str(
                    hearing.get("court_number")
                    or hearing.get("room")
                    or ""
                ),

            "purpose":
                str(
                    hearing.get("purpose")
                    or ""
                ),

            "status":
                str(
                    hearing.get("status")
                    or "Scheduled"
                ),

            "notes":
                str(
                    hearing.get("notes")
                    or ""
                )
        }

        return jsonify({
            "success": True,
            "hearing": hearing_data
        })

    except Exception as e:

        print(
            "GET HEARING ERROR:",
            repr(e)
        )

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500
    # =========================================================
# GET SINGLE APPOINTMENT
# =========================================================

@admin.route(
    "/api/appointments/<appointment_id>",
    methods=["GET"]
)
def get_appointment(appointment_id):

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message": "Unauthorized access."
        }), 401

    try:

        object_id = to_object_id(
            appointment_id
        )

        if not object_id:

            return jsonify({
                "success": False,
                "message": "Invalid appointment ID."
            }), 400


        appointment = appointments.find_one({
            "_id": object_id
        })


        if not appointment:

            return jsonify({
                "success": False,
                "message": "Appointment not found."
            }), 404


        # ================================================
        # CLIENT DATA
        # ================================================

        user_id = appointment.get(
            "user_id"
        )

        client = None

        client_object_id = to_object_id(
            user_id
        )

        if client_object_id:

            client = users.find_one({
                "_id": client_object_id
            })


        # ================================================
        # GET CLIENT NAME
        # ================================================

        full_name = (
            appointment.get("full_name")
            or appointment.get("client_name")
            or (
                client.get("full_name")
                if client else ""
            )
            or "Unknown"
        )


        mobile = (
            appointment.get("mobile")
            or appointment.get("phone")
            or (
                client.get("mobile")
                if client else ""
            )
            or ""
        )


        email = (
            appointment.get("email")
            or (
                client.get("email")
                if client else ""
            )
            or ""
        )


        # ================================================
        # RESPONSE
        # ================================================

        return jsonify({

            "success": True,

            "_id": str(
                appointment["_id"]
            ),

            "appointment_id":
                appointment.get(
                    "appointment_id",
                    str(appointment["_id"])
                ),

            "full_name":
                full_name,

            "mobile":
                mobile,

            "email":
                email,

            "appointment_date":
                appointment.get(
                    "appointment_date",
                    ""
                ),

            "appointment_time":
                appointment.get(
                    "appointment_time",
                    ""
                ),

            "case_type":
                appointment.get(
                    "case_type",
                    ""
                ),

            "subject":
                appointment.get(
                    "subject",
                    ""
                ),

            "address":
                appointment.get(
                    "address",
                    ""
                ),

            "case_description":
                appointment.get(
                    "case_description",
                    ""
                ),

            "status":
                appointment.get(
                    "status",
                    "Pending"
                )

        })


    except Exception as e:

        print(
            "GET APPOINTMENT ERROR:",
            e
        )

        return jsonify({

            "success": False,

            "message":
                "Unable to load appointment."

        }), 500
# =========================================================
# UPDATE CLIENT
# =========================================================

@admin.route(
    "/api/clients/<client_id>",
    methods=["PUT"]
)
def update_client(client_id):

    if not is_admin_logged_in():
        return jsonify({
            "success": False,
            "message": "Unauthorized access."
        }), 401

    try:

        client_object_id = to_object_id(client_id)

        if not client_object_id:
            return jsonify({
                "success": False,
                "message": "Invalid client ID."
            }), 400

        existing_client = users.find_one({
            "_id": client_object_id
        })

        if not existing_client:
            return jsonify({
                "success": False,
                "message": "Client not found."
            }), 404

        data = (
            request.get_json(
                silent=True
            )
            or {}
        )

        name = str(
            data.get("name", "")
        ).strip()

        phone = str(
            data.get("phone", "")
        ).strip()

        email = str(
            data.get("email", "")
        ).strip()

        dob = str(
            data.get("dob", "")
        ).strip()

        gender = str(
            data.get("gender", "")
        ).strip()

        status = str(
            data.get("status", "Active")
        ).strip()

        address = str(
            data.get("address", "")
        ).strip()

        city = str(
            data.get("city", "")
        ).strip()

        state = str(
            data.get("state", "")
        ).strip()

        alternate_phone = str(
            data.get("alternate_phone", "")
        ).strip()


        # -----------------------------------------------------
        # VALIDATION
        # -----------------------------------------------------

        if not name:
            return jsonify({
                "success": False,
                "message": "Client name is required."
            }), 400

        if not email:
            return jsonify({
                "success": False,
                "message": "Email is required."
            }), 400

        if status not in [
            "Active",
            "Inactive"
        ]:
            return jsonify({
                "success": False,
                "message": "Invalid client status."
            }), 400


        # -----------------------------------------------------
        # CHECK DUPLICATE EMAIL
        # -----------------------------------------------------

        duplicate_email = users.find_one({
            "email": email,
            "_id": {
                "$ne": client_object_id
            }
        })

        if duplicate_email:
            return jsonify({
                "success": False,
                "message": "Another client already uses this email."
            }), 400


        # -----------------------------------------------------
        # UPDATE USER
        # -----------------------------------------------------

        now = datetime.utcnow()

        update_data = {
            "full_name": name,
            "name": name,
            "mobile": phone,
            "phone": phone,
            "email": email,
            "dob": dob,
            "gender": gender,
            "status": status,
            "address": address,
            "city": city,
            "state": state,
            "alternate_phone": alternate_phone,
            "updated_at": now,
            "last_updated": now
        }


        result = users.update_one(
            {
                "_id": client_object_id
            },
            {
                "$set": update_data
            }
        )


        if result.matched_count == 0:
            return jsonify({
                "success": False,
                "message": "Client could not be updated."
            }), 404


        # -----------------------------------------------------
        # UPDATE CLIENT NAME IN CASES
        # -----------------------------------------------------

        cases.update_many(
            {
                "$or": [
                    {
                        "client_id":
                            client_object_id
                    },
                    {
                        "client_id":
                            str(client_object_id)
                    },
                    {
                        "user_id":
                            client_object_id
                    },
                    {
                        "user_id":
                            str(client_object_id)
                    }
                ]
            },
            {
                "$set": {
                    "client_name": name,
                    "client_phone": phone,
                    "client_email": email,
                    "updated_at": now
                }
            }
        )


        # -----------------------------------------------------
        # UPDATE CLIENT NAME IN HEARINGS
        # -----------------------------------------------------

        hearings.update_many(
            {
                "$or": [
                    {
                        "client_id":
                            client_object_id
                    },
                    {
                        "client_id":
                            str(client_object_id)
                    },
                    {
                        "user_id":
                            client_object_id
                    },
                    {
                        "user_id":
                            str(client_object_id)
                    }
                ]
            },
            {
                "$set": {
                    "client_name": name,
                    "updated_at": now
                }
            }
        )


        # -----------------------------------------------------
        # SUCCESS
        # -----------------------------------------------------

        return jsonify({
            "success": True,
            "message": "Client updated successfully."
        })


    except Exception as e:

        print(
            "UPDATE CLIENT ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message": "Unable to update client."
        }), 500


# =========================================================
# DELETE CLIENT
# =========================================================

@admin.route(
    "/api/clients/<client_id>",
    methods=["DELETE"]
)
def delete_client(client_id):

    if not is_admin_logged_in():
        return jsonify({
            "success": False,
            "message": "Unauthorized access."
        }), 401

    try:

        client_object_id = to_object_id(
            client_id
        )

        if not client_object_id:
            return jsonify({
                "success": False,
                "message": "Invalid client ID."
            }), 400


        client = users.find_one({
            "_id": client_object_id
        })

        if not client:
            return jsonify({
                "success": False,
                "message": "Client not found."
            }), 404


        # -----------------------------------------------------
        # CHECK CASES
        # -----------------------------------------------------

        client_cases_count = cases.count_documents({
            "$or": [
                {
                    "client_id":
                        client_object_id
                },
                {
                    "client_id":
                        str(client_object_id)
                },
                {
                    "user_id":
                        client_object_id
                },
                {
                    "user_id":
                        str(client_object_id)
                }
            ]
        })


        if client_cases_count > 0:

            return jsonify({
                "success": False,
                "message":
                    "This client has case records. "
                    "Please remove or transfer the cases first."
            }), 400


        # -----------------------------------------------------
        # DELETE RELATED APPOINTMENTS
        # -----------------------------------------------------

        appointments.delete_many({
            "$or": [
                {
                    "user_id":
                        client_object_id
                },
                {
                    "user_id":
                        str(client_object_id)
                }
            ]
        })


        # -----------------------------------------------------
        # DELETE RELATED HEARINGS
        # -----------------------------------------------------

        hearings.delete_many({
            "$or": [
                {
                    "client_id":
                        client_object_id
                },
                {
                    "client_id":
                        str(client_object_id)
                },
                {
                    "user_id":
                        client_object_id
                },
                {
                    "user_id":
                        str(client_object_id)
                }
            ]
        })


        # -----------------------------------------------------
        # DELETE NOTIFICATIONS
        # -----------------------------------------------------

        notifications.delete_many({
            "$or": [
                {
                    "user_id":
                        client_object_id
                },
                {
                    "recipient_user_id":
                        client_object_id
                }
            ]
        })


        # -----------------------------------------------------
        # DELETE DOCUMENTS
        # -----------------------------------------------------

        documents.delete_many({
            "$or": [
                {
                    "user_id":
                        client_object_id
                },
                {
                    "client_id":
                        client_object_id
                },
                {
                    "user_id":
                        str(client_object_id)
                },
                {
                    "client_id":
                        str(client_object_id)
                }
            ]
        })


        # -----------------------------------------------------
        # DELETE CLIENT
        # -----------------------------------------------------

        result = users.delete_one({
            "_id": client_object_id
        })


        if result.deleted_count == 0:

            return jsonify({
                "success": False,
                "message": "Client could not be deleted."
            }), 500


        return jsonify({
            "success": True,
            "message": "Client deleted successfully."
        })


    except Exception as e:

        print(
            "DELETE CLIENT ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message": "Unable to delete client."
        }), 500
    # =========================================================
# CASE REPORTS
# =========================================================

@admin.route("/reports")
def admin_reports():

    if not is_admin_logged_in():
        return admin_login_redirect()

    try:

        # -------------------------------------------------
        # GET ALL CASES INCLUDING ARCHIVED CASES
        # -------------------------------------------------

        all_cases = list(
            cases.find()
            .sort(
                "created_at",
                -1
            )
        )

        # -------------------------------------------------
        # PREPARE CASE DATA FOR TEMPLATE
        # -------------------------------------------------

        for case in all_cases:

            case["_id"] = str(
                case["_id"]
            )

            # Fill missing client name from users collection.
            if not case.get("client_name"):

                client_id = (
                    case.get("client_id")
                    or
                    case.get("user_id")
                )

                client_object_id = to_object_id(
                    client_id
                )

                if client_object_id:
                    client = users.find_one({
                        "_id": client_object_id
                    })

                    case["client_name"] = get_client_name(
                        client
                    )
                else:
                    case["client_name"] = "Unknown Client"

            case["case_id"] = case.get(
                "case_id",
                ""
            )

            case["case_number"] = case.get(
                "case_number",
                ""
            )

            case["case_title"] = case.get(
                "case_title",
                ""
            )

            case["case_type"] = case.get(
                "case_type",
                ""
            )

            case["filing_date"] = case.get(
                "filing_date",
                ""
            )

            case["status"] = case.get(
                "status",
                "Active"
            ) or "Active"

        return render_template(
            "admin/admin_reports.html",
            cases=all_cases,
            notification_count=get_admin_notification_count(),
            unread_messages=get_unread_messages_count(),
            pending_appointments=get_pending_appointments_count()
        )

    except Exception as e:

        print(
            "ADMIN REPORT PAGE ERROR:",
            e
        )

        return render_template(
            "admin/admin_reports.html",
            cases=[],
            notification_count=0,
            unread_messages=0,
            pending_appointments=0,
            error="Unable to load case reports."
        )


# =========================================================
# REPORT CASE SEARCH
# Search by Case Name / Case Number / Case ID
# =========================================================

@admin.route(
    "/api/reports/search",
    methods=["GET"]
)
def search_report_cases():

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message": "Unauthorized access."
        }), 401

    try:

        search = request.args.get(
            "q",
            ""
        ).strip()

        if not search:

            return jsonify({
                "success": True,
                "cases": []
            })

        regex = {
            "$regex": search,
            "$options": "i"
        }

        query = {
            "$or": [
                {
                    "case_title": regex
                },
                {
                    "case_number": regex
                },
                {
                    "case_id": regex
                },
                {
                    "client_name": regex
                },
                {
                    "case_type": regex
                },
                {
                    "court": regex
                }
            ]
        }

        case_list = list(
            cases.find(query)
            .sort("created_at", -1)
            .limit(10)
        )

        result = []

        for case in case_list:

            result.append({
                "_id": str(case["_id"]),

                "case_id": case.get(
                    "case_id",
                    ""
                ),

                "case_title": case.get(
                    "case_title",
                    ""
                ),

                "case_number": case.get(
                    "case_number",
                    ""
                ),

                "case_type": case.get(
                    "case_type",
                    ""
                ),

                "client_name": case.get(
                    "client_name",
                    ""
                ),

                "status": case.get(
                    "status",
                    ""
                ),

                "court": case.get(
                    "court",
                    ""
                )
            })

        return jsonify({
            "success": True,
            "cases": result
        })

    except Exception as e:

        print(
            "REPORT SEARCH ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message": "Unable to search cases."
        }), 500


# =========================================================
# GENERATE COMPLETE CASE REPORT
# =========================================================

@admin.route(
    "/reports/<case_id>"
)
def generate_case_report(case_id):

    if not is_admin_logged_in():
        return admin_login_redirect()

    try:

        case_object_id = to_object_id(
            case_id
        )

        if not case_object_id:

            return redirect(
                url_for(
                    "admin.admin_reports"
                )
            )

        # -------------------------------------------------
        # CASE
        # -------------------------------------------------

        case = cases.find_one({
            "_id": case_object_id
        })

        if not case:

            return redirect(
                url_for(
                    "admin.admin_reports"
                )
            )

        # -------------------------------------------------
        # CLIENT
        # -------------------------------------------------

        client = None

        client_id = (
            case.get("client_id")
            or
            case.get("user_id")
        )

        client_object_id = to_object_id(
            client_id
        )

        if client_object_id:

            client = users.find_one({
                "_id": client_object_id
            })

        # -------------------------------------------------
        # HEARING HISTORY
        # -------------------------------------------------

        case_hearings = list(
            hearings.find({
                "$or": [
                    {
                        "case_id":
                            case_object_id
                    },
                    {
                        "case_id":
                            str(case_object_id)
                    }
                ]
            }).sort(
                [
                    (
                        "hearing_date",
                        -1
                    )
                ]
            )
        )

        # -------------------------------------------------
        # DOCUMENTS
        # -------------------------------------------------

        case_documents = list(
            documents.find({
                "$or": [
                    {
                        "case_id":
                            case_object_id
                    },
                    {
                        "case_id":
                            str(case_object_id)
                    }
                ]
            }).sort(
                [
                    (
                        "created_at",
                        -1
                    )
                ]
            )
        )

        # -------------------------------------------------
        # RELATED APPOINTMENTS
        # -------------------------------------------------

        case_appointments = []

        # First preference: an explicit case_id link.
        exact_case_appointment_query = {
            "$or": [
                {
                    "case_id":
                        case_object_id
                },
                {
                    "case_id":
                        str(case_object_id)
                },
                {
                    "linked_case_id":
                        case_object_id
                },
                {
                    "linked_case_id":
                        str(case_object_id)
                }
            ]
        }

        case_appointments = list(
            appointments.find(
                exact_case_appointment_query
            ).sort(
                "appointment_date",
                -1
            ).limit(100)
        )

        # Existing appointments in the current database may not yet
        # have a case_id. In that case, use the client + case type
        # as the best available relationship instead of showing all
        # appointments blindly.
        if not case_appointments and client_object_id:

            client_match = {
                "$or": [
                    {
                        "user_id":
                            client_object_id
                    },
                    {
                        "user_id":
                            str(client_object_id)
                    },
                    {
                        "client_id":
                            client_object_id
                    },
                    {
                        "client_id":
                            str(client_object_id)
                    }
                ]
            }

            case_type_value = str(
                case.get("case_type")
                or ""
            ).strip()

            if case_type_value:

                case_appointments = list(
                    appointments.find({
                        "$and": [
                            client_match,
                            {
                                "case_type":
                                    case_type_value
                            }
                        ]
                    }).sort(
                        "appointment_date",
                        -1
                    ).limit(100)
                )

            # Final compatibility fallback for old data.
            if not case_appointments:

                case_appointments = list(
                    appointments.find(
                        client_match
                    ).sort(
                        "appointment_date",
                        -1
                    ).limit(100)
                )

        # -------------------------------------------------
        # PREPARE CLIENT DATA
        # -------------------------------------------------

        if client:

            client_name = (
                get_client_name(client)
            )

            client_email = (
                client.get(
                    "email",
                    ""
                )
            )

            client_phone = (
                client.get("phone")
                or
                client.get("mobile")
                or
                client.get("mobile_number")
                or
                ""
            )

        else:

            client_name = (
                case.get(
                    "client_name",
                    "Client"
                )
            )

            client_email = (
                case.get(
                    "client_email",
                    ""
                )
            )

            client_phone = (
                case.get(
                    "client_phone",
                    ""
                )
            )

        # -------------------------------------------------
        # DOCUMENT FILE STATUS
        # -------------------------------------------------

        prepared_documents = []

        for document in case_documents:

            file_path = resolve_document_path(
                document
            )

            prepared_documents.append({

                "id":
                    str(
                        document.get(
                            "_id"
                        )
                    ),

                "file_name":
                    document.get(
                        "file_name"
                    )
                    or
                    document.get(
                        "stored_filename"
                    )
                    or
                    "Document",

                "document_type":
                    document.get(
                        "document_type"
                    )
                    or
                    document.get(
                        "type"
                    )
                    or
                    "Legal Document",

                "uploaded_at":
                    document.get(
                        "created_at"
                    ),

                "available":
                    bool(file_path)

            })

        # -------------------------------------------------
        # REPORT
        # -------------------------------------------------

        report = {

            "generated_at":
                datetime.utcnow(),

            "case": case,

            "client": {

                "name":
                    client_name,

                "email":
                    client_email,

                "phone":
                    client_phone

            },

            "hearings":
                case_hearings,

            "documents":
                prepared_documents,

            "appointments":
                case_appointments

        }

        return render_template(

            "admin/admin_case_report.html",

            report=report,

            case=case,

            client=client,

            case_hearings=case_hearings,

            case_documents=prepared_documents,

            case_appointments=case_appointments,

            notification_count=
                get_admin_notification_count(),

            unread_messages=
                get_unread_messages_count(),

            pending_appointments=
                get_pending_appointments_count()

        )

    except Exception as e:

        print(
            "CASE REPORT ERROR:",
            e
        )

        return redirect(
            url_for(
                "admin.admin_reports",
                error="Unable to generate report."
            )
        )
    # =========================================================
# GET CLIENT DEFAULT CASE TYPE
# Automatically finds case type for selected client
# Priority:
# 1. Latest existing case
# 2. Latest appointment
# =========================================================

@admin.route(
    "/api/clients/<client_id>/case-type",
    methods=["GET"]
)
def get_client_default_case_type(client_id):

    if not is_admin_logged_in():

        return jsonify({
            "success": False,
            "message": "Unauthorized access."
        }), 401

    try:

        client_object_id = to_object_id(
            client_id
        )

        if not client_object_id:

            return jsonify({
                "success": False,
                "message": "Invalid client ID."
            }), 400


        # -------------------------------------------------
        # 1. CHECK LATEST EXISTING CASE
        # -------------------------------------------------

        latest_case = cases.find_one(
            {
                "$or": [
                    {
                        "client_id":
                            client_object_id
                    },
                    {
                        "client_id":
                            str(client_object_id)
                    },
                    {
                        "user_id":
                            client_object_id
                    },
                    {
                        "user_id":
                            str(client_object_id)
                    }
                ],

                "is_deleted": {
                    "$ne": True
                },

                "case_type": {
                    "$exists": True,
                    "$nin": ["", None]
                }
            },
            sort=[
                ("updated_at", -1),
                ("created_at", -1)
            ]
        )


        if latest_case:

            return jsonify({
                "success": True,
                "case_type":
                    latest_case.get(
                        "case_type",
                        ""
                    ),
                "source": "case"
            })


        # -------------------------------------------------
        # 2. IF NO CASE, CHECK LATEST APPOINTMENT
        # -------------------------------------------------

        latest_appointment = appointments.find_one(
            {
                "$or": [
                    {
                        "user_id":
                            client_object_id
                    },
                    {
                        "user_id":
                            str(client_object_id)
                    }
                ],

                "case_type": {
                    "$exists": True,
                    "$nin": ["", None]
                }
            },
            sort=[
                ("created_at", -1)
            ]
        )


        if latest_appointment:

            return jsonify({
                "success": True,
                "case_type":
                    latest_appointment.get(
                        "case_type",
                        ""
                    ),
                "source": "appointment"
            })


        # -------------------------------------------------
        # NO TYPE FOUND
        # -------------------------------------------------

        return jsonify({
            "success": True,
            "case_type": "",
            "source": None
        })


    except Exception as e:

        print(
            "CLIENT CASE TYPE ERROR:",
            e
        )

        return jsonify({
            "success": False,
            "message":
                "Unable to get client case type."
        }), 500

    
@admin.route("/payments/generate/<appointment_id>", methods=["POST"])
def admin_generate_payment(appointment_id):
    """Generate a payment request for an approved/completed appointment."""
    if not is_admin_logged_in():
        return redirect(url_for("admin.admin_login"))

    try:
        appointment_oid = ObjectId(appointment_id)
    except Exception:
        flash("Invalid appointment selected.", "error")
        return redirect(url_for("admin.admin_payments"))

    appointment = appointments.find_one({"_id": appointment_oid})
    if not appointment:
        flash("Appointment was not found.", "error")
        return redirect(url_for("admin.admin_payments"))

    if str(appointment.get("payment_status", "")).strip().lower() == "paid":
        flash("This appointment is already paid.", "error")
        return redirect(url_for("admin.admin_payments"))

    if appointment.get("payment_code"):
        flash("A payment request has already been generated for this appointment.", "error")
        return redirect(url_for("admin.admin_payments"))

    allowed_statuses = {"Approved", "Completed", "Payment Submitted"}
    if appointment.get("status") not in allowed_statuses:
        flash("Payment can be generated only for an approved or completed appointment.", "error")
        return redirect(url_for("admin.admin_payments"))

    appointment_date = str(appointment.get("appointment_date", "") or "").strip()
    appointment_time = str(appointment.get("appointment_time", "") or "").strip()
    if not appointment_date or not appointment_time:
        flash("Appointment date and time are required before generating payment.", "error")
        return redirect(url_for("admin.admin_payments"))

    # Validate the stored appointment date/time instead of accepting incomplete data.
    valid_datetime = False
    for date_format in ("%Y-%m-%d %H:%M", "%Y-%m-%d %I:%M %p"):
        try:
            datetime.strptime(f"{appointment_date} {appointment_time}", date_format)
            valid_datetime = True
            break
        except ValueError:
            continue
    if not valid_datetime:
        flash("Appointment date or time is invalid. Please correct it before generating payment.", "error")
        return redirect(url_for("admin.admin_payments"))

    raw_amount = str(request.form.get("amount", "") or "").strip().replace(",", "")
    try:
        amount = float(raw_amount)
    except (TypeError, ValueError):
        amount = 0

    if amount <= 0 or amount != amount or amount > 10000000:
        flash("Enter a valid payment amount greater than ₹0.", "error")
        return redirect(url_for("admin.admin_payments"))

    now = datetime.utcnow()
    payment_code = f"LE-PAY-{now.strftime('%Y%m%d')}-{secrets.token_hex(3).upper()}"
    user_id = appointment.get("user_id")

    appointments.update_one(
        {"_id": appointment_oid},
        {"$set": {
            "payment_code": payment_code,
            "payment_amount": round(amount, 2),
            "payment_currency": "INR",
            "payment_status": "Generated",
            "payment_method": None,
            "payment_generated_at": now,
            "updated_at": now
        }}
    )

    payments.update_one(
        {"appointment_id": appointment_oid},
        {
            "$set": {
                "appointment_id": appointment_oid,
                "appointment_number": appointment.get("appointment_id"),
                "user_id": user_id,
                "payment_code": payment_code,
                "amount": round(amount, 2),
                "currency": "INR",
                "status": "Generated",
                "payment_method": None,
                "updated_at": now
            },
            "$setOnInsert": {"created_at": now}
        },
        upsert=True
    )

    notifications.insert_one({
        "user_id": user_id,
        "recipient_user_id": user_id,
        "appointment_id": appointment_oid,
        "title": "Payment Generated",
        "message": f"A payment of ₹{amount:,.2f} has been generated for appointment {appointment.get('appointment_id', '')}.",
        "type": "Payment",
        "status": "unread",
        "sender": "admin",
        "created_at": now,
        "updated_at": now
    })

    flash(f"Payment generated successfully for {appointment.get('appointment_id', 'the appointment')}.", "success")
    return redirect(url_for("admin.admin_payments"))


@admin.route("/payments/mark-paid/<appointment_id>", methods=["POST"])
def admin_mark_payment_paid(appointment_id):
    if not is_admin_logged_in():
        return redirect(url_for("admin.admin_login"))

    try:
        appointment_oid = ObjectId(appointment_id)
    except Exception:
        flash("Invalid appointment selected.", "error")
        return redirect(url_for("admin.admin_payments"))

    appointment = appointments.find_one({"_id": appointment_oid})
    if not appointment:
        flash("Appointment was not found.", "error")
        return redirect(url_for("admin.admin_payments"))

    if str(appointment.get("payment_status", "")).strip().lower() == "paid":
        flash("This payment is already marked as Paid.", "success")
        return redirect(url_for("admin.admin_payments"))

    payment_record = payments.find_one({"appointment_id": appointment_oid}) or {}
    payment_method = appointment.get("payment_method") or payment_record.get("payment_method")
    if str(payment_method or "").strip().lower() != "cash":
        flash("Only Cash payments can be confirmed by the admin.", "error")
        return redirect(url_for("admin.admin_payments"))

    payment_code = appointment.get("payment_code") or payment_record.get("payment_code")
    try:
        amount = float(appointment.get("payment_amount", payment_record.get("amount", 0)) or 0)
    except (TypeError, ValueError):
        amount = 0
    if amount <= 0 or not payment_code:
        flash("A valid generated payment request is required before confirming cash.", "error")
        return redirect(url_for("admin.admin_payments"))

    now = datetime.utcnow()
    appointments.update_one(
        {"_id": appointment_oid},
        {"$set": {
            "payment_code": payment_code,
            "payment_amount": amount,
            "payment_method": "Cash",
            "payment_status": "Paid",
            "paid_at": now,
            "updated_at": now,
            "status": "Completed"
        }}
    )

    payments.update_one(
        {"appointment_id": appointment_oid},
        {
            "$set": {
                "appointment_id": appointment_oid,
                "appointment_number": appointment.get("appointment_id"),
                "user_id": appointment.get("user_id"),
                "payment_code": payment_code,
                "amount": amount,
                "currency": appointment.get("payment_currency", "INR"),
                "status": "Paid",
                "payment_method": "Cash",
                "paid_at": now,
                "updated_at": now
            },
            "$setOnInsert": {"created_at": now}
        },
        upsert=True
    )

    notifications.insert_one({
        "user_id": appointment.get("user_id"),
        "recipient_user_id": appointment.get("user_id"),
        "appointment_id": appointment_oid,
        "title": "Cash Payment Confirmed",
        "message": "Your cash payment has been confirmed by the admin. Your receipt is now available.",
        "type": "Payment",
        "status": "unread",
        "sender": "admin",
        "created_at": now,
        "updated_at": now
    })

    flash(f"Cash payment for {appointment.get('appointment_id', 'the appointment')} has been marked as Paid.", "success")
    return redirect(url_for("admin.admin_payments"))


@admin.route("/payments/receipt/<appointment_id>")
def admin_payment_receipt(appointment_id):
    if not is_admin_logged_in():
        return redirect(url_for("admin.admin_login"))

    try:
        appointment_oid = ObjectId(appointment_id)
    except Exception:
        flash("Invalid appointment selected.", "error")
        return redirect(url_for("admin.admin_payments"))

    appointment = appointments.find_one({"_id": appointment_oid})
    if not appointment or str(appointment.get("payment_status", "")).lower() != "paid":
        flash("A receipt is available only for completed payments.", "error")
        return redirect(url_for("admin.admin_payments"))

    payment_record = payments.find_one({"appointment_id": appointment_oid}) or {}
    for target, sources in {
        "paid_at": (payment_record.get("paid_at"), appointment.get("paid_at")),
        "payment_id": (payment_record.get("razorpay_payment_id"), payment_record.get("transaction_id"), appointment.get("payment_id")),
        "payment_method": (payment_record.get("payment_method"), appointment.get("payment_method")),
        "payment_amount": (payment_record.get("amount"), appointment.get("payment_amount")),
        "payment_code": (payment_record.get("payment_code"), appointment.get("payment_code"))
    }.items():
        for value in sources:
            if value not in (None, ""):
                appointment[target] = value
                break

    try:
        appointment["receipt_amount"] = float(appointment.get("payment_amount", 0) or 0)
    except (TypeError, ValueError):
        appointment["receipt_amount"] = 0

    return render_template("admin/admin_payment_receipt.html", appointment=appointment)


@admin.route("/payments")
def admin_payments():
    if not is_admin_logged_in():
        return redirect(url_for("admin.admin_login"))

    payment_documents = list(payments.find())
    payment_by_appointment = {
        str(doc.get("appointment_id", "")): doc
        for doc in payment_documents
    }
    payment_rows = []
    matched_payment_ids = set()

    def fmt_datetime(value):
        if not value:
            return "—"
        if isinstance(value, datetime):
            if value.tzinfo is None:
                value = value + timedelta(hours=5, minutes=30)
            else:
                from zoneinfo import ZoneInfo
                value = value.astimezone(ZoneInfo("Asia/Kolkata"))
            return value.strftime("%d %b %Y, %I:%M %p")
        return str(value)

    def sort_timestamp(value):
        """Numeric key so dates sort chronologically, not alphabetically."""
        if isinstance(value, datetime):
            try:
                return value.timestamp()
            except Exception:
                return 0
        if value:
            try:
                parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
                return parsed.timestamp()
            except Exception:
                for date_format in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
                    try:
                        return datetime.strptime(str(value), date_format).timestamp()
                    except Exception:
                        pass
        return 0

    all_appointments = list(appointments.find())
    for appointment in all_appointments:
        appointment_key = str(appointment.get("_id", ""))
        payment_doc = payment_by_appointment.get(appointment_key, {})
        if payment_doc:
            matched_payment_ids.add(appointment_key)

        payment_code = appointment.get("payment_code") or payment_doc.get("payment_code")
        raw_status = payment_doc.get("status") or appointment.get("payment_status") or "Generated"
        method = payment_doc.get("payment_method") or appointment.get("payment_method") or ""
        method_lower = str(method).strip().lower()
        status_lower = str(raw_status).strip().lower()

        try:
            amount_value = float(payment_doc.get("amount", appointment.get("payment_amount", 0)) or 0)
        except (TypeError, ValueError):
            amount_value = 0

        has_payment = bool(
            payment_doc
            or payment_code
            or amount_value > 0
            or status_lower in {"paid", "pending", "generated", "cash pending"}
        )
        if not has_payment:
            continue

        is_paid = status_lower == "paid"
        is_cash_pending = method_lower == "cash" and status_lower in {"pending", "cash pending"}
        display_status = "Paid" if is_paid else ("Cash Pending" if is_cash_pending else "Generated")

        user = None
        user_id = appointment.get("user_id") or payment_doc.get("user_id")
        if user_id:
            user_oid = to_object_id(user_id)
            lookup = [{"_id": user_id}]
            if user_oid:
                lookup.append({"_id": user_oid})
            user = users.find_one({"$or": lookup})

        client_name = appointment.get("full_name") or appointment.get("client_name") or get_client_name(user)
        if client_name == "Unknown Client" and payment_doc.get("client_name"):
            client_name = payment_doc.get("client_name")

        online_method = payment_doc.get("online_payment_method") or appointment.get("online_payment_method")
        method_label = method or "Awaiting Selection"
        if method_lower == "online" and online_method:
            method_label = f"Online ({str(online_method).upper()})"

        transaction_id = (
            payment_doc.get("razorpay_payment_id")
            or payment_doc.get("transaction_id")
            or appointment.get("payment_id")
            or appointment.get("transaction_id")
        )
        paid_at = payment_doc.get("paid_at") or appointment.get("paid_at")
        generated_at = (
            payment_doc.get("created_at")
            or appointment.get("payment_generated_at")
            or payment_doc.get("updated_at")
            or appointment.get("created_at")
        )
        activity_at = (
            paid_at
            or payment_doc.get("updated_at")
            or appointment.get("updated_at")
            or generated_at
        )

        payment_rows.append({
            "id": appointment_key,
            "appointment_number": appointment.get("appointment_id") or payment_doc.get("appointment_number") or appointment_key[:8].upper(),
            "client_name": client_name,
            "email": appointment.get("email") or (user or {}).get("email", ""),
            "case_type": appointment.get("case_type") or payment_doc.get("case_type") or "—",
            "appointment_date": appointment.get("appointment_date") or payment_doc.get("appointment_date") or "—",
            "appointment_time": appointment.get("appointment_time") or payment_doc.get("appointment_time") or "—",
            "amount": amount_value,
            "payment_code": payment_code or "—",
            "payment_method": method_label,
            "payment_method_key": method_lower,
            "transaction_id": transaction_id or "Not generated yet",
            "payment_date": fmt_datetime(paid_at) if paid_at else fmt_datetime(generated_at),
            "payment_date_label": "Paid on" if paid_at else "Generated on",
            "created_at": fmt_datetime(generated_at),
            "status": display_status,
            "is_cash_pending": is_cash_pending,
            "is_paid": is_paid,
            "_sort_timestamp": sort_timestamp(activity_at)
        })

    # Retain legacy payment records whose appointment was removed.
    for payment_doc in payment_documents:
        appointment_key = str(payment_doc.get("appointment_id", ""))
        if appointment_key in matched_payment_ids:
            continue
        try:
            amount_value = float(payment_doc.get("amount", 0) or 0)
        except (TypeError, ValueError):
            amount_value = 0
        raw_status = str(payment_doc.get("status", "Generated") or "Generated")
        method = str(payment_doc.get("payment_method", "") or "")
        is_paid = raw_status.strip().lower() == "paid"
        is_cash_pending = method.strip().lower() == "cash" and raw_status.strip().lower() in {"pending", "cash pending"}
        activity_at = payment_doc.get("paid_at") or payment_doc.get("updated_at") or payment_doc.get("created_at")
        payment_rows.append({
            "id": "",
            "appointment_number": payment_doc.get("appointment_number") or "—",
            "client_name": payment_doc.get("client_name") or "Unknown Client",
            "email": "",
            "case_type": payment_doc.get("case_type") or "—",
            "appointment_date": payment_doc.get("appointment_date") or "—",
            "appointment_time": payment_doc.get("appointment_time") or "—",
            "amount": amount_value,
            "payment_code": payment_doc.get("payment_code") or "—",
            "payment_method": method or "Awaiting Selection",
            "payment_method_key": method.strip().lower(),
            "transaction_id": payment_doc.get("razorpay_payment_id") or payment_doc.get("transaction_id") or "Not generated yet",
            "payment_date": fmt_datetime(payment_doc.get("paid_at") or payment_doc.get("created_at")),
            "payment_date_label": "Paid on" if is_paid else "Generated on",
            "created_at": fmt_datetime(payment_doc.get("created_at")),
            "status": "Paid" if is_paid else ("Cash Pending" if is_cash_pending else "Generated"),
            "is_cash_pending": is_cash_pending,
            "is_paid": is_paid,
            "_sort_timestamp": sort_timestamp(activity_at)
        })

    # Newest payment activity first (paid_at for completed payments, generated_at otherwise).
    payment_rows.sort(key=lambda row: row.get("_sort_timestamp", 0), reverse=True)
    for row in payment_rows:
        row.pop("_sort_timestamp", None)

    total_collected = sum(row["amount"] for row in payment_rows if row["is_paid"])
    online_received = sum(
        row["amount"] for row in payment_rows
        if row["is_paid"] and row["payment_method_key"] == "online"
    )
    cash_received = sum(
        row["amount"] for row in payment_rows
        if row["is_paid"] and row["payment_method_key"] == "cash"
    )
    pending_total = sum(row["amount"] for row in payment_rows if not row["is_paid"])

    return render_template(
        "admin/admin_payments.html",
        payments=payment_rows,
        total_collected=total_collected,
        online_received=online_received,
        cash_received=cash_received,
        pending_total=pending_total,
        notification_count=get_admin_notification_count()
    )

