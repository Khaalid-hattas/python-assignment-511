# =============================================================================
# parking.py - Parking Operations for KZN Smart Mall Parking Management System
# PRO511 - Programming 511 Assignment
# =============================================================================
# This module handles:
#   - Vehicle entry registration
#   - Vehicle exit and fee calculation
#   - Payment processing
#   - Customer parking and payment history
# =============================================================================

import uuid
from utils import (print_header, print_separator, print_success, print_error,
                   print_info, get_plate_number, get_yes_no, pause,
                   get_current_datetime, format_datetime, print_receipt_header,
                   print_receipt_line, print_receipt_footer, print_table)
from malls import (get_mall, select_mall, display_mall_info,
                   calculate_parking_fee)
from storage import (add_parking_record, find_active_record_by_plate,
                     find_active_record_by_username, update_parking_record,
                     count_active_vehicles_at_mall, get_records_by_username,
                     get_payments_by_username, add_payment,
                     get_active_records_by_mall)


# ----------------------------- VEHICLE ENTRY ---------------------------------

def register_vehicle_entry(current_user):
    """
    Registers a vehicle entering a mall parking area.
    
    Workflow:
        1. Select mall
        2. Check mall capacity
        3. Enter plate number
        4. Check for duplicate active parking
        5. Confirm and save entry record
    
    Parameters:
        current_user (dict): The logged-in customer's user dictionary.
    """
    print_header("VEHICLE ENTRY")

    # Step 1: Select a mall
    mall = select_mall()
    if not mall:
        return

    # Step 2: Display mall info and check capacity
    display_mall_info(mall)

    active_count = count_active_vehicles_at_mall(mall["mall_id"])
    if active_count >= mall["capacity"]:
        print_error(
            f"{mall['name']} is FULL ({mall['capacity']}/{mall['capacity']} spaces occupied).\n"
            "  Please try another mall or come back later."
        )
        pause()
        return

    # Step 3: Get the plate number
    print()
    plate = get_plate_number()

    # Step 4: Check if this plate is already actively parked at this mall
    existing = find_active_record_by_plate(plate, mall["mall_id"])
    if existing:
        print_error(
            f"Vehicle {plate} is already parked at {mall['name']}.\n"
            "  A vehicle cannot be entered twice without exiting first."
        )
        pause()
        return

    # Step 5: Confirm entry with the user
    print()
    print_separator("-", 50)
    print(f"  Mall        : {mall['name']}")
    print(f"  Plate       : {plate}")
    print(f"  Customer    : {current_user['full_name']}")
    now = get_current_datetime()
    print(f"  Entry Time  : {format_datetime(now)}")
    print_separator("-", 50)

    confirmed = get_yes_no("  Confirm vehicle entry?")
    if not confirmed:
        print_info("Entry cancelled.")
        pause()
        return

    # Build and save the parking record
    record = {
        "record_id": str(uuid.uuid4())[:12],
        "username": current_user["username"],
        "full_name": current_user["full_name"],
        "mall_id": mall["mall_id"],
        "mall_name": mall["name"],
        "plate_number": plate.upper(),
        "entry_time": format_datetime(now),
        "exit_time": None,
        "duration_minutes": None,
        "fee": None,
        "pricing_method": None,
        "status": "active",
        "paid": False
    }

    add_parking_record(record)

    print_success(f"Vehicle {plate} has been checked in at {mall['name']}.")
    print_info(f"Entry time recorded: {format_datetime(now)}")
    print_info("Please remember to exit properly to calculate your fee.")
    pause()


# ----------------------------- VEHICLE EXIT ----------------------------------

