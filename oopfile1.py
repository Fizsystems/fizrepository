class school:
    schtype= "Public"
    schtype1 = "Private"
    def __init__(self, name, age, address):
        self.name = name
        self.age = age
        self.address = address
        print("school class")
        print("name: ", self.name)
        print("age: ", self.age)
        print("address: ", self.address)
        print("school class")
        print()

p1 = school("ABC School", 50, "New York")
p2 = school("XYZ School", 10, "London")
p3 = school("PQR School", 20, "Paris")
p4 = school("JKL School", 30, "Tokyo")
p5 = school("MNO School", 40, "Sydney")
#print()
print(p1.name)
print(p1.age)
print(p1.address)
print(p1.schtype)
print(p1.schtype1)
print("-----------------------------------------------------")
