class Item:
    def __init__(self, name: str, price: float, quantity=0):
        #Run validations to the received arguments
        assert price >= 0, f"Price {price} is not greater than or equal to zero!"
        assert quantity >= 0, f"Quantity {quantity} is not greater than or equal to zero!"

        # Assign to self object
        self.name = name
        self.price = price
        self.quantity = quantity

    def calculate_total_price(self):
        return self.price * self.quantity


# Creating objects
item1 = Item("Phone", 100, 7)
item2 = Item("Laptop", 1000, -3)

# Display total prices
print(item1.calculate_total_price())  # 500
print(item2.calculate_total_price())  # 3000

# Display details
print(item1.name, item1.price, item1.quantity)
print(item2.name, item2.price, item2.quantity)

# Display totals again
print(item1.calculate_total_price())
print(item2.calculate_total_price())
