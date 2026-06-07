from classes.IPayments import IPayment
from log_files.logger import log

class PaymentMethod:
    def __init__(self, method:IPayment):
        self.method = method

    @property
    def method(self):
        return self.__method
    @method.setter
    def method(self, method):
        self.__method = method
        log.info(f"PAYMENT METHOD SET TO: {self.method}")

    def execute_payment(self, amount:float):
        """execute payment method"""
        self.method.pay(amount)
        log.info(f"PAYMENT OF :{amount}$  WAS MADE BY: {self.method}")
