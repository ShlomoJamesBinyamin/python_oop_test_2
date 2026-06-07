from log_files.logger import log, line, arrow, success, failure
from classes.Customers import Customers
from mains.signin_method import sign_in_method
from mains.login_method import log_in_method
from mains.config_ import get_saved_user_info

def junction() -> Customers | None:
    saved = get_saved_user_info()
    if saved:
        print(f"\n{success} Auto-login as: {saved.fullname} (from saved preferences)")
        print(f"{arrow} Press Enter to continue, or type 'n' to switch account.")
        ans = input(f"{line}| ").strip().lower()
        if ans != "n":
            log.info(f"AUTO-LOGIN: {saved.fullname}")
            return saved

    while True:
        print(f"\n\n{'—'*16}| Welcome!")
        print(f"\n  Press 1: Log In")
        print(f"  Press 2: Register New Account")
        print(f"  Press Enter: Exit\n")

        raw = input(f"{line}| Your choice: ").strip()
        if not raw:
            print(f"\n{arrow} Exiting.\n")
            log.info("JUNCTION: user exited")
            return None

        try:
            choice = int(raw)
        except ValueError:
            print(f"{failure} Enter 1 or 2.")
            continue

        if choice == 1:
            customer = log_in_method()
            if customer:
                print(f"{success} Logged in as: {customer.fullname}")
                log.info(f"LOGIN: {customer.fullname}")
                return customer

        elif choice == 2:
            if sign_in_method():
                print(f"{line}| Registration complete. Please log in to verify.\n")
                customer = log_in_method()
                if customer:
                    return customer
            else:
                print(f"\n{failure} Registration failed. Returning to menu.")
                log.error("SIGN-IN FAILED")
        else:
            print(f"{failure} Invalid choice.")
