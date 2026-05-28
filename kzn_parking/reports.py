
from utils import (print_header, print_separator, print_info, print_error,
                   pause, print_table, format_datetime, get_current_datetime)
from malls import get_all_malls, get_mall, display_mall_info
from storage import (get_active_records_by_mall, get_records_by_mall,
                     get_payments_by_mall, count_active_vehicles_at_mall,
                     get_todays_records_by_mall, load_parking_records,
                     get_all_payments)



def admin_view_active_vehicles(mall_id):
    """
    Displays all vehicles currently parked at the administrator's mall.
    
    Parameters:
        mall_id (str): The mall identifier for this admin.
    """
    mall = get_mall(mall_id)
    if not mall:
        print_error("Mall not found.")
        pause()
        return

    print_header(f"ACTIVE VEHICLES - {mall['name'].upper()}")

    active_records = get_active_records_by_mall(mall_id)

    if not active_records:
        print_info("No vehicles are currently parked at this mall.")
        pause()
        return

    # Sort by entry time (oldest first)
    active_records.sort(key=lambda r: r["entry_time"])

    headers = ["#", "Plate", "Customer", "Entry Time", "Est. Duration"]
    widths = [3, 12, 20, 18, 14]
    rows = []

    now_str = format_datetime(get_current_datetime())

    from utils import calculate_duration_minutes, minutes_to_hours_display

    for i, r in enumerate(active_records, 1):
        mins = calculate_duration_minutes(r["entry_time"], now_str)
        rows.append([
            str(i),
            r["plate_number"],
            r["full_name"][:18],
            r["entry_time"][:16],
            minutes_to_hours_display(mins)
        ])

    print_table(headers, rows, widths)
    print(f"\n  Total active : {len(active_records)} vehicle(s)")
    print(f"  Capacity     : {mall['capacity']} spaces")
    print(f"  Available    : {mall['capacity'] - len(active_records)} spaces")
    pause()


def admin_view_capacity(mall_id):
    """
    Displays current capacity status for the administrator's mall.
    
    Parameters:
        mall_id (str): The mall identifier.
    """
    mall = get_mall(mall_id)
    if not mall:
        print_error("Mall not found.")
        pause()
        return

    print_header(f"CAPACITY STATUS - {mall['name'].upper()}")

    active = count_active_vehicles_at_mall(mall_id)
    total = mall["capacity"]
    available = total - active
    percent_used = (active / total) * 100 if total > 0 else 0

    # Build a visual capacity bar (20 chars wide)
    bar_width = 30
    filled = int((active / total) * bar_width) if total > 0 else 0
    bar = "[" + "#" * filled + "-" * (bar_width - filled) + "]"

    print_separator("-", 54)
    print(f"  Mall        : {mall['name']}")
    print(f"  Location    : {mall['location']}")
    print(f"  Total Spaces: {total}")
    print(f"  Occupied    : {active}")
    print(f"  Available   : {available}")
    print(f"  Usage       : {percent_used:.1f}%")
    print()
    print(f"  {bar} {percent_used:.0f}%")
    print_separator("-", 54)

    if percent_used >= 90:
        print("  ** WARNING: Mall is nearly full! **")
    elif percent_used >= 75:
        print("  ** Notice: Mall is getting busy. **")
    else:
        print("  ** Status: Capacity is normal. **")

    pause()


