from database import get_connection


# 1. Display All Customers
def display_all_customers():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT CustomerID, CompanyName, ContactName,
                   Country, Phone
            FROM Customers
            ORDER BY CompanyName
        """)

        customers = cursor.fetchall()

        print("\n========== ALL CUSTOMERS ==========")

        for customer in customers:
            print(
                customer.CustomerID,
                customer.CompanyName,
                customer.ContactName,
                customer.Country,
                customer.Phone
            )

        print("-----------------------------------")
        print("Total Customers:", len(customers))

    except Exception as error:
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# 2. Search Customer
def search_customer():
    connection = None
    cursor = None

    try:
        name = input("Enter company name to search: ").strip()

        if not name:
            print("Please enter a company name.")
            return

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT CustomerID, CompanyName, ContactName,
                   Country, Phone
            FROM Customers
            WHERE CompanyName LIKE ?
            ORDER BY CompanyName
        """, ('%' + name + '%',))

        customers = cursor.fetchall()

        for customer in customers:
            print(
                customer.CustomerID,
                customer.CompanyName,
                customer.ContactName,
                customer.Country,
                customer.Phone
            )

        print("Total Results:", len(customers))

    except Exception as error:
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# 3. Add New Customer
def add_customer():
    connection = None
    cursor = None

    try:
        customer_id = input("Enter Customer ID (5 characters): ").strip().upper()

        if len(customer_id) != 5:
            print("Customer ID must contain exactly 5 characters.")
            return

        company_name = input("Enter Company Name: ").strip()

        if not company_name:
            print("Company Name is required.")
            return

        contact_name = input("Enter Contact Name: ").strip()
        country = input("Enter Country: ").strip()
        phone = input("Enter Phone: ").strip()

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM Customers
            WHERE CustomerID = ?
        """, (customer_id,))

        if cursor.fetchone()[0] > 0:
            print("This Customer ID already exists!")
            return

        cursor.execute("""
            INSERT INTO Customers
            (CustomerID, CompanyName, ContactName, Country, Phone)
            VALUES (?, ?, ?, ?, ?)
        """, (customer_id, company_name, contact_name, country, phone))

        connection.commit()
        print("Customer Added Successfully!")

    except Exception as error:
        if connection:
            connection.rollback()
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# 4. Update Customer
def update_customer():
    connection = None
    cursor = None

    try:
        customer_id = input("Enter Customer ID: ").strip().upper()

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT CustomerID, CompanyName, Address, Phone
            FROM Customers
            WHERE CustomerID = ?
        """, (customer_id,))

        customer = cursor.fetchone()

        if not customer:
            print("Customer not found!")
            return

        print("\nCompany:", customer.CompanyName)
        print("Current Address:", customer.Address)
        print("Current Phone:", customer.Phone)

        new_phone = input("Enter New Phone: ").strip()
        new_address = input("Enter New Address: ").strip()

        cursor.execute("""
            UPDATE Customers
            SET Phone = ?, Address = ?
            WHERE CustomerID = ?
        """, (new_phone, new_address, customer_id))

        connection.commit()
        print("Customer Updated Successfully!")

    except Exception as error:
        if connection:
            connection.rollback()
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