def register_vehicle_exit(current_user):
    """
    Processes a vehicle exiting a mall.
    
    Workflow:
        1. Select mall
        2. Enter plate number
        3. Find active parking record
        4. Calculate fee using mall pricing rules
        5. Display fee and breakdown
        6. Prompt for payment
    
    Parameters:
        current_user (dict): The logged-in customer's user dictionary.
    """
    print_header("VEHICLE EXIT")

    # Step 1: Select mall
    mall = select_mall()
    if not mall:
        return

    print()
    plate = get_plate_number()

    # Step 2: Find the active parking record
    record = find_active_record_by_plate(plate, mall["mall_id"])

    if not record:
        print_error(
            f"No active parking record found for plate {plate} at {mall['name']}.\n"
            "  Please ensure you selected the correct mall and plate number."
        )
        pause()
        return

    # Check that this record belongs to the logged-in user
    if record["username"].lower() != current_user["username"].lower():
        print_error(
            "This vehicle is not registered under your account.\n"
            "  Only the owner of the vehicle entry can process the exit."
        )
        pause()
        return

    # Step 3: Calculate the fee
    now = get_current_datetime()
    exit_str = format_datetime(now)
    pricing_result = calculate_parking_fee(mall["mall_id"], record["entry_time"], exit_str)

    if not pricing_result:
        print_error("Could not calculate parking fee. Please contact an administrator.")
        pause()
        return

    # Step 4: Display the fee breakdown
    print()
    print_separator("=", 54)
    print("  PARKING FEE SUMMARY".center(54))
    print_separator("=", 54)
    print(f"  Mall           : {mall['name']}")
    print(f"  Plate Number   : {plate}")
    print(f"  Entry Time     : {record['entry_time']}")
    print(f"  Exit Time      : {exit_str}")
    print(f"  Duration       : {pricing_result['duration_display']}")
    print(f"  Pricing Method : {pricing_result['pricing_method']}")
    print_separator("-", 54)
    print("  FEE BREAKDOWN:")
    for line in pricing_result["breakdown"].split("\n"):
        print(f"  {line}")
    print_separator("=", 54)
    print(f"  TOTAL DUE      : R{pricing_result['fee']:.2f}")
    print_separator("=", 54)

    # Step 5: Confirm exit
    print()
    confirmed = get_yes_no("  Confirm exit and proceed to payment?")
    if not confirmed:
        print_info("Exit cancelled. Your vehicle remains parked.")
        pause()
        return

    # Update the parking record with exit details
    update_parking_record(record["record_id"], {
        "exit_time": exit_str,
        "duration_minutes": pricing_result["duration_minutes"],
        "fee": pricing_result["fee"],
        "pricing_method": pricing_result["pricing_method"],
        "status": "completed",
        "paid": False
    })

    print_success(f"Vehicle {plate} has been checked out from {mall['name']}.")

    # Step 6: Prompt for payment immediately
    _process_payment_for_record(current_user, record["record_id"],
                                mall, plate, pricing_result["fee"])
    pause()


# ----------------------------- PAYMENT PROCESSING ----------------------------

def _process_payment_for_record(current_user, record_id, mall, plate, fee):
    """
    Internal helper: processes payment for a completed parking session.
    
    Parameters:
        current_user (dict): The logged-in customer.
        record_id (str): The parking record ID.
        mall (dict): The mall dictionary.
        plate (str): The vehicle plate number.
        fee (float): The amount to pay.
    """
    print()
    print_separator("-", 54)
    print("  PAYMENT".center(54))
    print_separator("-", 54)
    print(f"  Amount due: R{fee:.2f}")
    print()

    if fee == 0.0:
        # Free parking (unlikely but handled)
        print_info("No payment required. Enjoy your visit!")
        _confirm_payment(current_user, record_id, mall, plate, fee)
        return

    pay_now = get_yes_no("  Pay now?")
    if pay_now:
        _confirm_payment(current_user, record_id, mall, plate, fee)
    else:
        print_info("Payment deferred. You can pay from the 'View Parking History' option.")


