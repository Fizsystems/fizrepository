# Single Inheritance
class Dog:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def display_name(self):
        print(f"Dog's name is {self.name}")


# Child class inheriting from Dog
class Labrador(Dog):
    def sound(self):
        print("Labrador says: Woof Woof!")


# Create object of Labrador
lab = Labrador("Buddy", 3)
lab.display_name()  # from parent class
lab.sound()         # from child class
