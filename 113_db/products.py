from database import get_connection
from decimal import Decimal, InvalidOperation


# Helper: Check if a supplier exists
def supplier_exists(cursor, supplier_id):
    cursor.execute(
        "SELECT COUNT(*) FROM Suppliers WHERE SupplierID = ?",
        (supplier_id,)
    )
    return cursor.fetchone()[0] > 0


# Helper: Check if a category exists
def category_exists(cursor, category_id):
    cursor.execute(
        "SELECT COUNT(*) FROM Categories WHERE CategoryID = ?",
        (category_id,)
    )
    return cursor.fetchone()[0] > 0


# Helper: Display product information
def print_product(product):
    print("-" * 60)
    print("Product ID:", product.ProductID)
    print("Product Name:", product.ProductName)
    print("Category:", product.CategoryName)
    print("Supplier:", product.SupplierName)
    print("Unit Price:", product.UnitPrice)
    print("Units In Stock:", product.UnitsInStock)
    print("Units On Order:", product.UnitsOnOrder)
    print("Reorder Level:", product.ReorderLevel)
    print("Discontinued:", product.Discontinued)


# 1. Display All Products
def display_all_products():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        query = """
        SELECT
            P.ProductID,
            P.ProductName,
            C.CategoryName,
            S.CompanyName AS SupplierName,
            P.UnitPrice,
            P.UnitsInStock,
            P.UnitsOnOrder,
            P.ReorderLevel,
            P.Discontinued
        FROM Products AS P
        LEFT JOIN Categories AS C
            ON P.CategoryID = C.CategoryID
        LEFT JOIN Suppliers AS S
            ON P.SupplierID = S.SupplierID
        ORDER BY P.ProductName
        """

        cursor.execute(query)
        products = cursor.fetchall()

        print("\n========== ALL PRODUCTS ==========")

        for product in products:
            print_product(product)

        print("=" * 60)
        print("Total Products:", len(products))

    except Exception as error:
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# 2. Search Products
def search_products():
    connection = None
    cursor = None

    try:
        name = input("Enter product name: ").strip()

        if not name:
            print("Product name is required!")
            return

        connection = get_connection()
        cursor = connection.cursor()

        query = """
        SELECT
            P.ProductID,
            P.ProductName,
            C.CategoryName,
            S.CompanyName AS SupplierName,
            P.UnitPrice,
            P.UnitsInStock,
            P.UnitsOnOrder,
            P.ReorderLevel,
            P.Discontinued
        FROM Products AS P
        LEFT JOIN Categories AS C
            ON P.CategoryID = C.CategoryID
        LEFT JOIN Suppliers AS S
            ON P.SupplierID = S.SupplierID
        WHERE P.ProductName LIKE ?
        ORDER BY P.ProductName
        """

        cursor.execute(query, ('%' + name + '%',))
        products = cursor.fetchall()

        if products:
            for product in products:
                print_product(product)

            print("Total Results:", len(products))
        else:
            print("No products found.")

    except Exception as error:
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# 3. Display Product Details
def product_details():
    connection = None
    cursor = None

    try:
        product_id = input("Enter Product ID: ").strip()

        if not product_id.isdigit():
            print("Invalid Product ID!")
            return

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                P.ProductID,
                P.ProductName,
                C.CategoryName,
                S.CompanyName AS SupplierName,
                P.UnitPrice,
                P.UnitsInStock,
                P.UnitsOnOrder,
                P.ReorderLevel,
                P.Discontinued
            FROM Products AS P
            LEFT JOIN Categories AS C
                ON P.CategoryID = C.CategoryID
            LEFT JOIN Suppliers AS S
                ON P.SupplierID = S.SupplierID
            WHERE P.ProductID = ?
        """, (int(product_id),))

        product = cursor.fetchone()

        if product:
            print_product(product)
        else:
            print("Product not found!")

    except Exception as error:
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# 4. Add New Product
def add_product():
    connection = None
    cursor = None

    try:
        name = input("Enter Product Name: ").strip()

        if not name:
            print("Product name is required!")
            return

        supplier_input = input("Enter Supplier ID: ").strip()
        category_input = input("Enter Category ID: ").strip()

        price = Decimal(input("Enter Unit Price: ").strip())
        stock = int(input("Enter Units In Stock: ").strip())

        quantity_per_unit = input(
            "Enter Quantity Per Unit: "
        ).strip()

        if price < 0 or stock < 0:
            print("Price and stock cannot be negative!")
            return

        if not supplier_input.isdigit() or not category_input.isdigit():
            print("Supplier ID and Category ID must be numbers!")
            return

        supplier_id = int(supplier_input)
        category_id = int(category_input)

        connection = get_connection()
        cursor = connection.cursor()

        if not supplier_exists(cursor, supplier_id):
            print("Supplier does not exist!")
            return

        if not category_exists(cursor, category_id):
            print("Category does not exist!")
            return

        cursor.execute("""
            INSERT INTO Products
            (
                ProductName,
                SupplierID,
                CategoryID,
                QuantityPerUnit,
                UnitPrice,
                UnitsInStock,
                UnitsOnOrder,
                ReorderLevel,
                Discontinued
            )
            VALUES (?, ?, ?, ?, ?, ?, 0, 0, 0)
        """, (
            name,
            supplier_id,
            category_id,
            quantity_per_unit,
            price,
            stock
        ))

        connection.commit()
        print("Product Added Successfully!")

    except (ValueError, InvalidOperation):
        print("Please enter valid numeric values!")

    except Exception as error:
        if connection:
            connection.rollback()
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# 5. Update Product Price
def update_product_price():
    connection = None
    cursor = None

    try:
        product_id = input("Enter Product ID: ").strip()

        if not product_id.isdigit():
            print("Invalid Product ID!")
            return

        new_price = Decimal(input("Enter New Price: ").strip())

        if new_price < 0:
            print("Price cannot be negative!")
            return

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE Products
            SET UnitPrice = ?
            WHERE ProductID = ?
              AND Discontinued = 0
        """, (new_price, int(product_id)))

        if cursor.rowcount == 0:
            print("Product not found or discontinued!")
            return

        connection.commit()
        print("Product Price Updated Successfully!")

    except (ValueError, InvalidOperation):
        print("Please enter a valid price and product ID!")

    except Exception as error:
        if connection:
            connection.rollback()
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# 6. Restock Product
def restock_product():
    connection = None
    cursor = None

    try:
        product_id = input("Enter Product ID: ").strip()
        quantity = int(input("Enter Quantity to Add: ").strip())

        if not product_id.isdigit() or quantity <= 0:
            print("Enter a valid product ID and positive quantity!")
            return

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE Products
            SET UnitsInStock = UnitsInStock + ?
            WHERE ProductID = ?
              AND Discontinued = 0
        """, (quantity, int(product_id)))

        if cursor.rowcount == 0:
            print("Product not found or discontinued!")
            return

        connection.commit()
        print("Product Restocked Successfully!")

    except ValueError:
        print("Please enter valid numbers!")

    except Exception as error:
        if connection:
            connection.rollback()
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# 7. Low Stock Products
def low_stock_products():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT ProductID, ProductName,
                   UnitsInStock, ReorderLevel
            FROM Products
            WHERE UnitsInStock <= ReorderLevel
              AND Discontinued = 0
            ORDER BY UnitsInStock
        """)

        products = cursor.fetchall()

        print("\n========== LOW STOCK PRODUCTS ==========")

        for product in products:
            print(
                "ID:", product.ProductID,
                "| Name:", product.ProductName,
                "| Stock:", product.UnitsInStock,
                "| Reorder Level:", product.ReorderLevel
            )

        print("Total Low Stock Products:", len(products))

    except Exception as error:
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# 8. Out of Stock Products
def out_of_stock_products():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT ProductID, ProductName, UnitsInStock
            FROM Products
            WHERE UnitsInStock = 0
              AND Discontinued = 0
            ORDER BY ProductName
        """)

        products = cursor.fetchall()

        print("\n========== OUT OF STOCK PRODUCTS ==========")

        for product in products:
            print(
                product.ProductID,
                product.ProductName,
                product.UnitsInStock
            )

        print("Total Out of Stock:", len(products))

    except Exception as error:
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# 9. Search Products by Price Range
def products_by_price_range():
    connection = None
    cursor = None

    try:
        min_price = Decimal(input("Enter Minimum Price: ").strip())
        max_price = Decimal(input("Enter Maximum Price: ").strip())

        if min_price < 0 or max_price < min_price:
            print("Invalid price range!")
            return

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT ProductID, ProductName, UnitPrice
            FROM Products
            WHERE UnitPrice BETWEEN ? AND ?
              AND Discontinued = 0
            ORDER BY UnitPrice
        """, (min_price, max_price))

        products = cursor.fetchall()

        print("\n========== PRODUCTS BY PRICE ==========")

        for product in products:
            print(
                "ID:", product.ProductID,
                "| Name:", product.ProductName,
                "| Price:", product.UnitPrice
            )

        print("Total Results:", len(products))

    except (ValueError, InvalidOperation):
        print("Please enter valid prices!")

    except Exception as error:
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# 10. Discontinue Product
def discontinue_product():
    connection = None
    cursor = None

    try:
        product_id = input("Enter Product ID: ").strip()

        if not product_id.isdigit():
            print("Invalid Product ID!")
            return

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT ProductName, Discontinued
            FROM Products
            WHERE ProductID = ?
        """, (int(product_id),))

        product = cursor.fetchone()

        if not product:
            print("Product not found!")
            return

        if product.Discontinued:
            print("Product is already discontinued!")
            return

        print("Product:", product.ProductName)

        confirm = input(
            "Are you sure you want to discontinue it? (yes/no): "
        ).strip().lower()

        if confirm != "yes":
            print("Operation cancelled.")
            return

        cursor.execute("""
            UPDATE Products
            SET Discontinued = 1
            WHERE ProductID = ?
        """, (int(product_id),))

        connection.commit()

        print("Product Discontinued Successfully!")

    except Exception as error:
        if connection:
            connection.rollback()
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# 11. Products Menu
def products_menu():
    while True:
        print("\n========== PRODUCT MANAGEMENT ==========")
        print("1. Display All Products")
        print("2. Search Products")
        print("3. Product Details")
        print("4. Add New Product")
        print("5. Update Product Price")
        print("6. Restock Product")
        print("7. Low Stock Products")
        print("8. Out of Stock Products")
        print("9. Products by Price Range")
        print("10. Discontinue Product")
        print("0. Return to Main Menu")
        print("========================================")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            display_all_products()

        elif choice == "2":
            search_products()

        elif choice == "3":
            product_details()

        elif choice == "4":
            add_product()

        elif choice == "5":
            update_product_price()

        elif choice == "6":
            restock_product()

        elif choice == "7":
            low_stock_products()

        elif choice == "8":
            out_of_stock_products()

        elif choice == "9":
            products_by_price_range()

        elif choice == "10":
            discontinue_product()

        elif choice == "0":
            break

        else:
            print("Invalid choice! Try again.")