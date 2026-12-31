from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    jsonify,
    send_from_directory,
    send_file
)

from datetime import datetime
from dotenv import load_dotenv
import os

from werkzeug.utils import secure_filename
from bson import ObjectId


# =========================================================
# LOAD ENVIRONMENT VARIABLES
# =========================================================

load_dotenv()


# =========================================================
# DATABASE
# =========================================================

from database.db import (
    users,
    appointments,
    cases,
    hearings,
    contacts,
    notifications,
    documents
)


# =========================================================
# BLUEPRINTS
# =========================================================

from auth.routes import auth
from admin_routes import admin


# =========================================================
# FLASK APP
# =========================================================

app = Flask(__name__)


# =========================================================
# SECRET KEY
# =========================================================

app.secret_key = os.getenv(
    "SECRET_KEY",
    "legalease_secret_key"
)


# =========================================================
# UPLOAD CONFIGURATION
# =========================================================

BASE_DIR = os.path.abspath(
    os.path.dirname(__file__)
)

UPLOAD_FOLDER = os.path.join(
    BASE_DIR,
    "uploads"
)

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# Maximum file upload size = 20 MB
app.config["MAX_CONTENT_LENGTH"] = (
    20 * 1024 * 1024
)


# =========================================================
# ALLOWED FILE TYPES
# =========================================================

ALLOWED_EXTENSIONS = {
    "pdf",
    "doc",
    "docx",
    "jpg",
    "jpeg",
    "png",
    "gif",
    "webp",
    "xls",
    "xlsx",
    "csv"
}


# =========================================================
# HELPER - ALLOWED FILE
# =========================================================

def allowed_file(filename):

    return (
        "." in filename
        and
        filename.rsplit(
            ".",
            1
        )[1].lower()
        in ALLOWED_EXTENSIONS
    )


# =========================================================
# HELPER - CURRENT USER ID
# =========================================================

def get_current_user_id():

    if "user_id" not in session:
        return None

    user_id = session["user_id"]

    try:

        return ObjectId(
            str(user_id)
        )

    except Exception:

        return user_id


# =========================================================
# REGISTER BLUEPRINTS
# =========================================================

app.register_blueprint(auth)

app.register_blueprint(admin)


# =========================================================
# HOME / INDEX
# =========================================================

@app.route("/")
def index():

    if "visited" not in session:

        session["visited"] = True

        return render_template(
            "index.html"
        )

    return render_template(
        "index.html"
    )


# =========================================================
# HOME
# =========================================================

@app.route("/home")
def home():

    return render_template(
        "home.html"
    )


# =========================================================
# CRIMINAL LAW
# =========================================================
@app.route("/criminal-law")
def criminal_law():
    return render_template("criminal-law.html")
@app.route("/civil-law")
def civil_law():
    return render_template("civil-law.html")
@app.route("/family-law")
def family_law():
    return render_template("family-law.html")
@app.route("/property-law")
def property_law():
    return render_template("property-law.html")
@app.route("/corporate-law")
def corporate_law():
    return render_template("corporate-law.html")
@app.route("/consumer-law")
def consumer_law():
    return render_template("consumer-law.html")

# =========================================================
# CONTACT
# =========================================================

