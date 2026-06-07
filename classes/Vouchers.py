from typing import override
from classes.IVoucher import IVoucher


class SushiVoucher(IVoucher):
    @override
    def get_name(self) -> str:
        return "Sushi Voucher"

class HotDog(IVoucher):
    @override
    def get_name(self) -> str:
        return "Hot Dog Voucher"

class Pizza(IVoucher):
    @override
    def get_name(self) -> str:
        return "Pizza Voucher"

class BeefNoodles(IVoucher):
    @override
    def get_name(self) -> str:
        return "Beef Noodles Voucher"

class FrenchFries(IVoucher):
    @override
    def get_name(self) -> str:
        return "French Fries Voucher"

class Chicken(IVoucher):
    @override
    def get_name(self) -> str:
        return "Chicken Voucher"

class Shawarma(IVoucher):
    @override
    def get_name(self) -> str:
        return "Shawarma Voucher"

class Borito(IVoucher):
    @override
    def get_name(self) -> str:
        return "Borito Voucher"

class Empanadas(IVoucher):
    @override
    def get_name(self) -> str:
        return "Empanadas Voucher"


AVAILABLE_VOUCHERS: dict[str, IVoucher] = {
    "1": SushiVoucher(),
    "2": HotDog(),
    "3": Pizza(),
    "4": BeefNoodles(),
    "5": FrenchFries(),
    "6": Chicken(),
    "7": Shawarma(),
    "8": Borito(),
    "9": Empanadas(),
}
