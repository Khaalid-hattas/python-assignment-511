# KZN Smart Mall Parking Management System
### PRO511 - Programming 511 | Semester 1 Assignment

---

## Project Overview

This system is a fully functional Python console application that manages parking operations across three KwaZulu-Natal shopping malls. It supports three user roles (Customer, Admin, Owner), enforces mall-specific pricing rules, and persists all data to JSON files between program runs.

---

## How to Run

### Requirements
- Python 3.8 or higher (no external libraries needed)

### Steps
```bash
# Navigate to the project folder
cd kzn_parking

# Run the system
python main.py
```

That is all. The system will create the `data/` folder and seed default accounts automatically on first run.

---

## Folder Structure

```
kzn_parking/
├── main.py          # Entry point - starts the program
├── auth.py          # User registration, login, logout, role control
├── malls.py         # Mall configuration and pricing engine
├── parking.py       # Vehicle entry, exit, payment, customer menus
├── reports.py       # Admin and owner reporting menus
├── storage.py       # JSON file read/write (data persistence)
├── utils.py         # Shared helpers: formatting, validation, I/O
└── data/
    ├── users.json            # All user accounts
    ├── parking_records.json  # All parking session records
    └── payments.json         # All payment transactions
```

---

## Pre-Loaded Test Accounts

| Username         | Password   | Role    | Mall                         |
|------------------|------------|---------|------------------------------|
| `admin_gateway`  | Admin@123  | Admin   | Gateway Theatre of Shopping  |
| `admin_pavilion` | Admin@123  | Admin   | Pavilion Shopping Centre     |
| `admin_lalucia`  | Admin@123  | Admin   | La Lucia Mall                |
| `owner`          | Owner@123  | Owner   | All malls                    |
| `thabo`          | Thabo@123  | Customer| -                            |
| `priya`          | Priya@123  | Customer| -                            |

Register new customer accounts from the main menu at any time.

---

## Mall Pricing Rules

| Mall                        | Pricing        | Rate          | Cap   | Capacity |
|-----------------------------|----------------|---------------|-------|----------|
| Gateway Theatre of Shopping | Flat Rate      | R15 per visit | None  | 250      |
| Pavilion Shopping Centre    | Hourly Rate    | R10 per hour  | None  | 180      |
| La Lucia Mall               | Capped Hourly  | R12 per hour  | R60   | 150      |

**Hourly rules:** Part of an hour counts as a full hour (rounded up using `math.ceil()`).

**Examples:**
- Pavilion, 90 minutes → 2 hours billed → R20.00
- La Lucia, 7 hours → R84.00 raw → capped at R60.00

---

## Feature List

### Customer
- Register vehicle entry at any mall
- Register vehicle exit (fee calculated automatically)
- Pay outstanding balances
- View full parking history
- View full payment history
- Check current parking status (estimated fee shown)

### Parking Administrator
- View all active vehicles at their assigned mall
- Monitor capacity with a visual bar
- View daily parking activity
- View revenue report with recent transactions

### Owner / Shareholder
- All-mall summary comparison table
- Revenue comparison across all three malls
- Parking activity comparison (sessions, averages)
- Full comprehensive system report

---

## Data Persistence

All data is stored in JSON files inside the `data/` folder:

- `users.json` — user accounts with hashed passwords (SHA-256)
- `parking_records.json` — every parking session (entry → exit → status)
- `payments.json` — every confirmed payment with receipt details

Data persists between all runs — the system behaves like a real-world database.

---

## Error Handling

The system handles:
- Invalid menu selections (prompts again, never crashes)
- Wrong username or password (3 attempts, then returns to menu)
- Duplicate usernames on registration
- Duplicate plate entries (prevents double check-in at same mall)
- Mall at full capacity (blocks new entries)
- Invalid plate number format
- Empty inputs (prompts again)
- Exiting a vehicle not belonging to the logged-in user

---

## PRO511 Concepts Used

| Concept             | Where Used                                      |
|---------------------|-------------------------------------------------|
| Variables           | Throughout all modules                          |
| Input / Output      | `utils.py` - all input/print functions          |
| Functions           | Every module has well-named, focused functions  |
| If / If-Else        | Pricing logic, menu routing, validation         |
| Loops               | All menu loops, record searches                 |
| Boolean Logic       | Role checks, capacity checks, payment status    |
| Lists               | All records stored as lists of dictionaries     |
| Dictionaries        | User, parking record, payment, mall structures  |
| File Handling       | `storage.py` - JSON read/write                  |
| Modular Programming | 6 separate modules with clear responsibilities  |
| Validation          | Plate numbers, passwords, menus, empty inputs   |
| Formatted Output    | Tables, receipts, banners, separators           |
| Comments/Docstrings | Every function has a docstring                  |
| `datetime` module   | Entry/exit times, duration calculation          |
| `math.ceil()`       | Rounding up partial hours for billing           |
| `hashlib`           | SHA-256 password hashing                        |
| `uuid`              | Unique IDs for records and payments             |

---

## Demonstration Walkthrough (Lecturer Demo)

1. **Run `python main.py`** — see the ASCII banner
2. **Register a new customer** — show validation (short password, duplicate username)
3. **Login as customer** — enter vehicle at Gateway (flat rate)
4. **Exit vehicle** — show fee breakdown and receipt
5. **Login as `admin_gateway`** — view active vehicles, capacity bar, daily activity
6. **Login as `owner`** — run full comparison report across all three malls
7. **Test La Lucia cap** — enter at 08:00, exit at 15:00, show R60 cap applied

---

*Richfield Graduate Institute of Technology | PRO511 Semester 1*