def admin_view_daily_activity(mall_id):
    """
    Displays today's parking activity for the administrator's mall.
    
    Parameters:
        mall_id (str): The mall identifier.
    """
    mall = get_mall(mall_id)
    if not mall:
        print_error("Mall not found.")
        pause()
        return

    import datetime
    today = datetime.date.today().strftime("%Y-%m-%d")

    print_header(f"DAILY ACTIVITY - {mall['name'].upper()}")
    print(f"  Date: {today}")
    print()

    todays_records = get_todays_records_by_mall(mall_id)

    if not todays_records:
        print_info(f"No parking activity recorded today at {mall['name']}.")
        pause()
        return

    completed = [r for r in todays_records if r["status"] == "completed"]
    active = [r for r in todays_records if r["status"] == "active"]
    total_revenue = sum(r["fee"] for r in completed if r["fee"] is not None)

    durations = [r["duration_minutes"] for r in completed if r.get("duration_minutes")]
    avg_duration = int(sum(durations) / len(durations)) if durations else 0

    from utils import minutes_to_hours_display

    print_separator("-", 54)
    print(f"  Total entries today : {len(todays_records)}")
    print(f"  Currently parked    : {len(active)}")
    print(f"  Completed sessions  : {len(completed)}")
    print(f"  Today's revenue     : R{total_revenue:.2f}")
    print(f"  Average duration    : {minutes_to_hours_display(avg_duration)}")
    print_separator("-", 54)

    print()
    print("  TODAY'S ENTRIES:")
    headers = ["Plate", "Customer", "Entry", "Exit", "Duration", "Fee", "Status"]
    widths = [10, 16, 16, 16, 9, 8, 10]
    rows = []
    for r in sorted(todays_records, key=lambda x: x["entry_time"]):
        rows.append([
            r["plate_number"],
            r["full_name"][:14],
            r["entry_time"][11:16],
            r["exit_time"][11:16] if r["exit_time"] else "Parked",
            f"{r.get('duration_minutes', '-')} min" if r.get("duration_minutes") else "-",
            f"R{r['fee']:.2f}" if r.get("fee") is not None else "-",
            r["status"].capitalize()
        ])
    print_table(headers, rows, widths)
    pause()


def admin_view_revenue(mall_id):
    """
    Displays total revenue report for the administrator's mall.
    
    Parameters:
        mall_id (str): The mall identifier.
    """
    mall = get_mall(mall_id)
    if not mall:
        print_error("Mall not found.")
        pause()
        return

    print_header(f"REVENUE REPORT - {mall['name'].upper()}")

    payments = get_payments_by_mall(mall_id)
    all_records = get_records_by_mall(mall_id)

    total_vehicles = len(all_records)
    total_revenue = sum(p["amount"] for p in payments)

    completed = [r for r in all_records if r["status"] == "completed"]
    durations = [r["duration_minutes"] for r in completed if r.get("duration_minutes")]
    avg_duration = int(sum(durations) / len(durations)) if durations else 0

    from utils import minutes_to_hours_display

    print_separator("-", 54)
    print(f"  Mall              : {mall['name']}")
    print(f"  Pricing Model     : {mall['pricing_description']}")
    print_separator("-", 54)
    print(f"  Total Vehicles    : {total_vehicles}")
    print(f"  Completed Sessions: {len(completed)}")
    print(f"  Total Revenue     : R{total_revenue:.2f}")
    print(f"  Avg Duration      : {minutes_to_hours_display(avg_duration)}")
    print(f"  Total Payments    : {len(payments)}")
    print_separator("-", 54)

    # Show recent payments
    if payments:
        print()
        print("  RECENT PAYMENTS (last 10):")
        recent = sorted(payments, key=lambda p: p["payment_time"], reverse=True)[:10]
        headers = ["Payment ID", "Customer", "Plate", "Amount", "Date"]
        widths = [14, 18, 10, 9, 12]
        rows = []
        for p in recent:
            rows.append([
                p["payment_id"],
                p["full_name"][:16],
                p["plate_number"],
                f"R{p['amount']:.2f}",
                p["payment_time"][:10]
            ])
        print_table(headers, rows, widths)

    pause()



