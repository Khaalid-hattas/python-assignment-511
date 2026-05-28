
import os
import datetime
import math



def clear_screen():
    """Clears the terminal screen for a cleaner UI experience."""
    os.system("cls" if os.name == "nt" else "clear")


def print_separator(char="=", width=60):
    """Prints a horizontal separator line."""
    print(char * width)


def print_header(title, char="=", width=60):
    """Prints a formatted section header with title centered."""
    print_separator(char, width)
    print(title.center(width))
    print_separator(char, width)


def print_banner():
    """Displays the main ASCII art banner for the system."""
    print_separator("=", 64)
    print("  ██╗  ██╗███████╗███╗  ██╗    ███╗  ███╗ █████╗ ██╗     ██╗")
    print("  ██║ ██╔╝╚════██║████╗ ██║    ████╗ ████║██╔══██╗██║     ██║")
    print("  █████╔╝     ██╔╝██╔██╗██║    ██╔████╔██║███████║██║     ██║")
    print("  ██╔═██╗    ██╔╝ ██║╚████║    ██║╚██╔╝██║██╔══██║██║     ██║")
    print("  ██║ ╚██╗   ██║  ██║ ╚███║    ██║ ╚═╝ ██║██║  ██║███████╗███████╗")
    print("  ╚═╝  ╚═╝   ╚═╝  ╚═╝  ╚══╝   ╚═╝     ╚═╝╚═╝  ╚═╝╚══════╝╚══════╝")
    print_separator("=", 64)
    print("       KZN SMART MALL PARKING MANAGEMENT SYSTEM".center(64))
    print("          KwaZulu-Natal, South Africa".center(64))
    print_separator("=", 64)
    print()


def print_mini_banner(mall_name=""):
    """Prints a compact banner with optional active mall name."""
    print_separator("-", 60)
    print("  KZN SMART MALL PARKING SYSTEM".center(60))
    if mall_name:
        print(f"  Active Mall: {mall_name}".center(60))
    print_separator("-", 60)


def print_success(message):
    """Prints a success message with formatting."""
    print()
    print(f"  [SUCCESS] {message}")
    print()


def print_error(message):
    """Prints an error message with formatting."""
    print()
    print(f"  [ERROR]   {message}")
    print()


def print_info(message):
    """Prints an informational message."""
    print(f"  [INFO]    {message}")


def pause():
    """Pauses execution until the user presses Enter."""
    print()
    input("  Press Enter to continue...")



def get_valid_input(prompt, valid_options):
    """
    Repeatedly prompts the user until a valid option is entered.
    
    Parameters:
        prompt (str): The message shown to the user.
        valid_options (list): A list of acceptable string inputs.
    
    Returns:
        str: The validated user input.
    """
    while True:
        user_input = input(prompt).strip()
        if user_input in valid_options:
            return user_input
        else:
            print_error(f"Invalid option. Please choose from: {', '.join(valid_options)}")


def get_non_empty_input(prompt):
    """
    Prompts the user for a non-empty string.
    
    Parameters:
        prompt (str): The message shown to the user.
    
    Returns:
        str: A non-empty string entered by the user.
    """
    while True:
        user_input = input(prompt).strip()
        if user_input:
            return user_input
        else:
            print_error("Input cannot be empty. Please try again.")


def get_plate_number():
    """
    Prompts the user for a vehicle plate number and validates it.
    Plate must be at least 3 characters and alphanumeric (with hyphens allowed).
    
    Returns:
        str: Validated plate number in uppercase.
    """
    while True:
        plate = input("  Enter vehicle plate number: ").strip().upper()
        # Allow letters, digits, and hyphens; minimum 3 characters
        clean = plate.replace("-", "").replace(" ", "")
        if len(plate) >= 3 and clean.isalnum():
            return plate
        else:
            print_error("Invalid plate number. Use letters and numbers only (e.g., CA123GP, NP 1234).")


