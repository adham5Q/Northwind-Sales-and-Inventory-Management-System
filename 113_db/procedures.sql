USE instnwnd_131;
GO

-- 1. Get Customer Orders
CREATE OR ALTER PROCEDURE dbo.sp_GetCustomerOrders
    @CustomerID NCHAR(5)
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        o.OrderID,
        o.OrderDate,
        o.RequiredDate,
        o.ShippedDate,
        o.ShipCountry
    FROM Orders o
    WHERE o.CustomerID = @CustomerID
    ORDER BY o.OrderDate DESC;
END;
GO

-- 2. Get Product Details
CREATE OR ALTER PROCEDURE dbo.sp_GetProductDetails
    @ProductID INT
AS
BEGIN
    SET NOCOUNT ON;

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
        ON p.SupplierID = s.SupplierID
    WHERE p.ProductID = @ProductID;
END;
GO

-- 3. Get Low Stock Products
CREATE OR ALTER PROCEDURE dbo.sp_GetLowStockProducts
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        ProductID,
        ProductName,
        UnitsInStock,
        ReorderLevel,
        UnitsOnOrder
    FROM Products
    WHERE UnitsInStock <= ReorderLevel
      AND Discontinued = 0
    ORDER BY UnitsInStock ASC;
END;
GO

-- 4. Get Sales By Year
CREATE OR ALTER PROCEDURE dbo.sp_GetSalesByYear
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        YEAR(o.OrderDate) AS SalesYear,
        SUM(
            od.UnitPrice * od.Quantity * (1 - od.Discount)
        ) AS TotalSales
    FROM Orders o
    INNER JOIN [Order Details] od
        ON o.OrderID = od.OrderID
    GROUP BY YEAR(o.OrderDate)
    ORDER BY SalesYear;
END;
GO

-- 5. Get Top Selling Products
CREATE OR ALTER PROCEDURE dbo.sp_GetTopSellingProducts
    @TopN INT = 10
AS
BEGIN
    SET NOCOUNT ON;

    IF @TopN <= 0
        SET @TopN = 10;

    SELECT TOP (@TopN)
        p.ProductID,
        p.ProductName,
        SUM(od.Quantity) AS TotalQuantitySold,
        SUM(
            od.UnitPrice * od.Quantity * (1 - od.Discount)
        ) AS TotalSales
    FROM Products p
    INNER JOIN [Order Details] od
        ON p.ProductID = od.ProductID
    GROUP BY p.ProductID, p.ProductName
    ORDER BY TotalQuantitySold DESC;
END;
GO

-- 6. Get Orders By Date Range
CREATE OR ALTER PROCEDURE dbo.sp_GetOrdersByDateRange
    @StartDate DATE,
    @EndDate DATE
AS
BEGIN
    SET NOCOUNT ON;

    IF @StartDate > @EndDate
    BEGIN
        THROW 50001, 'Start date must be before end date.', 1;
    END;

    SELECT
        OrderID,
        CustomerID,
        EmployeeID,
        OrderDate,
        RequiredDate,
        ShippedDate,
        ShipCountry
    FROM Orders
    WHERE OrderDate >= @StartDate
      AND OrderDate < DATEADD(DAY, 1, @EndDate)
    ORDER BY OrderDate;
END;
GO

-- 7. Get Supplier Products
CREATE OR ALTER PROCEDURE dbo.sp_GetSupplierProducts
    @SupplierID INT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        s.SupplierID,
        s.CompanyName,
        p.ProductID,
        p.ProductName,
        p.UnitPrice,
        p.UnitsInStock
    FROM Suppliers s
    LEFT JOIN Products p
        ON s.SupplierID = p.SupplierID
    WHERE s.SupplierID = @SupplierID;
END;
GO

-- 8. Get Order Total
CREATE OR ALTER PROCEDURE dbo.sp_GetOrderTotal
    @OrderID INT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        o.OrderID,
        o.OrderDate,
        c.CompanyName AS CustomerName,
        SUM(
            od.UnitPrice * od.Quantity * (1 - od.Discount)
        ) AS OrderTotal
    FROM Orders o
    INNER JOIN Customers c
        ON o.CustomerID = c.CustomerID
    INNER JOIN [Order Details] od
        ON o.OrderID = od.OrderID
    WHERE o.OrderID = @OrderID
    GROUP BY
        o.OrderID,
        o.OrderDate,
        c.CompanyName;
END;
GO

PRINT 'All Northwind Stored Procedures created successfully!';
GO