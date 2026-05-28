
import json
import os


DATA_FOLDER = os.path.join(os.path.dirname(__file__), "data")

USERS_FILE        = os.path.join(DATA_FOLDER, "users.json")
PARKING_FILE      = os.path.join(DATA_FOLDER, "parking_records.json")
PAYMENTS_FILE     = os.path.join(DATA_FOLDER, "payments.json")



def initialise_data_folder():
    """
    Creates the data folder and empty JSON files if they don't exist yet.
    This is called once when the system starts up.
    """
    # Create data folder if it doesn't exist
    if not os.path.exists(DATA_FOLDER):
        os.makedirs(DATA_FOLDER)

    # Create each file with an empty list if it doesn't exist
    for file_path in [USERS_FILE, PARKING_FILE, PAYMENTS_FILE]:
        if not os.path.exists(file_path):
            _write_json(file_path, [])



def _read_json(file_path):
    """
    Reads and returns data from a JSON file.
    
    Parameters:
        file_path (str): Full path to the JSON file.
    
    Returns:
        list or dict: Parsed JSON data, or empty list on error.
    """
    try:
        with open(file_path, "r") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def _write_json(file_path, data):
    """
    Writes data to a JSON file with pretty formatting.
    
    Parameters:
        file_path (str): Full path to the JSON file.
        data (list or dict): Data to write.
    """
    with open(file_path, "w") as file:
        json.dump(data, file, indent=4)



def load_users():
    """
    Loads all user accounts from the users JSON file.
    
    Returns:
        list: List of user dictionaries.
    """
    return _read_json(USERS_FILE)


def save_users(users):
    """
    Saves the full list of user accounts to the users JSON file.
    
    Parameters:
        users (list): Complete list of user dictionaries to save.
    """
    _write_json(USERS_FILE, users)


def find_user_by_username(username):
    """
    Searches for a user by their username (case-insensitive).
    
    Parameters:
        username (str): Username to search for.
    
    Returns:
        dict or None: The user dictionary if found, otherwise None.
    """
    users = load_users()
    for user in users:
        if user["username"].lower() == username.lower():
            return user
    return None


def add_user(user_dict):
    """
    Adds a new user to the users file.
    
    Parameters:
        user_dict (dict): The new user's data dictionary.
    """
    users = load_users()
    users.append(user_dict)
    save_users(users)



def load_parking_records():
    """
    Loads all parking records from the parking JSON file.
    
    Returns:
        list: List of parking record dictionaries.
    """
    return _read_json(PARKING_FILE)


def save_parking_records(records):
    """
    Saves the full list of parking records.
    
    Parameters:
        records (list): Complete list of parking record dictionaries.
    """
    _write_json(PARKING_FILE, records)


def add_parking_record(record_dict):
    """
    Adds a new parking record (vehicle entry) to the parking file.
    
    Parameters:
        record_dict (dict): The new parking record dictionary.
    """
    records = load_parking_records()
    records.append(record_dict)
    save_parking_records(records)


def find_active_record_by_plate(plate_number, mall_id):
    """
    Finds an active (not yet exited) parking record for a specific plate and mall.
    
    Parameters:
        plate_number (str): Vehicle plate number.
        mall_id (str): Mall identifier.
    
    Returns:
        dict or None: The active parking record, or None if not found.
    """
    records = load_parking_records()
    for record in records:
        if (record["plate_number"].upper() == plate_number.upper()
                and record["mall_id"] == mall_id
                and record["status"] == "active"):
            return record
    return None


def find_active_record_by_username(username):
    """
    Finds an active parking record for a specific customer (any mall).
    
    Parameters:
        username (str): The customer's username.
    
    Returns:
        dict or None: The active parking record, or None.
    """
    records = load_parking_records()
    for record in records:
        if (record["username"].lower() == username.lower()
                and record["status"] == "active"):
            return record
    return None


def update_parking_record(record_id, updates):
    """
    Updates an existing parking record by its record_id.
    
    Parameters:
        record_id (str): The unique ID of the parking record.
        updates (dict): Dictionary of fields to update.
    """
    records = load_parking_records()
    for record in records:
        if record["record_id"] == record_id:
            record.update(updates)
            break
    save_parking_records(records)


def count_active_vehicles_at_mall(mall_id):
    """
    Counts how many vehicles are currently parked at a specific mall.
    
    Parameters:
        mall_id (str): Mall identifier.
    
    Returns:
        int: Number of currently active vehicles.
    """
    records = load_parking_records()
    count = 0
    for record in records:
        if record["mall_id"] == mall_id and record["status"] == "active":
            count += 1
    return count


def get_records_by_username(username):
    """
    Gets all parking records (active and completed) for a specific customer.
    
    Parameters:
        username (str): The customer's username.
    
    Returns:
        list: All parking records belonging to that customer.
    """
    records = load_parking_records()
    return [r for r in records if r["username"].lower() == username.lower()]


def get_records_by_mall(mall_id):
    """
    Gets all parking records for a specific mall.
    
    Parameters:
        mall_id (str): Mall identifier.
    
    Returns:
        list: All parking records for that mall.
    """
    records = load_parking_records()
    return [r for r in records if r["mall_id"] == mall_id]


def get_active_records_by_mall(mall_id):
    """
    Gets all currently active parking records at a specific mall.
    
    Parameters:
        mall_id (str): Mall identifier.
    
    Returns:
        list: Active parking records for that mall.
    """
    records = load_parking_records()
    return [r for r in records if r["mall_id"] == mall_id and r["status"] == "active"]


def get_todays_records_by_mall(mall_id):
    """
    Gets all parking records for today at a specific mall.
    
    Parameters:
        mall_id (str): Mall identifier.
    
    Returns:
        list: Today's parking records for that mall.
    """
    import datetime
    today_str = datetime.date.today().strftime("%Y-%m-%d")
    records = load_parking_records()
    result = []
    for record in records:
        if record["mall_id"] == mall_id and record["entry_time"].startswith(today_str):
            result.append(record)
    return result



def load_payments():
    """
    Loads all payment records from the payments JSON file.
    
    Returns:
        list: List of payment dictionaries.
    """
    return _read_json(PAYMENTS_FILE)


def save_payments(payments):
    """
    Saves the full list of payment records.
    
    Parameters:
        payments (list): Complete list of payment dictionaries.
    """
    _write_json(PAYMENTS_FILE, payments)


def add_payment(payment_dict):
    """
    Adds a new payment record to the payments file.
    
    Parameters:
        payment_dict (dict): The payment record dictionary.
    """
    payments = load_payments()
    payments.append(payment_dict)
    save_payments(payments)


def get_payments_by_username(username):
    """
    Gets all payment records for a specific customer.
    
    Parameters:
        username (str): The customer's username.
    
    Returns:
        list: All payment records for that customer.
    """
    payments = load_payments()
    return [p for p in payments if p["username"].lower() == username.lower()]


def get_payments_by_mall(mall_id):
    """
    Gets all payment records for a specific mall.
    
    Parameters:
        mall_id (str): Mall identifier.
    
    Returns:
        list: All payments made at that mall.
    """
    payments = load_payments()
    return [p for p in payments if p["mall_id"] == mall_id]


def get_all_payments():
    """
    Returns all payment records across all malls.
    
    Returns:
        list: All payment records.
    """
    return load_payments()
