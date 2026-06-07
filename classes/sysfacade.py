import time

from classes.ITicket import ITicket
from classes.Tickets import RegTicket, VIPTicket
from classes.Show import Show
from classes.Vouchers import AVAILABLE_VOUCHERS
from classes.Customers import Customers
from classes.Payments import CHECK, CREDIT, CASH, check_check, OTHER, check_card_number
from classes.Payments_context import PaymentMethod
from db_files import db_actions
from db_files.db_actions import update_show, update_customer
from log_files.logger import log, line, arrow, success, failure, notify


def find_show() -> Show | None:
    """method utilize searching for show in db"""
    log.info(f"AT: {__file__}: find_show: called")
    while True:
        print(f"{arrow} Search Shows By Name Or ID (Enter to cancel):")
        choice = str(input(f"{line} Your choice: ")).strip()
        if not choice:
            return None
        result = (db_actions.search_show(has_id=int(choice))
                  if choice.isdigit()
                  else db_actions.search_show(name=choice))
        if result:
            print(f"{success}: Show Found: {result}")
            return result
        print(f"{failure}: '{choice}' Not Found. Try Again Or Press Enter To Cancel.")


def build_ticket(show: Show, customer: Customers) -> ITicket | None:
    """build ticket - no purchase yet"""
    if not show:
        print(f"{failure} No show selected.")
        return None

    log.info(f"AT: {__file__}: build_ticket")
    print(f"\n\n{arrow} Current Show's Map:")
    show.print_show_map()

    while True:
        try:
            print(f"{arrow} Pick Your Sit:")
            row = int(input(f"{arrow}| Row:"))
            sit = int(input(f"{arrow}| Sit:"))
        except ValueError:
            print(f"{notify} Row And Sit Must Be Numbers. Try Again.")
            continue

        if show.is_sit_available(row, sit):
            print(f"{success} Sit Available")
            break
        print(f"{failure} Sit {sit} In Row {row} Is Not Available. Try A Different One.")

    try:
        if customer.account_type == "vip":
            ticket = VIPTicket(
                show_name=show.name, show_date=show.date,
                row=row, sit=sit, customer=customer,
                price=show.ticket_price, payment_method=None, ticket_type="vip"
            )
        else:
            ticket = RegTicket(
                show_name=show.name, show_date=show.date,
                row=row, sit=sit, customer=customer,
                price=show.ticket_price, payment_method=None, ticket_type="regular"
            )
    except Exception as e:
        print(f"{failure} Could not build ticket: {e}")
        log.error(f"build_ticket error: {e}")
        return None

    print(ticket)
    log.info(f"TICKET BUILT: {customer.fullname} | {show.name} Row {row} Sit {sit}")
    return ticket


def purchase_ticket(ticket: ITicket, customer: Customers, show: Show) -> bool:
    """purchase method for ticket"""
    if not ticket:
        print(f"{failure} No Ticket. Cancelling.")
        return False

    print(f"{arrow} Choose Payment Method:")
    print(f"  1: Cash  2: Credit  3: Check  4: Other")
    payment = pick_payment(customer)

    if not payment:
        print(f"{failure} No Payment Selected. Cancelling.")
        return False

    try:
        payment.execute_payment(ticket.price)
    except Exception as e:
        print(f"{failure} Payment failed: {e}")
        return False

    ticket.payment_method = customer.saved_payment

    db_actions.insert_ticket(ticket)
    show.add_ticket(ticket)
    customer.add_ticket(ticket.id)
    db_actions.update_show(show)
    db_actions.update_customer(customer)

    print(f"{success} Ticket Purchased Successfully!")
    log.info(f"TICKET PURCHASED: {customer.fullname} | {show.name}")
    pick_voucher(customer, show)
    return True


def pick_voucher(customer: Customers, show: Show):
    """make the customer pick a food type voucher for the show"""
    print(f"\n{arrow} Would you like a food voucher? (Press Enter to skip)")
    print(f"{arrow} Available Vouchers:")
    for key, voucher in AVAILABLE_VOUCHERS.items():
        print(f"{line}|  {key}: {voucher.get_name()}")

    choice = str(input(f"{arrow}| Your Choice: ")).strip()
    if not choice:
        print("No voucher selected.")
        return

    if choice in AVAILABLE_VOUCHERS:
        show.give_food_voucher(customer, AVAILABLE_VOUCHERS[choice])
        db_actions.update_show(show)
        db_actions.update_customer(customer)
    else:
        print(f"{failure} Invalid choice. No voucher given.")
        log.error(f"VOUCHER PICK FAILED: INVALID CHOICE {choice}")


def pick_payment(customer: Customers) -> PaymentMethod | None:
    """payment method for ticket"""
    payment = None
    try:
        choice = int(input(f"{line}| Your Choice (1-4): "))
        if choice == 1:
            method = CASH()
            payment = PaymentMethod(method)
            customer.saved_payment = "cash"
        elif choice == 2:
            method = get_credit()
            payment = PaymentMethod(method) if method else None
            customer.saved_payment = "credit"
        elif choice == 3:
            method = get_check()
            payment = PaymentMethod(method) if method else None
            customer.saved_payment = "check"
        elif choice == 4:
            desc = input(f"{line}| Describe Payment Method: ").strip()
            method = OTHER(desc)
            payment = PaymentMethod(method)
            customer.saved_payment = "other"
        else:
            print(f"{notify} Invalid option.")
    except ValueError:
        print(f"{notify}| Your Choice Is Not A Valid Choice. (Should Be 1-4)")
    return payment


