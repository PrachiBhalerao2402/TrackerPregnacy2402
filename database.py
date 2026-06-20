# from pymongo import MongoClient
# import datetime

# # Connection to Local MongoDB
# client = MongoClient("mongodb://localhost:27017/")
# db = client['pregnancy_tracker_db']
# users_col = db['users']
# reports_col = db['reports']
# logs_col = db['daily_logs'] # New collection for symptoms/weight/movements

# def register_user(username, password, email):
#     if users_col.find_one({"username": username}):
#         return False, "Username already exists."
#     users_col.insert_one({"username": username, "password": password, "email": email, "created_at": datetime.datetime.now()})
#     return True, "Registration successful!"

# def verify_user(username, password):
#     return users_col.find_one({"username": username, "password": password}) is not None

# def save_full_report(username, vitals, ai_analysis):
#     return reports_col.insert_one({"username": username, "timestamp": datetime.datetime.now(), "vitals": vitals, "ai_analysis": ai_analysis})

# def save_log(username, log_type, log_data):
#     """Saves generic logs like Weight, Symptoms, or Kicks"""
#     return logs_col.insert_one({"username": username, "type": log_type, "timestamp": datetime.datetime.now(), "data": log_data})

# def get_user_history(username):
#     return list(reports_col.find({"username": username}).sort("timestamp", -1))

from pymongo import MongoClient
import datetime

client = MongoClient("mongodb://localhost:27017/")
db = client['pregnancy_tracker_db']
users_col = db['users']
reports_col = db['reports']
logs_col = db['daily_logs']

def register_user(username, password, email, due_date):
    if users_col.find_one({"username": username}):
        return False, "Username already exists."
    users_col.insert_one({
        "username": username, "password": password, 
        "email": email, "due_date": str(due_date),
        "created_at": datetime.datetime.now()
    })
    return True, "Registration successful!"

def verify_user(username, password):
    return users_col.find_one({"username": username, "password": password})

def save_full_report(username, vitals, ai_analysis):
    return reports_col.insert_one({
        "username": username, "timestamp": datetime.datetime.now(), 
        "vitals": vitals, "ai_analysis": ai_analysis
    })

def get_user_history(username):
    return list(reports_col.find({"username": username}).sort("timestamp", -1).limit(10))

def save_log(username, log_type, data):
    return logs_col.insert_one({
        "username": username, "type": log_type, 
        "timestamp": datetime.datetime.now(), "data": data
    })

def get_all_reports(username):
    # Returns all reports for the user, newest first
    return list(reports_col.find({"username": username}).sort("timestamp", -1))

def get_recent_vitals(username, limit=10):
    # Pulls the last 10 records to plot trends
    return list(reports_col.find({"username": username}).sort("timestamp", -1).limit(limit))