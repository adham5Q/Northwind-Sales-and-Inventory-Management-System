USE instnwnd_131;
GO

-- 1. Index for Customer ID in Orders
IF NOT EXISTS (
    SELECT 1
    FROM sys.indexes
    WHERE name = 'IX_Orders_CustomerID'
      AND object_id = OBJECT_ID('dbo.Orders')
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Orders_CustomerID
    ON dbo.Orders(CustomerID);
END;
GO

-- 2. Index for Order Date
IF NOT EXISTS (
    SELECT 1
    FROM sys.indexes
    WHERE name = 'IX_Orders_OrderDate'
      AND object_id = OBJECT_ID('dbo.Orders')
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Orders_OrderDate
    ON dbo.Orders(OrderDate);
END;
GO

-- 3. Index for Product Name
IF NOT EXISTS (
    SELECT 1
    FROM sys.indexes
    WHERE name = 'IX_Products_ProductName'
      AND object_id = OBJECT_ID('dbo.Products')
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Products_ProductName
    ON dbo.Products(ProductName);
END;
GO

-- 4. Index for Supplier ID
IF NOT EXISTS (
    SELECT 1
    FROM sys.indexes
    WHERE name = 'IX_Products_SupplierID'
      AND object_id = OBJECT_ID('dbo.Products')
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Products_SupplierID
    ON dbo.Products(SupplierID);
END;
GO

-- 5. Index for Category ID
IF NOT EXISTS (
    SELECT 1
    FROM sys.indexes
    WHERE name = 'IX_Products_CategoryID'
      AND object_id = OBJECT_ID('dbo.Products')
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Products_CategoryID
    ON dbo.Products(CategoryID);
END;
GO

-- 6. Index for Order Details Product ID
IF NOT EXISTS (
    SELECT 1
    FROM sys.indexes
    WHERE name = 'IX_OrderDetails_ProductID'
      AND object_id = OBJECT_ID('dbo.Order Details')
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_OrderDetails_ProductID
    ON dbo.[Order Details](ProductID);
END;
GO

PRINT 'All Northwind Indexes created successfully!';
GO