@app.route(
    "/contact",
    methods=["GET", "POST"]
)
def contact():

    # -----------------------------------------------------
    # LOGIN REQUIRED
    # -----------------------------------------------------

    if "user_id" not in session:
        session["next_page"] = "contact"
        return redirect(url_for("auth.login"))

    # -----------------------------------------------------
    # GET CURRENT CLIENT FROM DATABASE
    # -----------------------------------------------------

    try:
        user_object_id = ObjectId(str(session["user_id"]))
    except Exception:
        session.clear()
        return redirect(url_for("auth.login"))

    user = users.find_one({"_id": user_object_id})

    if not user:
        session.clear()
        return redirect(url_for("auth.login"))

    # -----------------------------------------------------
    # GET
    # -----------------------------------------------------

    if request.method == "GET":
        return render_template(
            "contact.html",
            user=user,
            success=request.args.get("success"),
            error=request.args.get("error")
        )

    # -----------------------------------------------------
    # REGISTERED CLIENT INFORMATION
    # -----------------------------------------------------

    # Do not trust name/phone/email sent by the browser.
    name = (
        user.get("full_name")
        or user.get("name")
        or ""
    ).strip()

    phone = str(user.get("mobile") or "").strip()
    email = str(user.get("email") or "").strip().lower()

    subject = request.form.get("subject", "").strip()
    message = request.form.get("message", "").strip()

    # -----------------------------------------------------
    # VALIDATION
    # -----------------------------------------------------

    def contact_error(text):
        return render_template(
            "contact.html",
            user=user,
            error=text
        )

    if not name:
        return contact_error("Your registered full name is missing. Please update your profile.")

    if not phone:
        return contact_error("Your registered mobile number is missing. Please update your profile.")

    if not phone.isdigit():
        return contact_error("Your registered mobile number is invalid. Please update your profile.")

    if len(phone) != 10:
        return contact_error("Your registered mobile number must contain 10 digits.")

    if not email:
        return contact_error("Your registered email address is missing. Please update your profile.")

    if not message:
        return contact_error("Please enter your message.")

    # -----------------------------------------------------
    # SAVE CONTACT
    # -----------------------------------------------------

    contacts.insert_one({
        "user_id": session["user_id"],
        "name": name,
        "phone": phone,
        "email": email,
        "subject": subject,
        "message": message,
        "status": "Unread",
        "created_at": datetime.utcnow()
    })

    # -----------------------------------------------------
    # CLIENT NOTIFICATION
    # -----------------------------------------------------

    notifications.insert_one({
        "user_id": get_current_user_id(),
        "title": "Message Sent",
        "message": "Your contact message has been submitted successfully.",
        "type": "contact",
        "status": "unread",
        "created_at": datetime.utcnow()
    })

    # -----------------------------------------------------
    # ADMIN NOTIFICATION
    # -----------------------------------------------------

    notifications.insert_one({
        "user_id": "admin",
        "title": "New Contact Message",
        "message": f"New message received from {name}.",
        "type": "contact",
        "status": "unread",
        "created_at": datetime.utcnow()
    })

    return redirect(
        url_for(
            "contact",
            success="Your message has been sent successfully!"
        )
    )


# =========================================================
# ABOUT
# =========================================================

@app.route("/about")
def about():

    return render_template(
        "about.html"
    )


# =========================================================
# FAQ
# =========================================================

@app.route("/faq")
def faq():

    return render_template(
        "FAQ.html"
    )


# =========================================================
# PRIVACY
# =========================================================

@app.route("/privacy")
def privacy():

    return render_template(
        "privacy.html"
    )


# =========================================================
# TERMS
# =========================================================

@app.route("/terms")
def terms():

    return render_template(
        "terms.html"
    )


# =========================================================
# RESET VISIT
# =========================================================

@app.route("/reset-visit")
def reset_visit():

    session.pop(
        "visited",
        None
    )

    return redirect(
        url_for("index")
    )


# =========================================================
# CLIENT DOCUMENT UPLOAD
# =========================================================

