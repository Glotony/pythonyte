import tkinter as tk
exchange_rates = exchange_rates = {
    # Distance (all combinations)
    ("Miles", "Kilometers"): 1.60934,
    ("Miles", "Meters"): 1609.34,
    ("Miles", "Centimeters"): 160934,
    ("Miles", "Inches"): 63360,
    ("Miles", "Feet"): 5280,

    ("Kilometers", "Miles"): 0.621371,
    ("Kilometers", "Meters"): 1000,
    ("Kilometers", "Centimeters"): 100000,
    ("Kilometers", "Inches"): 39370.1,
    ("Kilometers", "Feet"): 3280.84,

    ("Meters", "Miles"): 0.000621371,
    ("Meters", "Kilometers"): 0.001,
    ("Meters", "Centimeters"): 100,
    ("Meters", "Inches"): 39.3701,
    ("Meters", "Feet"): 3.28084,

    ("Centimeters", "Miles"): 0.00000621371,
    ("Centimeters", "Kilometers"): 0.00001,
    ("Centimeters", "Meters"): 0.01,
    ("Centimeters", "Inches"): 0.393701,
    ("Centimeters", "Feet"): 0.0328084,

    ("Inches", "Miles"): 1/63360,
    ("Inches", "Kilometers"): 0.0000254,
    ("Inches", "Meters"): 0.0254,
    ("Inches", "Centimeters"): 2.54,
    ("Inches", "Feet"): 1/12,

    ("Feet", "Miles"): 1/5280,
    ("Feet", "Kilometers"): 0.0003048,
    ("Feet", "Meters"): 0.3048,
    ("Feet", "Centimeters"): 30.48,
    ("Feet", "Inches"): 12,

    # Weight (all combinations)
    ("Pounds", "Kilograms"): 0.453592,
    ("Pounds", "Grams"): 453.592,
    ("Pounds", "Milligrams"): 453592,

    ("Kilograms", "Pounds"): 2.20462,
    ("Kilograms", "Grams"): 1000,
    ("Kilograms", "Milligrams"): 1000000,

    ("Grams", "Pounds"): 0.00220462,
    ("Grams", "Kilograms"): 0.001,
    ("Grams", "Milligrams"): 1000,

    ("Milligrams", "Pounds"): 0.00000220462,
    ("Milligrams", "Kilograms"): 0.000001,
    ("Milligrams", "Grams"): 0.001,
}
def convert():
    try:
        input_value = float(input_entry.get())
        from_unit = from_unit_var.get()
        to_unit = to_unit_var.get()

        # same unit
        if from_unit == to_unit:
            result = input_value

        # normal conversion
        elif (from_unit, to_unit) in exchange_rates:
            result = input_value * exchange_rates[(from_unit, to_unit)]

        # reverse conversion auto (this is what you were missing 🔥)
        elif (to_unit, from_unit) in exchange_rates:
            result = input_value / exchange_rates[(to_unit, from_unit)]

        else:
            result_label.config(text="Not supported")
            return

        result_label.config(text=f"Result: {result:.4f}")

    except:
        result_label.config(text="Invalid input")


# UI
root = tk.Tk()
root.title("Unit Converter")

input_entry = tk.Entry(root)
input_entry.pack()

units = [
    "Miles", "Kilometers",
    "Pounds", "Kilograms", "Grams",
    "Inches", "Centimeters",
    "Meters"
]

from_unit_var = tk.StringVar(value="Miles")
to_unit_var = tk.StringVar(value="Kilometers")

tk.OptionMenu(root, from_unit_var, *units).pack()
tk.OptionMenu(root, to_unit_var, *units).pack()

tk.Button(root, text="Convert", command=convert).pack()

result_label = tk.Label(root, text="Result:")
result_label.pack()

root.mainloop()