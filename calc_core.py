# calc_core.py
# Constants
MAGNIFICATION = {
    "Light microscope": 1000,
    "Scanning electron microscope": 10000,
    "Transmission electron microscope": 50000
}

UNITS = {
    "nm": 1e6,
    "µm": 1000,
    "mm": 1,
    "cm": 0.1,
    "m": 0.001
}

# Command-line helper functions (for calc_db.py)
def choose_microscope():
    print("\nMicroscope types:")
    items = list(MAGNIFICATION.items())
    for i, (name, _) in enumerate(items, 1):
        print(f"{i}. {name}")
    while True:
        try:
            choice = int(input("Select number: "))
            if 1 <= choice <= len(items):
                return items[choice-1][0]
        except ValueError:
            pass
        print("Invalid choice, try again.")

def choose_unit():
    print("\nOutput units:")
    items = list(UNITS.keys())
    for i, u in enumerate(items, 1):
        print(f"{i}. {u}")
    while True:
        try:
            choice = int(input("Select number: "))
            if 1 <= choice <= len(items):
                return items[choice-1]
        except ValueError:
            pass
        print("Invalid choice, try again.")

def calculate():
    """Command-line version (used when run directly)"""
    measured_mm = float(input("Enter measured size (mm): "))
    micro = choose_microscope()
    factor = MAGNIFICATION[micro]
    real_mm = measured_mm / factor
    unit = choose_unit()
    conv = UNITS[unit]
    real_converted = real_mm / conv
    print(f"\nReal size: {real_converted:.6f} {unit}")

# Function used by the web app (Flask)
def calculate_real_size(measured_mm, microscope_type, output_unit):
    factor = MAGNIFICATION[microscope_type]
    real_mm = measured_mm / factor
    conv = UNITS[output_unit]
    real_converted = real_mm / conv
    breakdown = (
        f"Measured size: {measured_mm} mm\n"
        f"Microscope: {microscope_type} (magnification {factor}x)\n"
        f"Real size in mm = {measured_mm} / {factor} = {real_mm:.6f} mm\n"
        f"Converted to {output_unit}: {real_mm:.6f} mm / {conv} = {real_converted:.6f} {output_unit}"
    )
    return real_converted, breakdown

if __name__ == "__main__":
    calculate()