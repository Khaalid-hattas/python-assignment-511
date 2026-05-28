# =============================================================================
# malls.py - Mall Configuration and Pricing Rules
# PRO511 - Programming 511 Assignment
# =============================================================================
# This module defines all mall data and pricing logic.
#
# Design principle (for future expansion):
#   Each mall has a "pricing_type" field. To add a new mall or pricing model,
#   simply add an entry to the MALLS dictionary and a matching case in
#   calculate_parking_fee(). No other files need to change.
#
# Current malls:
#   1. Gateway Theatre of Shopping  - Flat Rate  - R15/visit  - 250 spaces
#   2. Pavilion Shopping Centre     - Hourly     - R10/hour   - 180 spaces
#   3. La Lucia Mall                - Capped     - R12/hr cap R60 - 150 spaces
# =============================================================================

import math
from utils import (print_header, print_separator, print_table,
                   calculate_duration_minutes, minutes_to_hours_display)


# ----------------------------- MALL DATA -------------------------------------

# Each mall is stored as a dictionary with all its properties.
# This structure makes it easy to add new malls in future.

MALLS = {
    "gateway": {
        "mall_id": "gateway",
        "name": "Gateway Theatre of Shopping",
        "location": "Umhlanga, Durban",
        "capacity": 250,
        "pricing_type": "flat_rate",
        "flat_rate": 15.00,
        "hourly_rate": None,
        "daily_cap": None,
        "pricing_description": "R15.00 flat rate per visit (any duration)"
    },
    "pavilion": {
        "mall_id": "pavilion",
        "name": "Pavilion Shopping Centre",
        "location": "Westville, Durban",
        "capacity": 180,
        "pricing_type": "hourly_rate",
        "flat_rate": None,
        "hourly_rate": 10.00,
        "daily_cap": None,
        "pricing_description": "R10.00 per hour or part thereof"
    },
    "la_lucia": {
        "mall_id": "la_lucia",
        "name": "La Lucia Mall",
        "location": "La Lucia, Durban",
        "capacity": 150,
        "pricing_type": "capped_hourly",
        "flat_rate": None,
        "hourly_rate": 12.00,
        "daily_cap": 60.00,
        "pricing_description": "R12.00 per hour or part thereof (daily cap: R60.00)"
    }
}


# ----------------------------- MALL LOOKUP -----------------------------------

def get_mall(mall_id):
    """
    Retrieves a mall dictionary by its ID.
    
    Parameters:
        mall_id (str): The mall identifier key.
    
    Returns:
        dict or None: The mall dictionary, or None if not found.
    """
    return MALLS.get(mall_id, None)


def get_all_malls():
    """
    Returns a list of all mall dictionaries.
    
    Returns:
        list: All mall configurations.
    """
    return list(MALLS.values())


# ----------------------------- PRICING CALCULATION ---------------------------

