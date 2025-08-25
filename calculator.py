from tkinter import *

# Function to update expression
def press(num):
    current = entry_strvar.get()
    entry_strvar.set(current + str(num))

# Function to evaluate expression
def equal():
    try:
        result = str(eval(entry_strvar.get().replace('x', '*')))
        entry_strvar.set(result)
    except:
        entry_strvar.set("Error")

# Function to clear entry
def clear():
    entry_strvar.set("")

# Function to exit the application
def exit_app():
    root.destroy()  # Gracefully closes the Tkinter window

# Creating GUI window
root = Tk()
root.title("OLUSOJI MATTHEW Calculator")
root.geometry('265x500')
root.resizable(0, 0)
root.configure(background='LightCyan2')

# StringVar variable
entry_strvar = StringVar(root)

# Heading
Label(root, text='OLUSOJI MATTHEW Calculator', font=("Comic Sans MS", 15), bg='LightCyan2').place(x=25, y=0)
Label(root, text="Press 'x' for multiplication", font=("Georgia", 10), bg='LightCyan2').place(x=30, y=30)

# Entry field
eqn_entry = Entry(root, justify=RIGHT, textvariable=entry_strvar, width=22, font=12)
eqn_entry.place(x=10, y=70)

# Buttons
buttons = [
    ('7', 10, 120), ('8', 70, 120), ('9', 130, 120), ('/', 190, 120),
    ('4', 10, 180), ('5', 70, 180), ('6', 130, 180), ('x', 190, 180),
    ('1', 10, 240), ('2', 70, 240), ('3', 130, 240), ('-', 190, 240),
    ('0', 10, 300), ('.', 70, 300), ('=', 130, 300), ('+', 190, 300)
]

for (text, x, y) in buttons:
    if text == '=':
        Button(root, text=text, width=5, height=2, command=equal).place(x=x, y=y)
    else:
        Button(root, text=text, width=5, height=2, command=lambda t=text: press(t)).place(x=x, y=y)

# Clear and Exit buttons
Button(root, text='C', width=10, height=2, command=clear).place(x=10, y=360)
Button(root, text='Exit', width=10, height=2, command=exit_app, bg='red', fg='white').place(x=130, y=360)

# Run the application
root.mainloop()