def _confirm_payment(current_user, record_id, mall, plate, fee):
    """
    Records a payment and prints a receipt.
    
    Parameters:
        current_user (dict): The logged-in customer.
        record_id (str): The parking record ID.
        mall (dict): The mall dictionary.
        plate (str): The vehicle plate number.
        fee (float): The amount paid.
    """
    now = get_current_datetime()
    payment_id = "PAY-" + str(uuid.uuid4())[:8].upper()

    payment = {
        "payment_id": payment_id,
        "record_id": record_id,
        "username": current_user["username"],
        "full_name": current_user["full_name"],
        "mall_id": mall["mall_id"],
        "mall_name": mall["name"],
        "plate_number": plate.upper(),
        "amount": fee,
        "payment_time": format_datetime(now)
    }

    add_payment(payment)

    # Mark parking record as paid
    update_parking_record(record_id, {"paid": True})

    # Print receipt
    print()
    print_receipt_header(mall["name"])
    print_receipt_line("Payment ID", payment_id)
    print_receipt_line("Customer", current_user["full_name"])
    print_receipt_line("Mall", mall["name"])
    print_receipt_line("Plate Number", plate)
    print_receipt_line("Amount Paid", f"R{fee:.2f}")
    print_receipt_line("Payment Time", format_datetime(now))
    print_receipt_footer()


def view_outstanding_payments(current_user):
    """
    Shows all completed but unpaid parking sessions for the current customer.
    Allows them to pay outstanding balances.
    
    Parameters:
        current_user (dict): The logged-in customer.
    """
    print_header("OUTSTANDING PAYMENTS")

    from storage import load_parking_records, load_payments

    # Find all completed, unpaid records for this user
    all_records = load_parking_records()
    all_payments = load_payments()
    paid_record_ids = {p["record_id"] for p in all_payments}

    unpaid = [
        r for r in all_records
        if (r["username"].lower() == current_user["username"].lower()
            and r["status"] == "completed"
            and r["record_id"] not in paid_record_ids)
    ]

    if not unpaid:
        print_info("You have no outstanding parking balances. You're all clear!")
        pause()
        return

    total_due = sum(r["fee"] for r in unpaid if r["fee"])

    print(f"  You have {len(unpaid)} outstanding payment(s).")
    print(f"  Total amount due: R{total_due:.2f}")
    print()

    headers = ["#", "Mall", "Plate", "Date", "Duration", "Fee"]
    widths = [3, 28, 10, 12, 12, 9]
    rows = []
    for i, r in enumerate(unpaid, 1):
        rows.append([
            str(i),
            r["mall_name"],
            r["plate_number"],
            r["entry_time"][:10],
            f"{r.get('duration_minutes', 0)} min",
            f"R{r['fee']:.2f}"
        ])
    print_table(headers, rows, widths)

    print()
    choice = input("  Enter record number to pay (or 0 to go back): ").strip()

    if choice == "0":
        return

    try:
        idx = int(choice) - 1
        if 0 <= idx < len(unpaid):
            selected = unpaid[idx]
            mall = get_mall(selected["mall_id"])
            _confirm_payment(
                current_user,
                selected["record_id"],
                mall,
                selected["plate_number"],
                selected["fee"]
            )
        else:
            print_error("Invalid selection.")
    except ValueError:
        print_error("Please enter a valid number.")

    pause()


# ----------------------------- CUSTOMER HISTORY ------------------------------

def view_parking_history(current_user):
    """
    Displays the full parking history for the logged-in customer.
    
    Parameters:
        current_user (dict): The logged-in customer.
    """
    print_header(f"MY PARKING HISTORY - {current_user['full_name'].upper()}")

    records = get_records_by_username(current_user["username"])

    if not records:
        print_info("No parking history found for your account.")
        pause()
        return

    # Sort by entry time (most recent first)
    records.sort(key=lambda r: r["entry_time"], reverse=True)

    headers = ["Mall", "Plate", "Entry", "Exit", "Duration", "Fee", "Paid", "Status"]
    widths = [22, 10, 17, 17, 9, 8, 5, 10]
    rows = []
    for r in records:
        rows.append([
            r["mall_name"][:20],
            r["plate_number"],
            r["entry_time"][:16],
            r["exit_time"][:16] if r["exit_time"] else "Parked",
            f"{r['duration_minutes']} min" if r["duration_minutes"] else "-",
            f"R{r['fee']:.2f}" if r["fee"] is not None else "-",
            "Yes" if r.get("paid") else "No",
            r["status"].capitalize()
        ])

    print_table(headers, rows, widths)
    print(f"\n  Total records: {len(records)}")
    pause()


