import hashlib
import uuid
from utils import (print_header, print_success, print_error, print_info,
                   get_non_empty_input, pause, print_separator)
from storage import find_user_by_username, add_user



def hash_password(plain_password):
    """Hashes a plain text password using SHA-256 for secure storage."""
    return hashlib.sha256(plain_password.encode()).hexdigest()



def seed_default_accounts():
    """
    Seeds default admin and owner accounts if they don't already exist.
    Ensures the system always has pre-configured accounts on first run.
    
    Default accounts:
        admin_gateway  / Admin@123  (Gateway Theatre of Shopping admin)
        admin_pavilion / Admin@123  (Pavilion Shopping Centre admin)
        admin_lalucia  / Admin@123  (La Lucia Mall admin)
        owner          / Owner@123  (Owner/Shareholder - all malls)
    """
    default_accounts = [
        {
            "user_id": "admin-gw-001",
            "username": "admin_gateway",
            "password_hash": hash_password("Admin@123"),
            "role": "admin",
            "full_name": "Gateway Admin",
            "email": "admin@gateway.co.za",
            "assigned_mall": "gateway"
        },
        {
            "user_id": "admin-pav-001",
            "username": "admin_pavilion",
            "password_hash": hash_password("Admin@123"),
            "role": "admin",
            "full_name": "Pavilion Admin",
            "email": "admin@pavilion.co.za",
            "assigned_mall": "pavilion"
        },
        {
            "user_id": "admin-ll-001",
            "username": "admin_lalucia",
            "password_hash": hash_password("Admin@123"),
            "role": "admin",
            "full_name": "La Lucia Admin",
            "email": "admin@lalucia.co.za",
            "assigned_mall": "la_lucia"
        },
        {
            "user_id": "owner-001",
            "username": "owner",
            "password_hash": hash_password("Owner@123"),
            "role": "owner",
            "full_name": "KZN Property Owner",
            "email": "owner@kznmalls.co.za",
            "assigned_mall": None
        }
    ]

    for account in default_accounts:
        existing = find_user_by_username(account["username"])
        if not existing:
            add_user(account)


# ----------------------------- REGISTRATION ----------------------------------

def register_customer():
    """
    Handles the full customer registration workflow.
    Validates input, checks for duplicate usernames, and saves the new account.
    
    Returns:
        bool: True if registration was successful, False otherwise.
    """
    print_header("CUSTOMER REGISTRATION")
    print("  Please fill in the following details to create your account.")
    print()

    # Collect full name
    full_name = get_non_empty_input("  Full Name       : ")

    # Collect email
    email = get_non_empty_input("  Email Address   : ")

    # Collect and validate username
    while True:
        username = get_non_empty_input("  Username        : ").strip().lower()
        if len(username) < 3:
            print_error("Username must be at least 3 characters long.")
            continue
        if find_user_by_username(username):
            print_error(f"Username '{username}' is already taken. Please choose another.")
            continue
        break

    # Collect and validate password
    while True:
        password = get_non_empty_input("  Password        : ")
        if len(password) < 6:
            print_error("Password must be at least 6 characters long.")
            continue
        confirm = get_non_empty_input("  Confirm Password: ")
        if password != confirm:
            print_error("Passwords do not match. Please try again.")
            continue
        break

    # Build the new user dictionary
    new_user = {
        "user_id": str(uuid.uuid4())[:8],
        "username": username,
        "password_hash": hash_password(password),
        "role": "customer",
        "full_name": full_name,
        "email": email,
        "assigned_mall": None
    }

    # Save to file
    add_user(new_user)

    print_success(f"Account created successfully! Welcome, {full_name}.")
    print_info(f"Your username is: {username}")
    print_info("You can now log in using your username and password.")
    pause()
    return True


# ----------------------------- LOGIN -----------------------------------------

def login():
    """
    Handles the login workflow for all user roles.
    Validates username and password against stored records.
    
    Returns:
        dict or None: The logged-in user dictionary, or None if login failed.
    """
    print_header("USER LOGIN")

    max_attempts = 3
    for attempt in range(1, max_attempts + 1):
        print(f"  Attempt {attempt} of {max_attempts}")
        print()

        username = get_non_empty_input("  Username : ").strip().lower()
        password = get_non_empty_input("  Password : ")

        user = find_user_by_username(username)

        if user and user["password_hash"] == hash_password(password):
            print_success(f"Login successful! Welcome back, {user['full_name']}.")
            pause()
            return user
        else:
            print_error("Incorrect username or password.")
            if attempt < max_attempts:
                print_info(f"You have {max_attempts - attempt} attempt(s) remaining.")
            print()

    print_error("Too many failed attempts. Returning to main menu.")
    pause()
    return None


# ----------------------------- LOGOUT ----------------------------------------

def logout(current_user):
    """
    Logs the current user out of the system.
    
    Returns:
        None: Always returns None to clear the session.
    """
    print()
    print_separator()
    print(f"  Goodbye, {current_user['full_name']}! You have been logged out.")
    print_separator()
    pause()
    return None


# ----------------------------- ACCESS CONTROL --------------------------------

def require_role(current_user, required_role):
    """
    Checks whether the current user has the required role.
    
    Returns:
        bool: True if the user has the required role, False otherwise.
    """
    if current_user is None:
        print_error("You must be logged in to access this feature.")
        return False
    if current_user["role"] != required_role:
        print_error(f"Access denied. This feature is for {required_role}s only.")
        return False
    return True


def get_role_label(role):
    """Returns a human-friendly label for a role code."""
    labels = {
        "customer": "Customer (Driver)",
        "admin": "Parking Administrator",
        "owner": "Owner / Shareholder"
    }
    return labels.get(role, role.capitalize())
