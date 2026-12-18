from database import get_connection
from decimal import Decimal, InvalidOperation


# 1. Display All Orders
def display_all_orders():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                O.OrderID,
                O.CustomerID,
                C.CompanyName,
                O.OrderDate,
                O.ShippedDate,
                O.Freight
            FROM Orders AS O
            LEFT JOIN Customers AS C
                ON O.CustomerID = C.CustomerID
            ORDER BY O.OrderID DESC
        """)

        orders = cursor.fetchall()

        print("\n========== ALL ORDERS ==========")

        for order in orders:
            print("-" * 50)
            print("Order ID:", order.OrderID)
            print("Customer ID:", order.CustomerID)
            print("Customer:", order.CompanyName)
            print("Order Date:", order.OrderDate)
            print("Shipped Date:", order.ShippedDate)
            print("Freight:", order.Freight)

        print("-" * 50)
        print("Total Orders:", len(orders))

    except Exception as error:
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# 2. Display Order Details
def order_details():
    connection = None
    cursor = None

    try:
        order_id = input("Enter Order ID: ").strip()

        if not order_id.isdigit():
            print("Invalid Order ID!")
            return

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                O.OrderID,
                P.ProductName,
                OD.UnitPrice,
                OD.Quantity,
                OD.Discount,
                (OD.UnitPrice * OD.Quantity *
                 (1 - OD.Discount)) AS LineTotal
            FROM Orders AS O
            INNER JOIN [Order Details] AS OD
                ON O.OrderID = OD.OrderID
            INNER JOIN Products AS P
                ON OD.ProductID = P.ProductID
            WHERE O.OrderID = ?
        """, (int(order_id),))

        details = cursor.fetchall()

        if not details:
            print("Order not found or has no details!")
            return

        print("\n========== ORDER DETAILS ==========")

        for item in details:
            print("-" * 50)
            print("Order ID:", item.OrderID)
            print("Product:", item.ProductName)
            print("Unit Price:", item.UnitPrice)
            print("Quantity:", item.Quantity)
            print("Discount:", item.Discount)
            print("Line Total:", item.LineTotal)

        total = sum(
            Decimal(str(item.LineTotal or 0))
            for item in details
        )

        print("-" * 50)
        print("Order Total:", total)

    except Exception as error:
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# 3. Create New Order
def create_order():
    connection = None
    cursor = None

    try:
        customer_id = input("Enter Customer ID: ").strip().upper()
        employee_input = input("Enter Employee ID: ").strip()
        shipper_input = input("Enter Shipper ID: ").strip()

        if not employee_input.isdigit() or not shipper_input.isdigit():
            print("Employee ID and Shipper ID must be numbers!")
            return

        employee_id = int(employee_input)
        shipper_id = int(shipper_input)

        product_count = int(
            input("How many different products? ").strip()
        )

        if product_count <= 0:
            print("Product count must be positive!")
            return

        items = []
        used_products = set()

        connection = get_connection()
        cursor = connection.cursor()

        # Check customer
        cursor.execute("""
            SELECT COUNT(*)
            FROM Customers
            WHERE CustomerID = ?
        """, (customer_id,))

        if cursor.fetchone()[0] == 0:
            print("Customer not found!")
            return

        # Check employee
        cursor.execute("""
            SELECT COUNT(*)
            FROM Employees
            WHERE EmployeeID = ?
        """, (employee_id,))

        if cursor.fetchone()[0] == 0:
            print("Employee not found!")
            return

        # Check shipper
        cursor.execute("""
            SELECT COUNT(*)
            FROM Shippers
            WHERE ShipperID = ?
        """, (shipper_id,))

        if cursor.fetchone()[0] == 0:
            print("Shipper not found!")
            return

        # Collect order items
        for i in range(product_count):
            print("\nProduct", i + 1)

            product_input = input("Enter Product ID: ").strip()
            quantity = int(input("Enter Quantity: ").strip())
            discount = Decimal(
                input("Enter Discount (0 to 0.10): ").strip()
            )

            if not product_input.isdigit() or quantity <= 0:
                print("Invalid product ID or quantity!")
                return

            product_id = int(product_input)

            if product_id in used_products:
                print("Duplicate product IDs are not allowed!")
                return

            if discount < 0 or discount > Decimal("0.10"):
                print("Invalid discount!")
                return

            used_products.add(product_id)

            cursor.execute("""
                SELECT ProductName, UnitPrice, UnitsInStock,
                       Discontinued
                FROM Products
                WHERE ProductID = ?
            """, (product_id,))

            product = cursor.fetchone()

            if not product:
                print("Product not found!")
                return

            if product.Discontinued:
                print("This product is discontinued!")
                return

            if product.UnitsInStock < quantity:
                print("Insufficient stock for:", product.ProductName)
                return

            items.append({
                "product_id": product_id,
                "name": product.ProductName,
                "price": product.UnitPrice,
                "quantity": quantity,
                "discount": discount
            })

        # Show confirmation
        print("\n========== ORDER SUMMARY ==========")

        total = Decimal("0")

        for item in items:
            line_total = (
                Decimal(str(item["price"]))
                * item["quantity"]
                * (Decimal("1") - item["discount"])
            )

            total += line_total

            print(
                item["name"],
                "| Quantity:", item["quantity"],
                "| Total:", line_total
            )

        print("Order Total:", total)

        confirm = input(
            "Confirm order? (yes/no): "
        ).strip().lower()

        if confirm != "yes":
            print("Order cancelled before saving.")
            return

        # Start transaction
        cursor.execute("SET XACT_ABORT ON")
        cursor.execute("BEGIN TRANSACTION")

        cursor.execute("""
            INSERT INTO Orders
            (
                CustomerID,
                EmployeeID,
                OrderDate,
                ShipVia,
                Freight
            )
            VALUES (?, ?, GETDATE(), ?, 0)
        """, (customer_id, employee_id, shipper_id))

        cursor.execute("SELECT CAST(SCOPE_IDENTITY() AS INT)")
        order_id = cursor.fetchone()[0]

        for item in items:

            # Guarded stock update
            cursor.execute("""
                UPDATE Products
                SET UnitsInStock = UnitsInStock - ?
                WHERE ProductID = ?
                  AND UnitsInStock >= ?
                  AND Discontinued = 0
            """, (
                item["quantity"],
                item["product_id"],
                item["quantity"]
            ))

            if cursor.rowcount != 1:
                raise Exception(
                    "Stock changed or product is unavailable."
                )

            cursor.execute("""
                INSERT INTO [Order Details]
                (
                    OrderID,
                    ProductID,
                    UnitPrice,
                    Quantity,
                    Discount
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                order_id,
                item["product_id"],
                item["price"],
                item["quantity"],
                item["discount"]
            ))

        cursor.execute("COMMIT TRANSACTION")

        print("\nOrder Created Successfully!")
        print("Order ID:", order_id)

    except (ValueError, InvalidOperation):
        print("Please enter valid numbers!")

    except Exception as error:
        if cursor:
            try:
                cursor.execute("""
                    IF @@TRANCOUNT > 0
                        ROLLBACK TRANSACTION
                """)
            except Exception:
                pass

        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# 4. Pending Orders
def pending_orders():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                OrderID,
                CustomerID,
                OrderDate,
                RequiredDate
            FROM Orders
            WHERE ShippedDate IS NULL
            ORDER BY OrderDate
        """)

        orders = cursor.fetchall()

        print("\n========== PENDING ORDERS ==========")

        for order in orders:
            print(
                "Order ID:", order.OrderID,
                "| Customer:", order.CustomerID,
                "| Date:", order.OrderDate,
                "| Required:", order.RequiredDate
            )

        print("Total Pending Orders:", len(orders))

    except Exception as error:
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# 5. Ship Order
def ship_order():
    connection = None
    cursor = None

    try:
        order_input = input("Enter Order ID: ").strip()

        if not order_input.isdigit():
            print("Invalid Order ID!")
            return

        order_id = int(order_input)

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE Orders
            SET ShippedDate = GETDATE()
            WHERE OrderID = ?
              AND ShippedDate IS NULL
        """, (order_id,))

        if cursor.rowcount == 0:
            print("Order not found or already shipped!")
            return

        connection.commit()

        print("Order Shipped Successfully!")

    except Exception as error:
        if connection:
            connection.rollback()
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# 6. Orders Menu
def orders_menu():
    while True:
        print("\n========== ORDER MANAGEMENT ==========")
        print("1. Display All Orders")
        print("2. Order Details")
        print("3. Create New Order")
        print("4. Pending Orders")
        print("5. Ship Order")
        print("0. Return to Main Menu")
        print("======================================")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            display_all_orders()

        elif choice == "2":
            order_details()

        elif choice == "3":
            create_order()

        elif choice == "4":
            pending_orders()

        elif choice == "5":
            ship_order()

        elif choice == "0":
            break

        else:
            print("Invalid choice! Try again.")