def admin_menu(current_user):
    """
    Displays and handles the Parking Administrator menu loop.
    
    Parameters:
        current_user (dict): The logged-in admin user dictionary.
    """
    mall_id = current_user.get("assigned_mall")
    mall = get_mall(mall_id)
    mall_name = mall["name"] if mall else "Unknown Mall"

    while True:
        from utils import print_mini_banner
        print_mini_banner(mall_name)
        print()
        print(f"  ADMIN MENU - {mall_name.upper()}")
        print_separator("-", 50)
        print("  1. View Active Vehicles")
        print("  2. Monitor Capacity")
        print("  3. View Daily Activity")
        print("  4. View Revenue Report")
        print("  0. Logout")
        print_separator("-", 50)

        choice = input("  Select an option (0-4): ").strip()

        if choice == "1":
            admin_view_active_vehicles(mall_id)
        elif choice == "2":
            admin_view_capacity(mall_id)
        elif choice == "3":
            admin_view_daily_activity(mall_id)
        elif choice == "4":
            admin_view_revenue(mall_id)
        elif choice == "0":
            break
        else:
            print_error("Invalid option. Please choose from 0 to 4.")
            pause()


# ----------------------------- OWNER REPORTING -------------------------------

def owner_view_all_malls_summary():
    """
    Displays a summary comparison of all malls for the owner/shareholder.
    """
    print_header("ALL MALLS - SUMMARY COMPARISON")

    malls = get_all_malls()
    from utils import minutes_to_hours_display

    headers = ["Mall", "Capacity", "Active", "Avail", "Total Veh", "Revenue"]
    widths = [28, 9, 7, 6, 10, 12]
    rows = []

    for mall in malls:
        mid = mall["mall_id"]
        active = count_active_vehicles_at_mall(mid)
        all_records = get_records_by_mall(mid)
        payments = get_payments_by_mall(mid)
        revenue = sum(p["amount"] for p in payments)

        rows.append([
            mall["name"][:26],
            str(mall["capacity"]),
            str(active),
            str(mall["capacity"] - active),
            str(len(all_records)),
            f"R{revenue:.2f}"
        ])

    print_table(headers, rows, widths)

    # Totals
    total_revenue = 0
    total_vehicles = 0
    for mall in malls:
        payments = get_payments_by_mall(mall["mall_id"])
        total_revenue += sum(p["amount"] for p in payments)
        total_vehicles += len(get_records_by_mall(mall["mall_id"]))

    print(f"\n  COMBINED TOTALS:")
    print(f"  Total vehicles across all malls : {total_vehicles}")
    print(f"  Total revenue across all malls  : R{total_revenue:.2f}")
    pause()


def owner_view_revenue_comparison():
    """
    Displays a detailed revenue comparison across all malls.
    """
    print_header("REVENUE COMPARISON - ALL MALLS")

    malls = get_all_malls()
    from utils import minutes_to_hours_display

    grand_total = 0

    for mall in malls:
        mid = mall["mall_id"]
        payments = get_payments_by_mall(mid)
        records = get_records_by_mall(mid)
        completed = [r for r in records if r["status"] == "completed"]
        revenue = sum(p["amount"] for p in payments)
        grand_total += revenue

        durations = [r["duration_minutes"] for r in completed if r.get("duration_minutes")]
        avg_dur = int(sum(durations) / len(durations)) if durations else 0

        print_separator("-", 56)
        print(f"  {mall['name']}")
        print(f"  Location     : {mall['location']}")
        print(f"  Pricing      : {mall['pricing_description']}")
        print(f"  Total Veh    : {len(records)}")
        print(f"  Payments     : {len(payments)}")
        print(f"  Total Revenue: R{revenue:.2f}")
        print(f"  Avg Duration : {minutes_to_hours_display(avg_dur)}")

    print_separator("=", 56)
    print(f"  GRAND TOTAL REVENUE: R{grand_total:.2f}".center(56))
    print_separator("=", 56)
    pause()


def owner_view_parking_activity_comparison():
    """
    Displays parking activity metrics across all malls.
    """
    print_header("PARKING ACTIVITY COMPARISON - ALL MALLS")

    malls = get_all_malls()
    from utils import minutes_to_hours_display

    headers = ["Mall", "Capacity", "Total Sessions", "Active Now", "Avg Duration"]
    widths = [28, 9, 15, 11, 14]
    rows = []

    for mall in malls:
        mid = mall["mall_id"]
        all_records = get_records_by_mall(mid)
        active = get_active_records_by_mall(mid)
        completed = [r for r in all_records if r["status"] == "completed"]
        durations = [r["duration_minutes"] for r in completed if r.get("duration_minutes")]
        avg = int(sum(durations) / len(durations)) if durations else 0

        rows.append([
            mall["name"][:26],
            str(mall["capacity"]),
            str(len(all_records)),
            str(len(active)),
            minutes_to_hours_display(avg)
        ])

    print_table(headers, rows, widths)
    pause()


