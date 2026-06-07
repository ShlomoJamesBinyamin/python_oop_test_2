from log_files.logger import log, arrow, line, success
from classes.IVoucher import IVoucher

class Customers:

    def __init__(self, first_name, last_name, email, delivery_address, account_type, discount):
        self.id               = None
        self.first_name       = first_name
        self.last_name        = last_name
        self.email            = email
        self.delivery_address = delivery_address
        self.account_type     = account_type.lower()
        self.discount         = discount
        self.__vouchers: list[IVoucher] = []
        self.__tickets:  list[int]      = []
        self.saved_payment = None

    def __str__(self):
        return (f"{arrow} Customer Details:\n"
                f"   ID:{self.id}\n"
                f"   Name: {self.fullname}\n"
                f"   Email: {self.email}\n"
                f"   Address: {self.delivery_address}\n"
                f"   Type: {self.account_type}\n"
                f"   Discount: ({self.discount})\n"
                f"   Vouchers: {len(self.__vouchers)}\n"
                f"   Tickets: {len(self.__tickets)}")

    @property
    def fullname(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return None

    def get_food_voucher(self, voucher: IVoucher):
        """add voucher object to the customer's list."""
        self.__vouchers.append(voucher)
        log.info(f"{self.fullname} GOT A NEW VOUCHER")
        print(f"{success} HEY {self.fullname}! You Got A New VOUCHER!")

    def eat_food_voucher(self):
        """Fuse and pop the first voucher"""
        if not self.__vouchers:
            print(f"No Vouchers Found For {self.fullname}. Try Going To Shows To Get Some!")
            return
        voucher = self.__vouchers.pop(0)
        voucher.eat()
        log.info(f"{self.fullname} USED VOUCHER: {voucher.get_name()}")
        print(f"{line} Hope You Enjoyed Your Food!")

    def reset_vouchers(self):
        self.__vouchers = []
        log.info(f"RESETTING VOUCHERS LIST FOR: {self.fullname}")

    def add_ticket(self, ticket_id: int):
        """add ticket object to the customer's list."""
        if ticket_id not in self.__tickets:
            self.__tickets.append(ticket_id)
            log.info(f"{self.fullname} ADDED TICKET: {ticket_id}")
            print(f"{success} HEY {self.fullname}! TICKET ADDED SUCCESSFULLY!")

    def remove_ticket(self, ticket_id: int):
        if ticket_id in self.__tickets:
            self.__tickets.remove(ticket_id)
            log.info(f"{self.fullname} REMOVED TICKET: {ticket_id}")
        else:
            log.info(f"{self.fullname} TICKET NOT FOUND: {ticket_id}")

    def reset_tickets(self):
        self.__tickets = []
        log.info(f"RESETTING TICKETS LIST FOR: {self.fullname}")

    # ── properties ───────────────────────────────────────────────────
    @property
    def id(self):
        return self.__id
    @id.setter
    def id(self, x):
        self.__id = x
        log.info(f"CUSTOMER'S ID SET TO: {x}")

    @property
    def first_name(self):
        return self.__first_name
    @first_name.setter
    def first_name(self, x: str):
        self.__first_name = x.lower()
        log.info(f"FIRST NAME SET TO: {x}")

    @property
    def last_name(self):
        return self.__last_name
    @last_name.setter
    def last_name(self, x: str):
        self.__last_name = x.lower()
        log.info(f"LAST NAME SET TO: {x}")

    @property
    def email(self):
        return self.__email
    @email.setter
    def email(self, x: str):
        self.__email = x.lower()
        log.info(f"{self.fullname if self.fullname else 'CUSTOMER'}'S EMAIL SET TO: {x}")

    @property
    def delivery_address(self):
        return self.__delivery_address
    @delivery_address.setter
    def delivery_address(self, x: str):
        self.__delivery_address = x.lower()
        log.info(f"{self.fullname if self.fullname else 'CUSTOMER'}'S ADDRESS SET TO: {x}")

    @property
    def account_type(self):
        return self.__account_type
    @account_type.setter
    def account_type(self, x: str):
        self.__account_type = "vip" if x.lower().strip() == "vip" else "regular"
        log.info(f"{self.fullname if self.fullname else 'CUSTOMER'}'S TYPE SET TO: {self.__account_type}")

    @property
    def discount(self):
        return self.__discount
    @discount.setter
    def discount(self, x):
        if self.account_type != "vip":
            self.__discount = 0
            return
        self.__discount = float(x) if x else 0.0
        log.info(f"{self.fullname if self.fullname else 'CUSTOMER'}'S VIP DISCOUNT SET TO: {x}")

    @property
    def saved_payment(self):
        return self.__saved_payment
    @saved_payment.setter
    def saved_payment(self, x):
        self.__saved_payment = x
        log.info(f"{self.fullname if self.fullname else 'CUSTOMER'} SAVED PAYMENT: {x}")

    @property
    def vouchers(self) -> list:
        return self.__vouchers
    @vouchers.setter
    def vouchers(self, x: list):
        """FIX BUG-4: accept list[IVoucher] (already resolved by db_actions)."""
        self.__vouchers = x if isinstance(x, list) else []
        log.info(f"{self.fullname if self.fullname else 'CUSTOMER'}'S VOUCHERS LIST SET")

    @property
    def tickets(self) -> list:
        return self.__tickets
    @tickets.setter
    def tickets(self, x: list):
        """FIX BUG-5: always store list[int]."""
        ids = []
        for item in x:
            if isinstance(item, int):
                ids.append(item)
            else:
                try:
                    ids.append(int(item))
                except Exception:
                    log.error(f"tickets setter: skipping non-int item {type(item)}")
        self.__tickets = ids
        log.info(f"{self.fullname if self.fullname else 'CUSTOMER'}'S TICKETS LIST SET")
