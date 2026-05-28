
from utils import (print_banner, print_separator, print_error,
                   print_info, clear_screen, pause)
from storage import initialise_data_folder
from auth import (seed_default_accounts, register_customer,
                  login, logout, get_role_label)
from parking import customer_menu
from reports import admin_menu, owner_menu



def main():
    """
    Main program loop. Handles the startup sequence and top-level navigation.
    
    Flow:
        1. Initialise data files and seed default accounts
        2. Show banner and main menu (Login / Register / Exit)
        3. On login, route to the correct menu based on role
        4. Loop back to main menu after logout
    """
    # --- System startup ---
    initialise_data_folder()
    seed_default_accounts()

    # --- Main application loop ---
    while True:
        clear_screen()
        print_banner()

        print("  MAIN MENU")
        print_separator("-", 40)
        print("  1. Login")
        print("  2. Register as Customer")
        print("  3. Exit System")
        print_separator("-", 40)

        choice = input("  Select an option (1-3): ").strip()

        # --- OPTION 1: LOGIN ---
        if choice == "1":
            clear_screen()
            current_user = login()

            if current_user:
                role = current_user["role"]
                print_info(f"Role: {get_role_label(role)}")

                # Route to the correct menu based on role
                if role == "customer":
                    customer_menu(current_user)
                elif role == "admin":
                    admin_menu(current_user)
                elif role == "owner":
                    owner_menu(current_user)
                else:
                    print_error("Unknown role. Please contact the system administrator.")
                    pause()

                logout(current_user)

        # --- OPTION 2: REGISTER ---
        elif choice == "2":
            clear_screen()
            register_customer()

        # --- OPTION 3: EXIT ---
        elif choice == "3":
            print()
            print_separator("=", 60)
            print("  Thank you for using KZN Smart Mall Parking System!".center(60))
            print("  Goodbye.".center(60))
            print_separator("=", 60)
            print()
            break

        else:
            print_error("Invalid option. Please enter 1, 2, or 3.")
            pause()



if __name__ == "__main__":
    main()