def get_yes_no(prompt):
    """
    Prompts for a yes or no answer.
    
    Returns:
        bool: True for yes, False for no.
    """
    while True:
        answer = input(prompt + " (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        elif answer in ("n", "no"):
            return False
        else:
            print_error("Please enter 'y' for yes or 'n' for no.")



def get_current_datetime():
    """Returns the current datetime object."""
    return datetime.datetime.now()


def format_datetime(dt_obj):
    """
    Formats a datetime object as a readable string.
    
    Parameters:
        dt_obj (datetime): A datetime object.
    
    Returns:
        str: Formatted datetime string, e.g., '2025-06-15 14:30:00'.
    """
    return dt_obj.strftime("%Y-%m-%d %H:%M:%S")


def parse_datetime(dt_str):
    """
    Parses a datetime string back into a datetime object.
    
    Parameters:
        dt_str (str): A string in '%Y-%m-%d %H:%M:%S' format.
    
    Returns:
        datetime: The parsed datetime object.
    """
    return datetime.datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S")


def calculate_duration_minutes(entry_str, exit_str):
    """
    Calculates the parking duration in minutes between two datetime strings.
    
    Parameters:
        entry_str (str): Entry datetime string.
        exit_str (str): Exit datetime string.
    
    Returns:
        int: Duration in minutes (minimum 1 minute).
    """
    entry_dt = parse_datetime(entry_str)
    exit_dt = parse_datetime(exit_str)
    delta = exit_dt - entry_dt
    total_minutes = int(delta.total_seconds() / 60)
    # Minimum parking duration is 1 minute
    return max(total_minutes, 1)


def minutes_to_hours_display(total_minutes):
    """
    Converts minutes to a human-readable hours and minutes string.
    
    Parameters:
        total_minutes (int): Total number of minutes.
    
    Returns:
        str: e.g., '1 hr 30 min' or '45 min'.
    """
    hours = total_minutes // 60
    minutes = total_minutes % 60
    if hours > 0 and minutes > 0:
        return f"{hours} hr {minutes} min"
    elif hours > 0:
        return f"{hours} hr"
    else:
        return f"{minutes} min"



def print_table_row(columns, widths):
    """
    Prints a single row of a formatted table.
    
    Parameters:
        columns (list): List of string values for each column.
        widths (list): List of column widths.
    """
    row = "  "
    for i, col in enumerate(columns):
        row += str(col).ljust(widths[i]) + "  "
    print(row)


def print_table(headers, rows, widths=None):
    """
    Prints a nicely formatted table with headers and data rows.
    
    Parameters:
        headers (list): Column header names.
        rows (list of list): Data rows.
        widths (list): Optional column widths. Auto-calculated if not provided.
    """
    if not widths:
        # Auto-calculate widths based on content
        widths = []
        for i, header in enumerate(headers):
            col_width = len(header)
            for row in rows:
                if i < len(row):
                    col_width = max(col_width, len(str(row[i])))
            widths.append(col_width + 2)

    total_width = sum(widths) + (len(widths) * 2) + 2
    print_separator("-", min(total_width, 80))
    print_table_row(headers, widths)
    print_separator("-", min(total_width, 80))

    if rows:
        for row in rows:
            print_table_row(row, widths)
    else:
        print("  (No records found)")

    print_separator("-", min(total_width, 80))


def print_receipt_header(title):
    """Prints a formatted receipt/confirmation header."""
    print()
    print("  " + "=" * 52)
    print(f"  {'RECEIPT / CONFIRMATION':^52}")
    print(f"  {title:^52}")
    print("  " + "=" * 52)


def print_receipt_line(label, value):
    """Prints a single formatted receipt line."""
    print(f"  {label:<28}: {value}")


def print_receipt_footer():
    """Prints the receipt footer."""
    print("  " + "=" * 52)
    print(f"  {'Thank you for using KZN Smart Parking!':^52}")
    print("  " + "=" * 52)
    print()
