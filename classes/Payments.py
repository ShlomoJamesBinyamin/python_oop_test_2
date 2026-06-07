from classes.IPayments import IPayment
from datetime import datetime
from typing import override
from log_files.logger import log,notify
#======================================================================
class CASH(IPayment):
    @override
    def pay(self, amount:float):
        print(f"Payment Of {amount: .2f}$ Approved.")
        log.info(f"PAID {amount: .2f}$ BY CASH.")
#======================================================================

#======================================================================
class CREDIT(IPayment):
    def __init__(self, card_number: str, expiration_date: str, cvv: str):
        self.card_number = card_number
        self.expiration_date = expiration_date
        self.cvv = cvv

    @override
    def pay(self, amount: float):
        if check_card_number(self):
            print(f" Paid: {amount: .2f} By Credit, {self.card_number[-4:]}")
            log.info(f"{amount: .2f} BY CREDIT, {self.card_number[-4:]}")
        else: raise ValueError("Invalid Card Number")
#======================================================================

#======================================================================
class CHECK(IPayment):
    def __init__(self,bank_code:str, branch_number:str, check_number:str, account_number:str):
        self.bank_code = bank_code
        self.branch_number = branch_number
        self.check_number = check_number
        self.account_number = account_number

    @override
    def pay(self, amount: float):
        if check_check(self):
            print(f"Paid: {amount: .2f} By Check, From Account: {self.account_number[-4:]}")
            log.info(f"{amount: .2f} BY CHECK:\n ACCOUNT: {self.account_number[-4:]}\n BANK: {self.bank_code}|{self.branch_number}\n CHECK: {self.check_number}")
        else: raise ValueError("Invalid Check")
#======================================================================

#======================================================================
# class_payments.py — add:
class OTHER(IPayment):
    def __init__(self, description: str):
        self.description = description

    def pay(self, amount: float):
        print(f"Paid: {amount:.2f} Via {self.description}")
        log.info(f"{amount:.2f} BY OTHER: {self.description}")
#======================================================================

#======================================================================
def check_card_number(card):
    """this to validate the card details for real interfaces"""
    try:
        if not len(card.card_number.strip()) == 16:
            print(f"{card.card_number} is not valid")
            log.error(f"{card.card_number} is not valid")
            return False
        exp_date = datetime.strptime(card.expiration_date, "%m/%y").date()
        if not exp_date > datetime.today().date():
            print(f"{exp_date} is not valid")
            log.error(f"{exp_date} is not valid")
            return False
        if not len(card.cvv) in (3, 4):
            print(f"{card.cvv} is not valid")
            log.error(f"{card.cvv} is not valid")
            return False
    except ValueError:
        log.error("PAYMENT DENIED: INVALID CARD DETAILS")
        print(f"{notify} Card Details Not Valid")
        return False
    return True

#======================================================================
def check_check(check):
    """this to verify the check details for real interface"""
    valid_banks = ["10", "11", "12", "04", "20", "31","46","52"]
    if not check.bank_code in valid_banks:
        log.error("PAYMENT DENIED: INVALID BANK CODE")
        return False
    if not (1<= int(check.branch_number) <= 3):
        log.error("PAYMENT DENIED: INVALID BRANCH NUMBER")
        return False
    if len(check.account_number) < 6:
        log.error("PAYMENT DENIED: INVALID ACCOUNT NUMBER")
        return False
    if len(check.check_number) <= 0:
        log.error("PAYMENT DENIED: INVALID CHECK NUMBER")
        return False
    return True




