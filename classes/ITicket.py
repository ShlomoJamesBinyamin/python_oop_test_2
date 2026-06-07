from abc import ABC, abstractmethod
import datetime as dt

from classes.Customers import Customers
from log_files.logger import log,arrow

class ITicket(ABC):
    def __init__(self, show_name, show_date, row, sit, customer: Customers,
                 price, payment_method, ticket_type):
        self.id = None
        self.show_name = show_name
        self.__base_price = price
        self.sit = sit
        self.customer = customer
        self.show_date = show_date
        self.purchase_date = dt.datetime.now().strftime('%Y|%m|%d %I:%M:%S')
        self.row = row
        self.payment_method = payment_method
        self.type = ticket_type
        self.__calculated_price = self.calc_tot_price()

    def __str__(self):
        return (
            f"{arrow} Ticket Details:\n"
            f"   Show: {self.show_name}  Date: {self.show_date}\n"
            f"   Sit: {self.sit}  Row: {self.row}\n"
            f"   Price: {self.total_price:.2f}  Payment: {self.payment_method}"
            f"  Purchased: {self.purchase_date}\n"
            f"   For: {self.customer.fullname}"
        )

    def __repr__(self) -> str:
        return (
            f"ID: {self.id} | {self.show_name} | "
            f"Row {self.row} Sit {self.sit} | "
            f"Price: {self.total_price:.2f} | "
            f"Payment: {self.payment_method} | "
            f"Date: {self.purchase_date}\n"
        )

    @abstractmethod
    def calc_tot_price(self) -> float:
        pass

    @property
    def price(self) -> float:
        return self.__calculated_price

    @property
    def total_price(self) -> float:
        return self.__calculated_price


    @property
    def show_name(self):
        return self.__show_name
    @show_name.setter
    def show_name(self, x):
        log.info(f"TICKER NAME HAS BEEN SET TO: {x}")
        self.__show_name = x

    @property
    def id(self):
        return self.__id
    @id.setter
    def id(self, x):
        log.info(f"TICKER ID HAS BEEN SET TO: {x}")
        self.__id = x

    @property
    def base_price(self):
        return self.__base_price
    @base_price.setter
    def base_price(self, x):
        log.info(f"TICKER PRICE HAS BEEN SET TO: {x}")
        self.__base_price = float(x)

    @property
    def sit(self):
        return self.__sit
    @sit.setter
    def sit(self, x):
        log.info(f"TICKER SIT HAS BEEN SET TO: {x}")
        self.__sit = x

    @property
    def row(self):
        return self.__row
    @row.setter
    def row(self, x):
        log.info(f"TICKER ROW HAS BEEN SET TO: {x}")
        self.__row = x

    @property
    def customer(self):
        return self.__customer
    @customer.setter
    def customer(self, x):
        self.__customer = x
        log.info(f"TICKET CUSTOMER HAS BEEN SET TO: {x.fullname if x else 'NaHN'}")

    @property
    def show_date(self):
        return self.__show_date
    @show_date.setter
    def show_date(self, x):
        log.info(f"TICKER SHOW_DATE HAS BEEN SET TO: {x}")
        self.__show_date = x

    @property
    def payment_method(self):
        return self.__payment_method
    @payment_method.setter
    def payment_method(self, x):
        log.info(f"TICKER PAYMENT HAS BEEN SET TO: {x}")
        self.__payment_method = x

    @property
    def purchase_date(self):
        return self.__purchase_date
    @purchase_date.setter
    def purchase_date(self,x:dt.datetime | None = dt.datetime.now().strftime('%Y|%m|%d %I:%M:%S')):
        log.info(f"TICKER PURCHASE_DATE HAS BEEN SET TO: {x}")
        self.__purchase_date = x

    @property
    def type(self):
        return self.__type
    @type.setter
    def type(self, x):
        self.__type = x
