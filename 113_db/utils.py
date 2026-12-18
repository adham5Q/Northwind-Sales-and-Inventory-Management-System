from datetime import datetime


def print_header(title):
    print("\n" + "=" * 65)
    print(title.center(65))
    print("=" * 65)


def print_line():
    print("-" * 65)


def get_valid_integer(message, minimum=None, maximum=None):
    while True:
        try:
            value = int(input(message))

            if minimum is not None and value < minimum:
                print(f"Value must be at least {minimum}.")
                continue

            if maximum is not None and value > maximum:
                print(f"Value must not exceed {maximum}.")
                continue

            return value

        except ValueError:
            print("Please enter a valid integer.")


def get_valid_float(message, minimum=None):
    while True:
        try:
            value = float(input(message))

            if minimum is not None and value < minimum:
                print(f"Value must be at least {minimum}.")
                continue

            return value

        except ValueError:
            print("Please enter a valid number.")


def get_required_text(message):
    while True:
        value = input(message).strip()

        if value:
            return value

        print("This field is required.")


def confirm_action(message):
    answer = input(
        message + " (yes/no): "
    ).strip().lower()

    return answer == "yes"


def format_currency(value):
    if value is None:
        value = 0

    return f"${float(value):,.2f}"


def format_date(value):
    if value is None:
        return "Not Available"

    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d")

    return str(value)


def pause():
    input("\nPress Enter to continue...")


def print_success(message):
    print(f"\n[SUCCESS] {message}")


def print_error(message):
    print(f"\n[ERROR] {message}")


def print_warning(message):
    print(f"\n[WARNING] {message}")