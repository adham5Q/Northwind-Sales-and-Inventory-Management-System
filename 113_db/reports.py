from database import get_connection


def run_report(title, query, params=()):
    conn = get_connection()

    if not conn:
        return

    try:
        cursor = conn.cursor()
        cursor.execute(query, params)

        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]

        print("\n" + "=" * 75)
        print(title.upper())
        print("=" * 75)

        print("Total Records:", len(rows))
        print("-" * 75)

        if not rows:
            print("No data found.")
            return

        for row in rows:
            print("-" * 75)
            for column, value in zip(columns, row):
                print(f"{column}: {value}")

    except Exception as e:
        print("Report Error:", e)

    finally:
        conn.close()


# 1. Sales by Year
def sales_by_year():
    run_report(
        "Sales By Year",
        """
        SELECT
            YEAR(o.OrderDate) AS SalesYear,
            SUM(od.UnitPrice * od.Quantity * (1 - od.Discount))
                AS TotalSales
        FROM Orders o
        JOIN [Order Details] od
            ON o.OrderID = od.OrderID
        GROUP BY YEAR(o.OrderDate)
        ORDER BY SalesYear
        """
    )


# 2. Sales by Month
def sales_by_month():
    run_report(
        "Sales By Month",
        """
        SELECT
            YEAR(o.OrderDate) AS SalesYear,
            MONTH(o.OrderDate) AS SalesMonth,
            SUM(od.UnitPrice * od.Quantity * (1 - od.Discount))
                AS TotalSales
        FROM Orders o
        JOIN [Order Details] od
            ON o.OrderID = od.OrderID
        GROUP BY YEAR(o.OrderDate), MONTH(o.OrderDate)
        ORDER BY SalesYear, SalesMonth
        """
    )


# 3. Top Selling Products
def top_selling_products():
    run_report(
        "Top Selling Products",
        """
        SELECT TOP 10
            p.ProductID,
            p.ProductName,
            SUM(od.Quantity) AS TotalQuantitySold,
            SUM(od.UnitPrice * od.Quantity * (1 - od.Discount))
                AS TotalRevenue
        FROM Products p
        JOIN [Order Details] od
            ON p.ProductID = od.ProductID
        GROUP BY p.ProductID, p.ProductName
        ORDER BY TotalQuantitySold DESC
        """
    )


# 4. Sales by Category
def sales_by_category():
    run_report(
        "Sales By Category",
        """
        SELECT
            c.CategoryName,
            SUM(od.UnitPrice * od.Quantity * (1 - od.Discount))
                AS TotalSales
        FROM Categories c
        JOIN Products p
            ON c.CategoryID = p.CategoryID
        JOIN [Order Details] od
            ON p.ProductID = od.ProductID
        GROUP BY c.CategoryName
        ORDER BY TotalSales DESC
        """
    )


# 5. Sales by Customer
def sales_by_customer():
    run_report(
        "Sales By Customer",
        """
        SELECT TOP 20
            c.CustomerID,
            c.CompanyName,
            COUNT(DISTINCT o.OrderID) AS TotalOrders,
            SUM(od.UnitPrice * od.Quantity * (1 - od.Discount))
                AS TotalSales
        FROM Customers c
        JOIN Orders o
            ON c.CustomerID = o.CustomerID
        JOIN [Order Details] od
            ON o.OrderID = od.OrderID
        GROUP BY c.CustomerID, c.CompanyName
        ORDER BY TotalSales DESC
        """
    )


# 6. Sales by Employee
def sales_by_employee():
    run_report(
        "Sales By Employee",
        """
        SELECT
            e.EmployeeID,
            e.FirstName + ' ' + e.LastName AS EmployeeName,
            COUNT(DISTINCT o.OrderID) AS TotalOrders,
            SUM(od.UnitPrice * od.Quantity * (1 - od.Discount))
                AS TotalSales
        FROM Employees e
        JOIN Orders o
            ON e.EmployeeID = o.EmployeeID
        JOIN [Order Details] od
            ON o.OrderID = od.OrderID
        GROUP BY e.EmployeeID, e.FirstName, e.LastName
        ORDER BY TotalSales DESC
        """
    )


# 7. Sales by Country
def sales_by_country():
    run_report(
        "Sales By Country",
        """
        SELECT
            o.ShipCountry,
            COUNT(DISTINCT o.OrderID) AS TotalOrders,
            SUM(od.UnitPrice * od.Quantity * (1 - od.Discount))
                AS TotalSales
        FROM Orders o
        JOIN [Order Details] od
            ON o.OrderID = od.OrderID
        GROUP BY o.ShipCountry
        ORDER BY TotalSales DESC
        """
    )


# 8. Orders Not Yet Shipped
def pending_orders():
    run_report(
        "Pending Orders",
        """
        SELECT
            OrderID,
            CustomerID,
            OrderDate,
            RequiredDate,
            ShipCountry
        FROM Orders
        WHERE ShippedDate IS NULL
        ORDER BY OrderDate
        """
    )


# 9. Late Shipments
def late_shipments():
    run_report(
        "Late Shipments",
        """
        SELECT
            OrderID,
            CustomerID,
            OrderDate,
            RequiredDate,
            ShippedDate,
            ShipCountry
        FROM Orders
        WHERE ShippedDate > RequiredDate
        ORDER BY ShippedDate
        """
    )


# 10. Low Stock Products
def low_stock_report():
    run_report(
        "Low Stock Products",
        """
        SELECT
            ProductID,
            ProductName,
            UnitsInStock,
            ReorderLevel,
            UnitsOnOrder
        FROM Products
        WHERE UnitsInStock <= ReorderLevel
          AND Discontinued = 0
        ORDER BY UnitsInStock
        """
    )


# 11. Inventory Value
def inventory_value():
    run_report(
        "Inventory Value",
        """
        SELECT
            ProductID,
            ProductName,
            UnitsInStock,
            UnitPrice,
            UnitsInStock * UnitPrice AS StockValue
        FROM Products
        WHERE Discontinued = 0
        ORDER BY StockValue DESC
        """
    )


# 12. Supplier Product Report
def supplier_product_report():
    run_report(
        "Supplier Product Report",
        """
        SELECT
            s.SupplierID,
            s.CompanyName,
            COUNT(p.ProductID) AS TotalProducts,
            SUM(p.UnitsInStock) AS TotalUnitsInStock
        FROM Suppliers s
        LEFT JOIN Products p
            ON s.SupplierID = p.SupplierID
        GROUP BY s.SupplierID, s.CompanyName
        ORDER BY TotalProducts DESC
        """
    )


def reports_menu():
    while True:
        print("\n========== BUSINESS REPORTS ==========")
        print("1. Sales By Year")
        print("2. Sales By Month")
        print("3. Top Selling Products")
        print("4. Sales By Category")
        print("5. Sales By Customer")
        print("6. Sales By Employee")
        print("7. Sales By Country")
        print("8. Pending Orders")
        print("9. Late Shipments")
        print("10. Low Stock Report")
        print("11. Inventory Value")
        print("12. Supplier Product Report")
        print("0. Return to Main Menu")

        choice = input("\nEnter your choice: ").strip()

        reports = {
            "1": sales_by_year,
            "2": sales_by_month,
            "3": top_selling_products,
            "4": sales_by_category,
            "5": sales_by_customer,
            "6": sales_by_employee,
            "7": sales_by_country,
            "8": pending_orders,
            "9": late_shipments,
            "10": low_stock_report,
            "11": inventory_value,
            "12": supplier_product_report
        }

        if choice == "0":
            break

        elif choice in reports:
            reports[choice]()

        else:
            print("Invalid choice. Try again.")