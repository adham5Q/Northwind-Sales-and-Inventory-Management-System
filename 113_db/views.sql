USE instnwnd_131;
GO

-- 1. Customer Orders View
CREATE OR ALTER VIEW vw_CustomerOrders
AS
SELECT
    c.CustomerID,
    c.CompanyName,
    o.OrderID,
    o.OrderDate,
    o.ShippedDate,
    o.ShipCountry
FROM Customers c
INNER JOIN Orders o
    ON c.CustomerID = o.CustomerID;
GO

-- 2. Product Details View
CREATE OR ALTER VIEW vw_ProductDetails
AS
SELECT
    p.ProductID,
    p.ProductName,
    c.CategoryName,
    s.CompanyName AS SupplierName,
    p.UnitPrice,
    p.UnitsInStock,
    p.UnitsOnOrder,
    p.ReorderLevel,
    p.Discontinued
FROM Products p
LEFT JOIN Categories c
    ON p.CategoryID = c.CategoryID
LEFT JOIN Suppliers s
    ON p.SupplierID = s.SupplierID;
GO

-- 3. Sales Details View
CREATE OR ALTER VIEW vw_SalesDetails
AS
SELECT
    o.OrderID,
    o.OrderDate,
    c.CompanyName AS CustomerName,
    p.ProductName,
    od.UnitPrice,
    od.Quantity,
    od.Discount,
    (od.UnitPrice * od.Quantity * (1 - od.Discount))
        AS TotalAmount
FROM Orders o
INNER JOIN Customers c
    ON o.CustomerID = c.CustomerID
INNER JOIN [Order Details] od
    ON o.OrderID = od.OrderID
INNER JOIN Products p
    ON od.ProductID = p.ProductID;
GO

-- 4. Low Stock View
CREATE OR ALTER VIEW vw_LowStockProducts
AS
SELECT
    ProductID,
    ProductName,
    UnitsInStock,
    ReorderLevel,
    UnitsOnOrder
FROM Products
WHERE UnitsInStock <= ReorderLevel
  AND Discontinued = 0;
GO

-- 5. Supplier Products View
CREATE OR ALTER VIEW vw_SupplierProducts
AS
SELECT
    s.SupplierID,
    s.CompanyName,
    p.ProductID,
    p.ProductName,
    p.UnitPrice,
    p.UnitsInStock
FROM Suppliers s
LEFT JOIN Products p
    ON s.SupplierID = p.SupplierID;
GO

-- 6. Employee Sales View
CREATE OR ALTER VIEW vw_EmployeeSales
AS
SELECT
    e.EmployeeID,
    e.FirstName,
    e.LastName,
    COUNT(DISTINCT o.OrderID) AS TotalOrders,
    SUM(
        od.UnitPrice * od.Quantity * (1 - od.Discount)
    ) AS TotalSales
FROM Employees e
INNER JOIN Orders o
    ON e.EmployeeID = o.EmployeeID
INNER JOIN [Order Details] od
    ON o.OrderID = od.OrderID
GROUP BY
    e.EmployeeID,
    e.FirstName,
    e.LastName;
GO

-- 7. Pending Orders View
CREATE OR ALTER VIEW vw_PendingOrders
AS
SELECT
    OrderID,
    CustomerID,
    OrderDate,
    RequiredDate,
    ShipCountry
FROM Orders
WHERE ShippedDate IS NULL;
GO

PRINT 'All Northwind Views created successfully!';
GO