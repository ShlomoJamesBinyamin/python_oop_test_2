from abc import ABC, abstractmethod

class Animal(ABC):
    """base class for all animals"""

    @abstractmethod
    def Eat(self):
        pass

    @abstractmethod
    def Sleep(self):
        pass



class WaterAnimal(Animal, ABC):
    """animal's sub-abstract class"""

    @abstractmethod
    def SwimTo(self, destination: str):
        pass

    def Eat(self):
        print(f"{self.__class__.__name__} eats underwater.")

    def Sleep(self):
        print(f"{self.__class__.__name__} sleeps floating gently.")


class LandAnimal(Animal, ABC):
    """animal's sub-abstract class"""

    @abstractmethod
    def MoveTo(self, destination: str):
        pass

    def Eat(self):
        print(f"{self.__class__.__name__} eats on land.")

    def Sleep(self):
        print(f"{self.__class__.__name__} curls up and sleeps.")



class Goldfish(WaterAnimal):

    def SwimTo(self, destination: str):
        print(f"Goldfish swims toward {destination}.")

    def HideFromCat(self):
        print("Goldfish dives behind a rock and now safe from the cat")


class Whale(WaterAnimal):

    def SwimTo(self, destination: str):
        print(f"Whale glides toward {destination}.")

    def ChaseSailboats(self):
        print("Whale chases a sailboat in the open see")



class Hamster(LandAnimal):

    def MoveTo(self, destination: str):
        print(f"Hamster sprints on its wheel toward {destination}.")

    def PlanEscape(self):
        print("Hamster is plotting its grand escape...")


class Dog(LandAnimal):

    def MoveTo(self, destination: str):
        print(f"Dog walk happily toward {destination}.")

    def ChaseCars(self):
        print("Dog went on chasing a passing car")

    def Drool(self):
        print("Dog drools restlessly.")


class Cat(LandAnimal):

    def MoveTo(self, destination: str):
        print(f"Cat goes silently toward {destination}.")

    def OverthrowHumans(self):
        print("Cat kicks items off the table — the revolution begins.")

    def CoughUpFurballs(self):
        print("Cat produces a furball. not so pleasant to watch")


if __name__ == "__main__":
    animals: list[Animal] = [
        Goldfish(), Whale(), Hamster(), Dog(), Cat()
    ]

    print("=== Animal Hierarchy Demo ===\n")
    for animal in animals:
        animal.Eat()
        animal.Sleep()

        if isinstance(animal, WaterAnimal):
            animal.SwimTo("the deep end")
        if isinstance(animal, LandAnimal):
            animal.MoveTo("the park")

        if isinstance(animal, Goldfish):    animal.HideFromCat()
        if isinstance(animal, Whale):       animal.ChaseSailboats()
        if isinstance(animal, Hamster):     animal.PlanEscape()
        if isinstance(animal, Dog):         animal.ChaseCars(); animal.Drool()
        if isinstance(animal, Cat):         animal.OverthrowHumans(); animal.CoughUpFurballs()
        print()
