import tkinter as tk
from tkinter import messagebox
from forex_python.converter import CurrencyRates
import socket

root = tk.Tk()
root.title("Currency Converter")
root.geometry('450x420')
root.configure(bg='#E6F7FF')

currencies = [
    "USD ($)", "GBP (£)", "EUR (€)", "NGN (₦)",
    "INR (₹)", "JPY (¥)", "CAD (C$)", "ZAR (R)"
]

variable1 = tk.StringVar(root)
variable2 = tk.StringVar(root)
variable1.set("USD ($)")
variable2.set("NGN (₦)")

tk.Label(root, text="Amount:", font=("Arial", 12), bg='#E6F7FF').grid(row=1, column=0, padx=10, pady=10)
Amount1_field = tk.Entry(root, font=("Arial", 12), width=15)
Amount1_field.grid(row=1, column=1, padx=10, pady=10)

tk.Label(root, text="Converted:", font=("Arial", 12), bg='#E6F7FF').grid(row=2, column=0, padx=10, pady=10)
Amount2_field = tk.Entry(root, font=("Arial", 12), width=15)
Amount2_field.grid(row=2, column=1, padx=10, pady=10)

FromMenu = tk.OptionMenu(root, variable1, *currencies)
FromMenu.config(width=12, font=("Arial", 10))
FromMenu.grid(row=1, column=2, padx=10)

ToMenu = tk.OptionMenu(root, variable2, *currencies)
ToMenu.config(width=12, font=("Arial", 10))
ToMenu.grid(row=2, column=2, padx=10)

rate_label = tk.Label(root, text="", font=("Arial", 12), bg="#E6F7FF")
rate_label.grid(row=4, column=0, columnspan=3, pady=20)

symbols = {"USD": "$", "GBP": "£", "EUR": "€", "NGN": "₦", "INR": "₹", "JPY": "¥", "CAD": "C$", "ZAR": "R"}

def is_connected():
    try:
        socket.create_connection(("8.8.8.8", 53), timeout=3)
        return True
    except OSError:
        return False

def RealTimeCurrencyConversion():
    if not is_connected():
        messagebox.showerror("No Internet", "Please check your internet connection.")
        return

    try:
        Amount2_field.delete(0, tk.END)
        Amount2_field.insert(0, "Loading...")  # show loading message

        root.update_idletasks()  # refresh UI immediately

        c = CurrencyRates()
        from_currency = variable1.get().split()[0]
        to_currency = variable2.get().split()[0]
        amount = float(Amount1_field.get())

        # Fetch conversion with timeout
        new_amt = c.convert(from_currency, to_currency, amount)
        new_amount = float("{:.2f}".format(new_amt))

        symbol = symbols[to_currency]
        Amount2_field.delete(0, tk.END)
        Amount2_field.insert(0, f"{symbol}{new_amount:,.2f}")

        rate = c.get_rate(from_currency, to_currency)
        rate_label.config(text=f"1 {from_currency} = {rate:.2f} {to_currency}")

    except ValueError:
        messagebox.showerror("Error", "Please enter a valid amount.")
    except Exception:
        Amount2_field.delete(0, tk.END)
        messagebox.showerror("Error", "Conversion failed! The currency rate source is not ready.\nPlease try again later.")

def clear_all():
    Amount1_field.delete(0, tk.END)
    Amount2_field.delete(0, tk.END)
    rate_label.config(text="")

def swap_currency():
    temp = variable1.get()
    variable1.set(variable2.get())
    variable2.set(temp)

convert_btn = tk.Button(root, text="Convert", command=RealTimeCurrencyConversion, font=("Arial", 12), bg="#4CAF50", fg="white", width=10)
convert_btn.grid(row=3, column=1, pady=10)

clear_btn = tk.Button(root, text="Clear", command=clear_all, font=("Arial", 12), bg="#FF9800", fg="white", width=10)
clear_btn.grid(row=3, column=0, pady=10)

swap_btn = tk.Button(root, text="Swap", command=swap_currency, font=("Arial", 12), bg="#2196F3", fg="white", width=10)
swap_btn.grid(row=3, column=2, pady=10)

root.mainloop()