def view_payment_history(current_user):
    """
    Displays all payment records for the logged-in customer.
    
    Parameters:
        current_user (dict): The logged-in customer.
    """
    print_header(f"MY PAYMENT HISTORY - {current_user['full_name'].upper()}")

    payments = get_payments_by_username(current_user["username"])

    if not payments:
        print_info("No payment history found for your account.")
        pause()
        return

    payments.sort(key=lambda p: p["payment_time"], reverse=True)

    total_spent = sum(p["amount"] for p in payments)

    headers = ["Payment ID", "Mall", "Plate", "Amount", "Date & Time"]
    widths = [14, 26, 10, 10, 20]
    rows = []
    for p in payments:
        rows.append([
            p["payment_id"],
            p["mall_name"][:24],
            p["plate_number"],
            f"R{p['amount']:.2f}",
            p["payment_time"][:16]
        ])

    print_table(headers, rows, widths)
    print(f"\n  Total records : {len(payments)}")
    print(f"  Total spent   : R{total_spent:.2f}")
    pause()


def check_current_parking_status(current_user):
    """
    Shows the customer's current active parking session (if any).
    
    Parameters:
        current_user (dict): The logged-in customer.
    """
    print_header("MY CURRENT PARKING STATUS")

    record = find_active_record_by_username(current_user["username"])

    if not record:
        print_info("You do not have any active parking session at the moment.")
        pause()
        return

    mall = get_mall(record["mall_id"])

    print_separator("-", 54)
    print(f"  STATUS         : CURRENTLY PARKED")
    print(f"  Mall           : {record['mall_name']}")
    print(f"  Plate Number   : {record['plate_number']}")
    print(f"  Entry Time     : {record['entry_time']}")
    print(f"  Pricing        : {mall['pricing_description'] if mall else 'Unknown'}")
    print_separator("-", 54)

    # Show estimated fee so far
    now = get_current_datetime()
    result = calculate_parking_fee(record["mall_id"], record["entry_time"],
                                   format_datetime(now))
    if result:
        print(f"  Estimated Fee  : R{result['fee']:.2f} (so far)")
        print(f"  Duration       : {result['duration_display']} (ongoing)")
    print_separator("-", 54)
    pause()


# ----------------------------- CUSTOMER MENU ---------------------------------

def customer_menu(current_user):
    """
    Displays and handles the full customer menu loop.
    
    Parameters:
        current_user (dict): The logged-in customer.
    """
    while True:
        from utils import print_mini_banner
        print_mini_banner(f"Customer: {current_user['full_name']}")
        print()
        print("  CUSTOMER MENU")
        print_separator("-", 40)
        print("  1. Register Vehicle Entry")
        print("  2. Register Vehicle Exit")
        print("  3. View My Parking History")
        print("  4. View My Payment History")
        print("  5. Check Current Parking Status")
        print("  6. Pay Outstanding Balances")
        print("  0. Logout")
        print_separator("-", 40)

        choice = input("  Select an option (0-6): ").strip()

        if choice == "1":
            register_vehicle_entry(current_user)
        elif choice == "2":
            register_vehicle_exit(current_user)
        elif choice == "3":
            view_parking_history(current_user)
        elif choice == "4":
            view_payment_history(current_user)
        elif choice == "5":
            check_current_parking_status(current_user)
        elif choice == "6":
            view_outstanding_payments(current_user)
        elif choice == "0":
            break
        else:
            print_error("Invalid option. Please choose from 0 to 6.")
            pause()
