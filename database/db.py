from pymongo import MongoClient


# =========================================================
# MONGODB CONNECTION
# =========================================================

client = MongoClient(
    "mongodb://localhost:27017/"
)


# =========================================================
# DATABASE
# =========================================================

db = client["advocate_db"]


# =========================================================
# COLLECTIONS
# =========================================================

users = db["users"]

appointments = db["appointments"]

cases = db["cases"]

hearings = db["hearings"]

contacts = db["contacts"]

notifications = db["notifications"]

documents = db["documents"]

availability_settings = db["availability_settings"]

blocked_dates = db["blocked_dates"]

documents = db["documents"]

payments = db["payments"]


# =========================================================
# TEST CONNECTION
# =========================================================

try:
    client.admin.command("ping")
    print("MongoDB Connected Successfully ✅")

except Exception as e:
    print("MongoDB Connection Error:", e)