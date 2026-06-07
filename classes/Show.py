from datetime import datetime

from classes.Customers import Customers
from classes.IVoucher import IVoucher
from log_files.logger import log, arrow,line
from classes.ITicket import ITicket

class Show:
    def __init__(self, name, price, date, tickets_limit, sits, rows):
        self.id = None
        self.name = name
        self.ticket_price = price
        self.date = date
        self.tickets_limit = tickets_limit
        self.__tickets_sold:list[ITicket] = []
        self.__vouchers = {}
        self.map = self.build_map(sits,rows)


    def __str__(self):
        return (f"{arrow} Show Details:"
                f"\n    id: {self.id}"
                f"\n    Name: {self.name}"
                f"\n    Date: {self.date}"
                f"\n    Available Tickets: {self.tickets_limit - len(self.__tickets_sold)}"
                )

    # Ticket Management
    def add_ticket(self, ticket: ITicket):
        """add a sold ticket to the show"""
        self.__tickets_sold.append(ticket)
        log.info(f"TICKET ADDED: {ticket.id} TO SHOW: {self.name}")
        return

    def remove_ticket(self, ticket: ITicket):
        """remove a ticket from the show"""
        if ticket in self.__tickets_sold:
            self.__tickets_sold.remove(ticket)
            log.info(f"TICKET REMOVED: {ticket.id} FROM SHOW: {self.name}")
        else:
            log.error(f"TICKET {ticket.id} NOT FOUND IN SHOW: {self.name}")
        return


    # Voucher Management
    def give_food_voucher(self, customer: Customers, food_voucher: IVoucher):
        """give voucher to customer. adds voucher to customers data"""
        if customer.id in self.__vouchers:
            print(f"Customer {customer.fullname} already has a voucher for this show!")
            log.info(f"VOUCHER DENIED: {customer.fullname} ALREADY HAS ONE")
            return
        self.__vouchers[customer.id] = food_voucher.get_name()
        customer.get_food_voucher(food_voucher)
        log.info(f"VOUCHER {food_voucher.get_name()} GIVEN TO {customer.fullname}")
        print(f"Enjoy your {food_voucher.get_name()}!")

    def take_food_voucher(self, customer: Customers):
        """take voucher back from customer.
        removes from show tracking dict and from customer's voucher list."""
        if customer.id not in self.__vouchers:
            print(f"{customer.fullname} has no voucher for this show.")
            log.info(f"TAKE VOUCHER FAILED: {customer.fullname} HAS NO VOUCHER")
            return
        voucher_name = self.__vouchers.pop(customer.id)
        for v in list(customer.vouchers):
            if v.get_name() == voucher_name:
                customer.vouchers.remove(v)
                log.info(f"VOUCHER {voucher_name} TAKEN BACK FROM {customer.fullname}")
                print(f"Voucher {voucher_name} has been taken back.")
                return
        log.error(f"VOUCHER {voucher_name} NOT FOUND IN CUSTOMER {customer.fullname} LIST")

    def print_show_vouchers(self):
        """print which customers have received vouchers for this show"""
        if not self.__vouchers:
            print(f"{arrow} No vouchers have been given for this show yet.")
            return
        print(f"{arrow} Vouchers Given For This Show:")
        for customer_id, voucher_name in self.__vouchers.items():
            print(f"{line} Customer ID: {customer_id} → {voucher_name}")


    # Revenue and Discount
    @property
    def revenue(self):
        """calculate the total revenue from all sold tickets """
        return sum(ticket.price for ticket in self.__tickets_sold)

    def total_discount(self) -> float:
        """total discount amount given across all VIP tickets"""
        discount = 0.0
        for ticket in self.__tickets_sold:
            if ticket.type == "vip":
                discount += ticket.base_price - ticket.price   # original - discounted
        return discount

    def print_revenue(self):
        """prints the show's revenue"""
        print(f"{arrow} Show's Revenue: {self.revenue}")

    # Sit Map
    def build_map(self, sits: int, rows: int) -> list:
        """build 2D sits map: map[row][sit]"""
        self.__map = [['v' for _ in range(sits)] for _ in range(rows)]
        log.info(f"SHOW MAP BUILT: {rows} ROWS x {sits} SITS")
        return self.__map

    def is_sit_available(self, target_row: int, target_sit: int) -> bool:
        """
        Check if a sit is valid and available.
        map indexed as map[row][sit].
        """
        try:
            _ = self.__map[target_row][target_sit]   # FIX: was [sit][row] — reversed
        except IndexError:
            log.error(f"SEAT INVALID: Row {target_row}, Sit {target_sit} out of bounds")
            print(f"Seat Row {target_row} Sit {target_sit} does not exist.")
            return False
        for ticket in self.__tickets_sold:
            if ticket.row == target_row and ticket.sit == target_sit:
                log.info(f"SEAT UNAVAILABLE: Row {target_row} Sit {target_sit}")
                return False
        log.info(f"SEAT AVAILABLE: Row {target_row} Sit {target_sit}")
        return True

    def print_show_map(self):
        """print 2D map: v= available, X= taken"""
        import copy
        show_map = copy.deepcopy(self.__map)
        for ticket in self.__tickets_sold:
            try:
                show_map[ticket.row][ticket.sit] = "X"   # FIX: consistent [row][sit]
            except IndexError:
                log.error(f"Ticket {ticket.id} has invalid seat: Row {ticket.row} Sit {ticket.sit}")

        sits_count = len(show_map[0]) if show_map else 0
        print(f"{line}| Show Seating Map |{line}")
        print(f"{line}| 'v' = Available  'X' = Taken\n")
        header = "        " + " ".join(f"{i:2}" for i in range(sits_count))
        print(header)
        for row_idx, row_list in enumerate(show_map):
            row_display = f"Row {row_idx:2}: " + " ".join(f"{seat:>2}" for seat in row_list)
            print(row_display)

    def load_tickets_from_db(self, tickets: list[ITicket]):
        """used by row_to_show to bulk-set tickets without appending one by one"""
        self.__tickets_sold = tickets
        log.info(f"SHOW {self.name}: LOADED {len(tickets)} TICKETS FROM DB")

    def load_vouchers_from_db(self, vouchers_dict: dict):
        """used by row_to_show to set voucher tracking dict from DB JSON"""
        self.__vouchers = vouchers_dict
        log.info(f"SHOW {self.name}: LOADED VOUCHERS FROM DB")

    def tickets_sold_ids(self) -> list[int]:
        """returns list of ticket IDs for DB serialization"""
        return [t.id for t in self.__tickets_sold if t.id is not None]


    @property
    def id(self):
        return self.__id
    @id.setter
    def id(self, x):
        self.__id = x
        log.info(f"SHOW'S ID SET TO: {self.id}")

    @property
    def name(self):
        return self.__name
    @name.setter
    def name(self, x):
        self.__name = x
        log.info(f"SHOW'S NAME SET TO: {self.name}")

    @property
    def date(self):
        return self.__date
    @date.setter
    def date(self, x :datetime | None = None):
        self.__date = x
        log.info(f"SHOW'S DATE SET TO: {self.date}")

    @property
    def tickets_limit(self):
        return self.__tickets_limit
    @tickets_limit.setter
    def tickets_limit(self, x):
        self.__tickets_limit = x
        log.info(f"SHOW'S TICKET LIMIT SET TO: {self.tickets_limit}")

    @property
    def ticket_price(self):
        return self.__ticket_price
    @ticket_price.setter
    def ticket_price(self, x):
        self.__ticket_price = x
        log.info(f"SHOW'S TICKET PRICE SET TO: {self.ticket_price}")

    @property
    def vouchers(self):
        return self.__vouchers


    @property
    def tickets_sold(self):
        return  self.__tickets_sold
    @tickets_sold.setter
    def tickets_sold(self, x):
        self.__tickets_sold.append(x)
        log.info(f"SHOW'S SOLD TICKETS UPDATED: {self.tickets_sold}")

    @property
    def map(self):
        """should be a 2d array of pre-stated sits and rows for the show"""
        return self.__map
    @map.setter
    def map(self, x):
        self.__map = x
        log.info(f"SHOW'S MAP SET")