def calculate_parking_fee(mall_id, entry_time_str, exit_time_str):
    """
    Calculates the parking fee for a given mall and parking duration.
    This is the core pricing engine - all pricing rules are implemented here.
    
    Parameters:
        mall_id (str): The mall's identifier.
        entry_time_str (str): Entry datetime string ('%Y-%m-%d %H:%M:%S').
        exit_time_str (str): Exit datetime string ('%Y-%m-%d %H:%M:%S').
    
    Returns:
        dict: A result dictionary containing:
            - duration_minutes (int): How long the vehicle was parked.
            - duration_display (str): Human-readable duration.
            - fee (float): The calculated parking fee in Rands.
            - pricing_method (str): Description of which pricing rule was used.
            - breakdown (str): Step-by-step calculation explanation.
    """
    mall = get_mall(mall_id)
    if not mall:
        return None

    # Step 1: Calculate total parking duration
    duration_minutes = calculate_duration_minutes(entry_time_str, exit_time_str)
    duration_display = minutes_to_hours_display(duration_minutes)

    # Step 2: Apply pricing rule based on pricing type
    pricing_type = mall["pricing_type"]

    # --- FLAT RATE (Gateway) ---
    if pricing_type == "flat_rate":
        fee = mall["flat_rate"]
        pricing_method = "Flat Rate"
        breakdown = (
            f"Flat rate: R{fee:.2f} per visit regardless of duration\n"
            f"  Duration: {duration_display}\n"
            f"  Total Fee: R{fee:.2f}"
        )

    # --- HOURLY RATE (Pavilion) ---
    elif pricing_type == "hourly_rate":
        rate = mall["hourly_rate"]
        # Round up to next full hour (part thereof counts as a full hour)
        hours_billed = math.ceil(duration_minutes / 60)
        # Minimum 1 hour
        hours_billed = max(hours_billed, 1)
        fee = hours_billed * rate
        pricing_method = "Hourly Rate"
        breakdown = (
            f"Hourly rate: R{rate:.2f} per hour or part thereof\n"
            f"  Duration     : {duration_display} ({duration_minutes} min)\n"
            f"  Hours billed : {hours_billed} hour(s) (rounded up)\n"
            f"  Calculation  : {hours_billed} x R{rate:.2f}\n"
            f"  Total Fee    : R{fee:.2f}"
        )

    # --- CAPPED HOURLY RATE (La Lucia) ---
    elif pricing_type == "capped_hourly":
        rate = mall["hourly_rate"]
        cap = mall["daily_cap"]
        # Round up hours
        hours_billed = math.ceil(duration_minutes / 60)
        hours_billed = max(hours_billed, 1)
        raw_fee = hours_billed * rate
        # Apply daily cap
        fee = min(raw_fee, cap)
        capped = raw_fee > cap
        pricing_method = "Hourly Rate with Daily Cap"

        if capped:
            breakdown = (
                f"Capped hourly rate: R{rate:.2f}/hr (max R{cap:.2f}/day)\n"
                f"  Duration     : {duration_display} ({duration_minutes} min)\n"
                f"  Hours billed : {hours_billed} hour(s) (rounded up)\n"
                f"  Raw calc     : {hours_billed} x R{rate:.2f} = R{raw_fee:.2f}\n"
                f"  Daily cap    : R{cap:.2f} applied (capped!)\n"
                f"  Total Fee    : R{fee:.2f}"
            )
        else:
            breakdown = (
                f"Capped hourly rate: R{rate:.2f}/hr (max R{cap:.2f}/day)\n"
                f"  Duration     : {duration_display} ({duration_minutes} min)\n"
                f"  Hours billed : {hours_billed} hour(s) (rounded up)\n"
                f"  Calculation  : {hours_billed} x R{rate:.2f}\n"
                f"  Daily cap    : Not reached (R{raw_fee:.2f} < R{cap:.2f})\n"
                f"  Total Fee    : R{fee:.2f}"
            )

    else:
        # Unknown pricing type - should never happen with valid mall data
        fee = 0.0
        pricing_method = "Unknown"
        breakdown = "Pricing type not recognised."

    return {
        "duration_minutes": duration_minutes,
        "duration_display": duration_display,
        "fee": round(fee, 2),
        "pricing_method": pricing_method,
        "breakdown": breakdown
    }


# ----------------------------- MALL SELECTION --------------------------------

def select_mall():
    """
    Displays the mall selection menu and returns the chosen mall dictionary.
    
    Returns:
        dict or None: The selected mall dictionary, or None if the user cancels.
    """
    print_header("SELECT A MALL")

    mall_list = get_all_malls()

    # Display the mall options
    for i, mall in enumerate(mall_list, start=1):
        print(f"  {i}. {mall['name']}")
        print(f"     Location : {mall['location']}")
        print(f"     Capacity : {mall['capacity']} vehicles")
        print(f"     Pricing  : {mall['pricing_description']}")
        print()

    print("  0. Cancel / Go Back")
    print_separator("-", 60)

    valid_choices = [str(i) for i in range(len(mall_list) + 1)]

    while True:
        choice = input("  Select mall (0 to cancel): ").strip()
        if choice == "0":
            return None
        if choice in [str(i) for i in range(1, len(mall_list) + 1)]:
            return mall_list[int(choice) - 1]
        else:
            print(f"  Invalid choice. Please enter a number between 0 and {len(mall_list)}.")


def display_mall_info(mall):
    """
    Displays formatted details about a specific mall.
    
    Parameters:
        mall (dict): The mall dictionary to display.
    """
    from storage import count_active_vehicles_at_mall
    active = count_active_vehicles_at_mall(mall["mall_id"])
    available = mall["capacity"] - active

    print_separator("-", 60)
    print(f"  Mall        : {mall['name']}")
    print(f"  Location    : {mall['location']}")
    print(f"  Capacity    : {mall['capacity']} total spaces")
    print(f"  Occupied    : {active} vehicles")
    print(f"  Available   : {available} spaces")
    print(f"  Pricing     : {mall['pricing_description']}")
    print_separator("-", 60)
