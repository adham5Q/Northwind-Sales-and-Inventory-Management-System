from database import get_connection


def display_all_suppliers():
    conn = get_connection()
    if not conn:
        return

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT SupplierID, CompanyName, ContactName,
                   ContactTitle, City, Country, Phone
            FROM Suppliers
            ORDER BY SupplierID
        """)

        suppliers = cursor.fetchall()

        print("\n========== ALL SUPPLIERS ==========")
        print("Total Suppliers:", len(suppliers))

        for supplier in suppliers:
            print("-" * 60)
            print("Supplier ID:", supplier[0])
            print("Company Name:", supplier[1])
            print("Contact Name:", supplier[2])
            print("Contact Title:", supplier[3])
            print("City:", supplier[4])
            print("Country:", supplier[5])
            print("Phone:", supplier[6])

    except Exception as e:
        print("Error:", e)

    finally:
        conn.close()


def search_supplier():
    keyword = input("Enter supplier name or ID: ").strip()

    conn = get_connection()
    if not conn:
        return

    try:
        cursor = conn.cursor()

        if keyword.isdigit():
            cursor.execute("""
                SELECT SupplierID, CompanyName, ContactName,
                       City, Country, Phone
                FROM Suppliers
                WHERE SupplierID = ?
                   OR CompanyName LIKE ?
                ORDER BY SupplierID
            """, (int(keyword), f"%{keyword}%"))
        else:
            cursor.execute("""
                SELECT SupplierID, CompanyName, ContactName,
                       City, Country, Phone
                FROM Suppliers
                WHERE CompanyName LIKE ?
                   OR ContactName LIKE ?
                ORDER BY SupplierID
            """, (f"%{keyword}%", f"%{keyword}%"))

        suppliers = cursor.fetchall()

        print("\nTotal Suppliers Found:", len(suppliers))

        for s in suppliers:
            print("-" * 50)
            print("ID:", s[0])
            print("Company:", s[1])
            print("Contact:", s[2])
            print("City:", s[3])
            print("Country:", s[4])
            print("Phone:", s[5])

    except Exception as e:
        print("Error:", e)

    finally:
        conn.close()


def supplier_details():
    supplier_id = input("Enter Supplier ID: ").strip()

    if not supplier_id.isdigit():
        print("Invalid Supplier ID.")
        return

    conn = get_connection()
    if not conn:
        return

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT *
            FROM Suppliers
            WHERE SupplierID = ?
        """, (int(supplier_id),))

        supplier = cursor.fetchone()

        if supplier:
            print("\n========== SUPPLIER DETAILS ==========")
            columns = [column[0] for column in cursor.description]

            for name, value in zip(columns, supplier):
                print(f"{name}: {value}")
        else:
            print("Supplier not found.")

    except Exception as e:
        print("Error:", e)

    finally:
        conn.close()


def add_supplier():
    print("\n========== ADD NEW SUPPLIER ==========")

    company = input("Company Name: ").strip()
    contact = input("Contact Name: ").strip()
    title = input("Contact Title: ").strip()
    address = input("Address: ").strip()
    city = input("City: ").strip()
    region = input("Region: ").strip()
    postal = input("Postal Code: ").strip()
    country = input("Country: ").strip()
    phone = input("Phone: ").strip()
    fax = input("Fax: ").strip()

    if not company:
        print("Company Name is required.")
        return

    conn = get_connection()
    if not conn:
        return

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO Suppliers
            (
                CompanyName, ContactName, ContactTitle,
                Address, City, Region, PostalCode,
                Country, Phone, Fax
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            company,
            contact or None,
            title or None,
            address or None,
            city or None,
            region or None,
            postal or None,
            country or None,
            phone or None,
            fax or None
        ))

        conn.commit()
        print("Supplier added successfully!")

    except Exception as e:
        conn.rollback()
        print("Error:", e)

    finally:
        conn.close()


def update_supplier():
    supplier_id = input("Enter Supplier ID to update: ").strip()

    if not supplier_id.isdigit():
        print("Invalid Supplier ID.")
        return

    conn = get_connection()
    if not conn:
        return

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT SupplierID, CompanyName, ContactName,
                   City, Country, Phone
            FROM Suppliers
            WHERE SupplierID = ?
        """, (int(supplier_id),))

        supplier = cursor.fetchone()

        if not supplier:
            print("Supplier not found.")
            return

        print("\nCurrent Supplier Information:")
        print("Company:", supplier[1])
        print("Contact:", supplier[2])
        print("City:", supplier[3])
        print("Country:", supplier[4])
        print("Phone:", supplier[5])

        company = input("New Company Name: ").strip()
        contact = input("New Contact Name: ").strip()
        city = input("New City: ").strip()
        country = input("New Country: ").strip()
        phone = input("New Phone: ").strip()

        cursor.execute("""
            UPDATE Suppliers
            SET CompanyName = ?,
                ContactName = ?,
                City = ?,
                Country = ?,
                Phone = ?
            WHERE SupplierID = ?
        """, (
            company or supplier[1],
            contact or supplier[2],
            city or supplier[3],
            country or supplier[4],
            phone or supplier[5],
            int(supplier_id)
        ))

        conn.commit()
        print("Supplier updated successfully!")

    except Exception as e:
        conn.rollback()
        print("Error:", e)

    finally:
        conn.close()


def delete_supplier():
    supplier_id = input("Enter Supplier ID to delete: ").strip()

    if not supplier_id.isdigit():
        print("Invalid Supplier ID.")
        return

    conn = get_connection()
    if not conn:
        return

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT CompanyName
            FROM Suppliers
            WHERE SupplierID = ?
        """, (int(supplier_id),))

        supplier = cursor.fetchone()

        if not supplier:
            print("Supplier not found.")
            return

        cursor.execute("""
            SELECT COUNT(*)
            FROM Products
            WHERE SupplierID = ?
        """, (int(supplier_id),))

        product_count = cursor.fetchone()[0]

        if product_count > 0:
            print("Cannot delete supplier.")
            print("This supplier is linked to",
                  product_count, "products.")
            return

        confirm = input(
            f"Delete supplier {supplier[0]}? (yes/no): "
        ).strip().lower()

        if confirm == "yes":
            cursor.execute("""
                DELETE FROM Suppliers
                WHERE SupplierID = ?
            """, (int(supplier_id),))

            conn.commit()
            print("Supplier deleted successfully!")
        else:
            print("Delete cancelled.")

    except Exception as e:
        conn.rollback()
        print("Error:", e)

    finally:
        conn.close()


def suppliers_menu():
    while True:
        print("\n========== SUPPLIER MANAGEMENT ==========")
        print("1. Display All Suppliers")
        print("2. Search Supplier")
        print("3. Supplier Details")
        print("4. Add New Supplier")
        print("5. Update Supplier")
        print("6. Delete Supplier")
        print("0. Return to Main Menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            display_all_suppliers()
        elif choice == "2":
            search_supplier()
        elif choice == "3":
            supplier_details()
        elif choice == "4":
            add_supplier()
        elif choice == "5":
            update_supplier()
        elif choice == "6":
            delete_supplier()
        elif choice == "0":
            break
        else:
            print("Invalid choice. Try again.")