@app.route(
    "/api/client/documents/upload",
    methods=["POST"]
)
def client_upload_document():

    try:

        # -------------------------------------------------
        # LOGIN CHECK
        # -------------------------------------------------

        if "user_id" not in session:

            return jsonify({

                "success": False,

                "message":
                    "Please login first."

            }), 401


        client_object_id = get_current_user_id()


        if not client_object_id:

            return jsonify({

                "success": False,

                "message":
                    "Invalid user session."

            }), 401


        # -------------------------------------------------
        # FILE
        # -------------------------------------------------

        file = request.files.get(
            "document"
        )


        if not file:

            return jsonify({

                "success": False,

                "message":
                    "Please select a document."

            }), 400


        if not file.filename:

            return jsonify({

                "success": False,

                "message":
                    "Please select a valid file."

            }), 400


        # -------------------------------------------------
        # FILE TYPE
        # -------------------------------------------------

        if not allowed_file(
            file.filename
        ):

            return jsonify({

                "success": False,

                "message":
                    "This file type is not allowed."

            }), 400


        # -------------------------------------------------
        # CASE ID
        # -------------------------------------------------

        case_id = request.form.get(
            "case_id",
            ""
        ).strip()


        if not case_id:

            return jsonify({

                "success": False,

                "message":
                    "Please select a case."

            }), 400


        # -------------------------------------------------
        # CONVERT CASE ID
        # -------------------------------------------------

        try:

            case_object_id = ObjectId(
                case_id
            )

        except Exception:

            return jsonify({

                "success": False,

                "message":
                    "Invalid case ID."

            }), 400


        # -------------------------------------------------
        # VERIFY CASE BELONGS TO CLIENT
        # -------------------------------------------------

        client_case = cases.find_one({

            "_id":
                case_object_id,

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


        if not client_case:

            return jsonify({

                "success": False,

                "message":
                    "This case does not belong to your account."

            }), 403


        # -------------------------------------------------
        # DOCUMENT TYPE
        # -------------------------------------------------

        document_type = request.form.get(
            "document_type",
            "Other"
        ).strip()


        if not document_type:

            document_type = "Other"


        # -------------------------------------------------
        # ORIGINAL FILE NAME
        # -------------------------------------------------

        original_filename = secure_filename(
            file.filename
        )


        if not original_filename:

            return jsonify({

                "success": False,

                "message":
                    "Invalid file name."

            }), 400


        # -------------------------------------------------
        # EXTENSION
        # -------------------------------------------------

        extension = ""

        if "." in original_filename:

            extension = (
                original_filename
                .rsplit(".", 1)[-1]
                .lower()
            )


        # -------------------------------------------------
        # UNIQUE FILE NAME
        # -------------------------------------------------

        timestamp = datetime.utcnow().strftime(
            "%Y%m%d%H%M%S%f"
        )


        stored_filename = (
            f"{str(client_object_id)}_"
            f"{timestamp}_"
            f"{original_filename}"
        )


        stored_filename = secure_filename(
            stored_filename
        )


        # -------------------------------------------------
        # SAVE FILE
        # -------------------------------------------------

        file_path = os.path.join(

            app.config[
                "UPLOAD_FOLDER"
            ],

            stored_filename

        )


        file.save(
            file_path
        )


        # -------------------------------------------------
        # CLIENT DETAILS
        # -------------------------------------------------

        client = users.find_one({

            "_id":
                client_object_id

        })


        client_name = "Unknown Client"


        if client:

            client_name = (

                client.get("full_name")

                or

                client.get("name")

                or

                client.get("email")

                or

                "Unknown Client"

            )


        # -------------------------------------------------
        # SAVE DOCUMENT
        # -------------------------------------------------

        result = documents.insert_one({

            "user_id":
                client_object_id,

            "client_id":
                client_object_id,

            "client_name":
                client_name,

            "case_id":
                case_object_id,

            "case_number":
                client_case.get(
                    "case_number",
                    ""
                ),

            "case_code":
                client_case.get(
                    "case_id",
                    ""
                ),

            "case_title":
                client_case.get(
                    "case_title",
                    ""
                ),

            "file_name":
                original_filename,

            "filename":
                original_filename,

            "stored_filename":
                stored_filename,

            "file_path":
                file_path,

            "document_type":
                document_type,

            "extension":
                extension,

            "size":
                os.path.getsize(
                    file_path
                ),

            "uploaded_at":
                datetime.utcnow(),

            "created_at":
                datetime.utcnow()

        })


        # -------------------------------------------------
        # CLIENT NOTIFICATION
        # -------------------------------------------------

        notifications.insert_one({

            "user_id":
                client_object_id,

            "document_id":
                result.inserted_id,

            "case_id":
                case_object_id,

            "title":
                "Document Uploaded",

            "message":
                (
                    f"Your document "
                    f"'{original_filename}' "
                    f"has been uploaded successfully."
                ),

            "type":
                "document",

            "status":
                "unread",

            "created_at":
                datetime.utcnow()

        })


        # -------------------------------------------------
        # ADMIN NOTIFICATION
        # -------------------------------------------------

        notifications.insert_one({

            "user_id":
                "admin",

            "document_id":
                result.inserted_id,

            "case_id":
                case_object_id,

            "title":
                "New Document Uploaded",

            "message":
                (
                    f"{client_name} uploaded "
                    f"'{original_filename}' "
                    f"for case "
                    f"{client_case.get('case_id', '')}."
                ),

            "type":
                "document",

            "status":
                "unread",

            "created_at":
                datetime.utcnow()

        })


        # -------------------------------------------------
        # SUCCESS
        # -------------------------------------------------

        return jsonify({

            "success":
                True,

            "message":
                "Document uploaded successfully.",

            "document_id":
                str(result.inserted_id),

            "filename":
                original_filename

        }), 201


    except Exception as e:

        print(
            "CLIENT DOCUMENT UPLOAD ERROR:",
            e
        )

        return jsonify({

            "success":
                False,

            "message":
                "Unable to upload document."

        }), 500


# =========================================================
# CLIENT DOCUMENTS API
# =========================================================

@app.route(
    "/api/client/documents",
    methods=["GET"]
)
def client_documents():

    try:

        # -------------------------------------------------
        # LOGIN CHECK
        # -------------------------------------------------

        if "user_id" not in session:

            return jsonify({

                "success": False,

                "message":
                    "Please login first."

            }), 401


        object_id = get_current_user_id()


        if not object_id:

            return jsonify({

                "success": False,

                "message":
                    "Invalid user session."

            }), 401


        # -------------------------------------------------
        # FIND DOCUMENTS
        # -------------------------------------------------

        client_documents_list = list(

            documents.find({

                "$or": [

                    {
                        "user_id":
                            object_id
                    },

                    {
                        "user_id":
                            str(object_id)
                    },

                    {
                        "client_id":
                            object_id
                    },

                    {
                        "client_id":
                            str(object_id)
                    }

                ]

            }).sort(
                "uploaded_at",
                -1
            )

        )


        result = []


        for doc in client_documents_list:

            uploaded_at = doc.get(
                "uploaded_at"
            )


            if isinstance(
                uploaded_at,
                datetime
            ):

                uploaded_at = (
                    uploaded_at.isoformat()
                )


            case_id = doc.get(
                "case_id",
                ""
            )


            result.append({

                "id":
                    str(doc["_id"]),

                "name":
                    (
                        doc.get("file_name")
                        or
                        doc.get("filename")
                        or
                        "Document"
                    ),

                "document_type":
                    doc.get(
                        "document_type",
                        "Other"
                    ),

                "case_id":
                    str(case_id),

                "case_number":
                    doc.get(
                        "case_number",
                        ""
                    ),

                "case_title":
                    doc.get(
                        "case_title",
                        ""
                    ),

                "size":
                    doc.get(
                        "size",
                        0
                    ),

                "uploaded_at":
                    uploaded_at,

                "stored_filename":
                    doc.get(
                        "stored_filename",
                        ""
                    )

            })


        return jsonify({

            "success":
                True,

            "documents":
                result

        })


    except Exception as e:

        print(
            "CLIENT DOCUMENTS ERROR:",
            e
        )

        return jsonify({

            "success":
                False,

            "message":
                "Unable to load documents."

        }), 500


# =========================================================
# CLIENT DOCUMENT DOWNLOAD
# =========================================================

@app.route(
    "/api/client/documents/<document_id>/download",
    methods=["GET"]
)
def client_download_document(
    document_id
):

    try:

        # -------------------------------------------------
        # LOGIN CHECK
        # -------------------------------------------------

        if "user_id" not in session:

            return jsonify({

                "success":
                    False,

                "message":
                    "Please login first."

            }), 401


        # -------------------------------------------------
        # DOCUMENT ID
        # -------------------------------------------------

        try:

            document_object_id = ObjectId(
                document_id
            )

        except Exception:

            return jsonify({

                "success":
                    False,

                "message":
                    "Invalid document ID."

            }), 400


        client_id = get_current_user_id()


        # -------------------------------------------------
        # FIND DOCUMENT
        # -------------------------------------------------

        document = documents.find_one({

            "_id":
                document_object_id,

            "$or": [

                {
                    "user_id":
                        client_id
                },

                {
                    "user_id":
                        str(client_id)
                },

                {
                    "client_id":
                        client_id
                },

                {
                    "client_id":
                        str(client_id)
                }

            ]

        })


        if not document:

            return jsonify({

                "success":
                    False,

                "message":
                    "Document not found."

            }), 404


        # -------------------------------------------------
        # STORED FILE
        # -------------------------------------------------

        stored_filename = document.get(
            "stored_filename"
        )


        if not stored_filename:

            return jsonify({

                "success":
                    False,

                "message":
                    "File information not found."

            }), 404


        file_path = os.path.join(

            app.config[
                "UPLOAD_FOLDER"
            ],

            stored_filename

        )


        # -------------------------------------------------
        # CHECK FILE
        # -------------------------------------------------

        if not os.path.exists(
            file_path
        ):

            return jsonify({

                "success":
                    False,

                "message":
                    "File does not exist on server."

            }), 404


        # -------------------------------------------------
        # DOWNLOAD
        # -------------------------------------------------

        return send_file(

            file_path,

            as_attachment=True,

            download_name=(

                document.get(
                    "file_name"
                )

                or

                document.get(
                    "filename"
                )

                or

                "document"

            )

        )


    except Exception as e:

        print(
            "CLIENT DOCUMENT DOWNLOAD ERROR:",
            e
        )

        return jsonify({

            "success":
                False,

            "message":
                "Unable to download document."

        }), 500


# =========================================================
# CLIENT DOCUMENT DELETE
# =========================================================

@app.route(
    "/api/client/documents/<document_id>",
    methods=["DELETE"]
)
def client_delete_document(
    document_id
):

    try:

        # -------------------------------------------------
        # LOGIN CHECK
        # -------------------------------------------------

        if "user_id" not in session:

            return jsonify({

                "success":
                    False,

                "message":
                    "Please login first."

            }), 401


        # -------------------------------------------------
        # DOCUMENT ID
        # -------------------------------------------------

        try:

            document_object_id = ObjectId(
                document_id
            )

        except Exception:

            return jsonify({

                "success":
                    False,

                "message":
                    "Invalid document ID."

            }), 400


        client_id = get_current_user_id()


        # -------------------------------------------------
        # FIND ONLY CLIENT DOCUMENT
        # -------------------------------------------------

        document = documents.find_one({

            "_id":
                document_object_id,

            "$or": [

                {
                    "user_id":
                        client_id
                },

                {
                    "user_id":
                        str(client_id)
                },

                {
                    "client_id":
                        client_id
                },

                {
                    "client_id":
                        str(client_id)
                }

            ]

        })


        if not document:

            return jsonify({

                "success":
                    False,

                "message":
                    "Document not found or you do not have permission to delete it."

            }), 404


        # -------------------------------------------------
        # DELETE PHYSICAL FILE
        # -------------------------------------------------

        stored_filename = document.get(
            "stored_filename"
        )


        if stored_filename:

            file_path = os.path.join(

                app.config[
                    "UPLOAD_FOLDER"
                ],

                stored_filename

            )


            if os.path.exists(
                file_path
            ):

                try:

                    os.remove(
                        file_path
                    )

                except Exception as file_error:

                    print(
                        "FILE DELETE ERROR:",
                        file_error
                    )


        # -------------------------------------------------
        # DELETE MONGODB DOCUMENT
        # -------------------------------------------------

        documents.delete_one({

            "_id":
                document_object_id

        })


        # -------------------------------------------------
        # DELETE OLD NOTIFICATIONS
        # -------------------------------------------------

        notifications.delete_many({

            "document_id":
                document_object_id

        })


        # -------------------------------------------------
        # CLIENT NOTIFICATION
        # -------------------------------------------------

        notifications.insert_one({

            "user_id":
                client_id,

            "title":
                "Document Deleted",

            "message":
                (
                    f"Your document "
                    f"'{document.get('file_name', 'Document')}' "
                    f"has been deleted."
                ),

            "type":
                "document",

            "status":
                "unread",

            "created_at":
                datetime.utcnow()

        })


        # -------------------------------------------------
        # ADMIN NOTIFICATION
        # -------------------------------------------------

        notifications.insert_one({

            "user_id":
                "admin",

            "title":
                "Client Document Deleted",

            "message":
                (
                    f"{document.get('client_name', 'Client')} "
                    f"deleted document "
                    f"'{document.get('file_name', 'Document')}'."
                ),

            "type":
                "document",

            "status":
                "unread",

            "created_at":
                datetime.utcnow()

        })


        return jsonify({

            "success":
                True,

            "message":
                "Document deleted successfully."

        }), 200


    except Exception as e:

        print(
            "CLIENT DOCUMENT DELETE ERROR:",
            e
        )

        return jsonify({

            "success":
                False,

            "message":
                "Unable to delete document."

        }), 500


# =========================================================
# SERVE UPLOADED FILE
# =========================================================

@app.route(
    "/uploads/<filename>"
)
def uploaded_file(filename):

    return send_from_directory(

        app.config[
            "UPLOAD_FOLDER"
        ],

        filename

    )


# =========================================================
# TEST FLASK
# =========================================================

@app.route("/test")
def test():

    return "LegalEase Flask Server is Running!"


# =========================================================
# ERROR - FILE TOO LARGE
# =========================================================

@app.errorhandler(413)
def file_too_large(error):

    return jsonify({

        "success":
            False,

        "message":
            "File is too large. Maximum allowed size is 20 MB."

    }), 413


# =========================================================
# RUN
# =========================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )