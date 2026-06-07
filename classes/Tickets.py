from log_files.logger import log,line

from classes.ITicket import ITicket

class RegTicket(ITicket):
    def calc_tot_price(self):
        """calculate total price for regular ticket purchase"""
        log.info(f"{line} REGULAR TICKET TOTAL PRICE: {self.base_price}")
        return self.base_price


class VIPTicket(ITicket):
    def calc_tot_price(self) -> float:
        """VIP ticket — validate customer is VIP then apply discount"""
        if self.customer.account_type != "vip":
            log.error(f"CUSTOMER {self.customer.fullname} IS NOT VIP. PURCHASE DENIED")
            raise Exception("CUSTOMER NOT VIP, PURCHASE DENIED")
        discounted = self.base_price * (1 - self.customer.discount / 100)
        log.info(f"{line} VIP PRICE: {self.base_price} → {discounted} FOR: {self.customer.fullname}")
        return discounted
