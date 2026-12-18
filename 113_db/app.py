from database import get_connection
from customers import customers_menu
from products import products_menu
from orders import orders_menu
from suppliers import suppliers_menu
from reports import reports_menu


def main_menu():

    while True:

        print("\n" + "=" * 45)
        print("       NORTHWIND MANAGEMENT SYSTEM")
        print("=" * 45)

        print("1. Customer Management")
        print("2. Product Management")
        print("3. Order Management")
        print("4. Supplier Management")
        print("5. Business Reports")
        print("6. Exit")

        print("=" * 45)

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            customers_menu()

        elif choice == "2":
            products_menu()

        elif choice == "3":
            orders_menu()

        elif choice == "4":
            suppliers_menu()

        elif choice == "5":
            reports_menu()

        elif choice == "6":
            print("\nThank you for using Northwind System!")
            break

        else:
            print("\nInvalid choice! Please try again.")


def main():

    connection = None

    try:
        connection = get_connection()

        print("\nDatabase Connected Successfully!")

        main_menu()

    except Exception as error:
        print("\nDatabase Connection Error:")
        print(error)

    finally:
        if connection is not None:
            connection.close()
            print("\nDatabase Connection Closed.")


if __name__ == "__main__":
    main()