def owner_generate_full_report():
    """
    Generates a comprehensive report across all malls for the owner.
    """
    import datetime
    print_header("COMPREHENSIVE SYSTEM REPORT")
    print(f"  Generated: {format_datetime(get_current_datetime())}")
    print()

    malls = get_all_malls()
    all_records = load_parking_records()
    all_payments = get_all_payments()

    from utils import minutes_to_hours_display

    # System-wide totals
    total_revenue = sum(p["amount"] for p in all_payments)
    total_sessions = len(all_records)
    active_now = sum(1 for r in all_records if r["status"] == "active")
    completed = [r for r in all_records if r["status"] == "completed"]
    durations = [r["duration_minutes"] for r in completed if r.get("duration_minutes")]
    avg_dur = int(sum(durations) / len(durations)) if durations else 0

    print_separator("=", 60)
    print("  SYSTEM-WIDE OVERVIEW".center(60))
    print_separator("=", 60)
    print(f"  Total malls in system  : {len(malls)}")
    print(f"  Total parking sessions : {total_sessions}")
    print(f"  Currently active       : {active_now}")
    print(f"  Completed sessions     : {len(completed)}")
    print(f"  Total revenue collected: R{total_revenue:.2f}")
    print(f"  Average park duration  : {minutes_to_hours_display(avg_dur)}")
    print(f"  Total transactions     : {len(all_payments)}")
    print_separator("=", 60)

    print()
    print("  PER-MALL BREAKDOWN:")
    print()

    for mall in malls:
        mid = mall["mall_id"]
        mall_records = get_records_by_mall(mid)
        mall_payments = get_payments_by_mall(mid)
        mall_revenue = sum(p["amount"] for p in mall_payments)
        mall_active = count_active_vehicles_at_mall(mid)
        mall_completed = [r for r in mall_records if r["status"] == "completed"]
        mall_dur = [r["duration_minutes"] for r in mall_completed if r.get("duration_minutes")]
        mall_avg = int(sum(mall_dur) / len(mall_dur)) if mall_dur else 0

        print(f"  {mall['name']}")
        print(f"    Pricing    : {mall['pricing_description']}")
        print(f"    Capacity   : {mall['capacity']}")
        print(f"    Sessions   : {len(mall_records)}")
        print(f"    Active Now : {mall_active}")
        print(f"    Revenue    : R{mall_revenue:.2f}")
        print(f"    Avg Dur    : {minutes_to_hours_display(mall_avg)}")
        print()

    print_separator("=", 60)
    print("  END OF REPORT".center(60))
    print_separator("=", 60)
    pause()


# ----------------------------- OWNER MENU ------------------------------------

def owner_menu(current_user):
    """
    Displays and handles the Owner/Shareholder menu loop.
    
    Parameters:
        current_user (dict): The logged-in owner user dictionary.
    """
    while True:
        from utils import print_mini_banner
        print_mini_banner(f"Owner: {current_user['full_name']}")
        print()
        print("  OWNER / SHAREHOLDER MENU")
        print_separator("-", 50)
        print("  1. All Malls Summary")
        print("  2. Revenue Comparison")
        print("  3. Parking Activity Comparison")
        print("  4. Generate Full System Report")
        print("  0. Logout")
        print_separator("-", 50)

        choice = input("  Select an option (0-4): ").strip()

        if choice == "1":
            owner_view_all_malls_summary()
        elif choice == "2":
            owner_view_revenue_comparison()
        elif choice == "3":
            owner_view_parking_activity_comparison()
        elif choice == "4":
            owner_generate_full_report()
        elif choice == "0":
            break
        else:
            print_error("Invalid option. Please choose from 0 to 4.")
            pause()
