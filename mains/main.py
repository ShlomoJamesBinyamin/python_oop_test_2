from log_files.logger import log, line, arrow, notify
from db_files.database_setup import setup
from classes.sysfacade import SysFacade
from mains.junction import junction

def main_menu(main_facade: SysFacade):
    commands = {
        1: ("View Customer's Info",             main_facade.view_account),
        2: ("View Customer's Tickets",          main_facade.view_tickets),
        3: ("View Customer's Unused Vouchers",  main_facade.view_vouchers),
        4: ("View All Available Shows",         main_facade.view_available_shows),
        5: ("Buy New Ticket",                   main_facade.pick_show),
        6: ("Watch Show",                       main_facade.go_to_show),
        7: ("Exit",                             None),
    }

    while True:
        print(f"\n{line*3} MAIN MENU {line*3}")
        for k, (label, _) in commands.items():
            print(f"{arrow} {k}: {label}")
        try:
            choice = int(input(f"{line}| Your Choice: "))
            if choice == 7 or choice == 0:
                log.info("USER EXITED")
                break
            if choice in commands:
                commands[choice][1]()
            else:
                print(f"{notify} Invalid Choice")
        except (ValueError, TypeError):
            print(f"{notify} Please Enter A Valid Option Number")


if __name__ == '__main__':
    log.info("SOFTWARE START")
    setup()
    user = junction()
    if user:
        main_facade = SysFacade(user)
        main_menu(main_facade)
    log.info("SOFTWARE END")