def get_credit() -> CREDIT | None:
    """get credit card details"""
    while True:
        card_number = input(f"{line}| Card Number (16 digits): ").strip()
        card_date   = input(f"{line}| Expiry Date (MM/YY): ").strip()
        card_cvv    = input(f"{line}| CVV (3-4 digits): ").strip()
        if not any([card_number, card_date, card_cvv]):
            print(f"{notify} No data entered. Cancelling.")
            return None
        if check_card_number(CREDIT(card_number, card_date, card_cvv)):
            return CREDIT(card_number, card_date, card_cvv)
        print(f"{notify} Invalid card details. Try again.")


def get_check() -> CHECK | None:
    """get check details"""
    while True:
        bank     = input(f"{line}| Bank Code: ").strip()
        branch   = input(f"{line}| Branch Number: ").strip()
        check_no = input(f"{line}| Check Number: ").strip()
        account  = input(f"{line}| Account Number: ").strip()
        if not any([bank, branch, check_no, account]):
            print(f"{notify} No data entered. Cancelling.")
            return None
        if check_check(CHECK(bank, branch, check_no, account)):
            return CHECK(bank, branch, check_no, account)
        print(f"{notify} Invalid check details. Try again.")


class SysFacade:
    """Facade: all user-facing menu actions."""

    def __init__(self, user: Customers):
        self.user = user

    def view_account(self):
        print(f"\n{self.user}")

    def view_tickets(self):
        tickets = db_actions.load_tickets(self.user)
        if not tickets:
            print(f"\nNo Tickets Found In Your Account")
        else:
            print(f"\n{arrow} Your Tickets:")
            for t in tickets:
                print(repr(t))

    def view_vouchers(self):
        if not self.user.vouchers:
            print(f"\nNo Vouchers Found In Your Account")
        else:
            print(f"\n{arrow} Your Vouchers:")
            for v in self.user.vouchers:
                print(f"  {line}| {v.get_name()}")

    def view_available_shows(self):
        shows = db_actions.show_all_shows()
        if not shows:
            print(f"{notify} Sorry, No Available Shows Found.")
        else:
            print(f"\n{arrow} Printing All Available Shows:")
            for show in shows:
                print(show)

    def pick_show(self):
        while True:
            print(f"\n{arrow} Showing All Available Shows:")
            self.view_available_shows()
            show = find_show()
            if not show:
                print(f"{failure} No show selected.")
                return
            ticket = build_ticket(show, self.user)
            if not ticket:
                return
            print(f"{arrow} Would You Like To Proceed To Purchase?")
            if str(input(f"{line}| Y/N: ")).lower() == "y":
                if purchase_ticket(ticket=ticket, customer=self.user, show=show):
                    print(f"{notify} Congrats! See You At The Show!")
                    return
            else:
                print(f"{failure} Purchase Cancelled. Try Again? (Y/N)")
                if str(input(f"{line}| ")).lower() != "y":
                    return

    def go_to_show(self):
        """Watch a show and optionally use food voucher."""
        print(f"\n{arrow} Which Show Would You Like To Go To?")
        tickets = db_actions.load_tickets(self.user)
        if not tickets:
            print(f"{notify} You have no tickets.")
            return

        shows = []
        for i, ticket in enumerate(tickets):
            s = db_actions.search_show(name=ticket.show_name)
            shows.append(s)
            print(f"  {i}: {ticket.show_name} | Row {ticket.row} Sit {ticket.sit}")

        while True:
            try:
                choice = int(input(f"{line}| Choose index (0-{len(shows)-1}): "))
                if 0 <= choice < len(shows):
                    break
                print(f"{notify} Out of range.")
            except ValueError:
                print(f"{notify} Enter a number.")

        show   = shows[choice]
        ticket = tickets[choice]

        show.remove_ticket(ticket)
        self.user.remove_ticket(ticket.id)
        db_actions.delete_ticket(ticket.id)

        print(f"\n {show.name} Was Chosen! Let's GO!!!")
        print(f"\n.....Sounds Of Amazing Show And Happy People....")
        time.sleep(0.2)
        print(f".....Sounds Of Amazing Show And Happy People....")
        time.sleep(0.2)
        print(f".....Sounds Of Amazing Show And Happy People....\n")

        print(f"\n Do You Want To Use A Food Voucher? (Voucher will be discarded either way)")
        if str(input(f"{line}| Y/N: ")).lower() == "y":
            self.user.eat_food_voucher()
        else:
            print(f"\n That Is YOUR Loss...")

        show.take_food_voucher(self.user)
        time.sleep(0.2)
        print(f"\n.....Dimming lights....")
        time.sleep(0.2)
        print(f".....Gates Are Now Open...\n")
        time.sleep(0.2)
        print(f"\n Your Show Has Ended. Hope You Enjoyed! Until Next Time!")
        update_customer(self.user)
        update_show(show)
