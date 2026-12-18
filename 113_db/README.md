# NORTHWIND SALES AND INVENTORY MANAGEMENT SYSTEM

## 1. Project Overview

The Northwind Sales and Inventory Management System
is a console-based application developed using Python
and Microsoft SQL Server.

The system is designed to manage customers, products,
orders, suppliers, inventory, and business reports.

## 2. Technologies Used

- Python
- Microsoft SQL Server
- SQL Server Management Studio (SSMS)
- pyodbc
- SQL

## 3. Database Information

Database Name: instnwnd_131

Main Database Tables:

- Customers
- Products
- Orders
- Order Details
- Suppliers
- Employees
- Categories
- Shippers

## 4. System Modules

### Customer Management

- Display All Customers
- Search Customer
- Add New Customer
- Update Customer
- Delete Customer

### Product Management

- Display All Products
- Search Product
- Product Details
- Add New Product
- Update Product Price
- Restock Product
- Low Stock Products
- Out of Stock Products
- Products by Price Range
- Discontinue Product

### Order Management

- Display All Orders
- Order Details
- Create New Order
- Pending Orders
- Ship Order

### Supplier Management

- Display All Suppliers
- Search Supplier
- Supplier Details
- Add Supplier
- Update Supplier
- Delete Supplier

### Business Reports

- Sales by Year
- Sales by Month
- Top Selling Products
- Sales by Category
- Sales by Customer
- Sales by Employee
- Sales by Country
- Pending Orders
- Late Shipments
- Low Stock Report
- Inventory Value
- Supplier Product Report

## 5. SQL Database Features

The project includes:

- SQL Views
- Stored Procedures
- Database Indexes
- SQL Queries
- Database Relationships

## 6. Project Structure

```text
113_db/
│
├── app.py
├── database.py
├── config.py
├── utils.py
├── customers.py
├── products.py
├── orders.py
├── suppliers.py
├── reports.py
├── README.md
│
└── sql/
    ├── views.sql
    ├── procedures.sql
    └── indexes.sql