# 6. Customer Order History and Statistics
def customer_order_history():
    connection = None
    cursor = None

    try:
        customer_id = input("Enter Customer ID: ").strip().upper()

        connection = get_connection()
        cursor = connection.cursor()

        # Check customer
        cursor.execute("""
            SELECT CompanyName
            FROM Customers
            WHERE CustomerID = ?
        """, (customer_id,))

        customer = cursor.fetchone()

        if not customer:
            print("Customer not found!")
            return

        print("\nCustomer:", customer.CompanyName)

        # Display order history
        cursor.execute("""
            SELECT
                O.OrderID,
                O.OrderDate,
                SUM(
                    OD.UnitPrice * OD.Quantity * (1 - OD.Discount)
                ) AS OrderTotal
            FROM Orders AS O
            INNER JOIN [Order Details] AS OD
                ON O.OrderID = OD.OrderID
            WHERE O.CustomerID = ?
            GROUP BY O.OrderID, O.OrderDate
            ORDER BY O.OrderDate DESC
        """, (customer_id,))

        orders = cursor.fetchall()

        print("\n========== ORDER HISTORY ==========")

        for order in orders:
            print(
                "Order ID:", order.OrderID,
                "| Date:", order.OrderDate,
                "| Total:", round(float(order.OrderTotal), 2)
            )

        if not orders:
            print("No orders found.")

        # Customer statistics
        cursor.execute("""
            SELECT
                COUNT(DISTINCT O.OrderID) AS TotalOrders,
                COALESCE(
                    SUM(OD.UnitPrice * OD.Quantity * (1 - OD.Discount)),
                    0
                ) AS TotalSpent,
                AVG(OrderTotals.OrderTotal) AS AverageOrder
            FROM Customers AS C
            LEFT JOIN Orders AS O
                ON C.CustomerID = O.CustomerID
            LEFT JOIN [Order Details] AS OD
                ON O.OrderID = OD.OrderID
            OUTER APPLY (
                SELECT
                    SUM(D.UnitPrice * D.Quantity * (1 - D.Discount))
                    AS OrderTotal
                FROM [Order Details] AS D
                WHERE D.OrderID = O.OrderID
            ) AS OrderTotals
            WHERE C.CustomerID = ?
        """, (customer_id,))

        stats = cursor.fetchone()

        print("\n========== CUSTOMER STATISTICS ==========")
        print("Total Orders:", stats.TotalOrders)
        print("Total Spent:", round(float(stats.TotalSpent), 2))

        if stats.AverageOrder is not None:
            print("Average Order:", round(float(stats.AverageOrder), 2))
        else:
            print("Average Order: N/A")

    except Exception as error:
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()
# 7. Delete Customer
def delete_customer():
    connection = None
    cursor = None

    try:
        customer_id = input("Enter Customer ID to delete: ").strip().upper()

        if not customer_id:
            print("Customer ID is required!")
            return

        connection = get_connection()
        cursor = connection.cursor()

        # Check if customer exists
        cursor.execute("""
            SELECT CustomerID, CompanyName
            FROM Customers
            WHERE CustomerID = ?
        """, (customer_id,))

        customer = cursor.fetchone()

        if not customer:
            print("Customer not found!")
            return

        # Check if customer has orders
        cursor.execute("""
            SELECT COUNT(*)
            FROM Orders
            WHERE CustomerID = ?
        """, (customer_id,))

        order_count = cursor.fetchone()[0]

        if order_count > 0:
            print("Cannot delete this customer!")
            print("This customer has", order_count, "orders.")
            return

        print("Customer:", customer.CompanyName)

        confirm = input("Are you sure you want to delete? (yes/no): ").strip().lower()

        if confirm != "yes":
            print("Delete cancelled.")
            return

        cursor.execute("""
            DELETE FROM Customers
            WHERE CustomerID = ?
        """, (customer_id,))

        connection.commit()

        print("Customer Deleted Successfully!")

    except Exception as error:
        if connection:
            connection.rollback()
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()
# 7. Customer Menu
def customers_menu():
    while True:
        print("\n========== CUSTOMER MANAGEMENT ==========")
        print("1. Display All Customers")
        print("2. Search Customer")
        print("3. Add New Customer")
        print("4. Update Customer")
        print("5. Delete Customer")
        print("0. Return to Main Menu")
        print("=========================================")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            display_all_customers()
        elif choice == "2":
            search_customer()
        elif choice == "3":
            add_customer()
        elif choice == "4":
            update_customer()
        elif choice == "5":
            delete_customer()
        elif choice == "0":
            break
        else:
            print("Invalid choice! Try again.")