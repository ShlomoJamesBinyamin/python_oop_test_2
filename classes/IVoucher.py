from log_files.logger import log
from abc import ABC, abstractmethod


class IVoucher(ABC):
    """
    vouchers interface.
    get_name and eat methods required
    """

    @abstractmethod
    def get_name(self):
        pass

    def eat(self):
        print("Here is your food, enjoy!")
        log.info(f"VOUCHER EATEN: {self.get_name()}")