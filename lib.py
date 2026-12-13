
import sqlite3

# 1. DATABASE CONNECTION

def connect_db():

    con = sqlite3.connect("library.db")
    con.execute("PRAGMA foreign_keys = ON")

    return con

# 2. CREATE DATABASE TABLES
def create_tables():
    con = connect_db()
    cur = con.cursor()

    # User table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS user (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL COLLATE NOCASE,
        password TEXT NOT NULL,
        role TEXT NOT NULL
    )
    """)
    # Books table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS books (
        book_id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL COLLATE NOCASE,
        author TEXT NOT NULL COLLATE NOCASE,
        category TEXT,
        quantity INTEGER NOT NULL CHECK(quantity >= 0),
        UNIQUE(title, author)
    )
    """)
    # Issued books table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS issued_books (
        issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL CHECK(quantity > 0),
        returned_quantity INTEGER NOT NULL DEFAULT 0,
        status TEXT DEFAULT 'Issued',
        FOREIGN KEY(book_id) REFERENCES books(book_id)
    )
    """)

    # Update an older database if returned_quantity is missing
    cur.execute("PRAGMA table_info(issued_books)")
    columns = cur.fetchall()
    if "returned_quantity" not in [column[1] for column in columns]:
        cur.execute("""
        ALTER TABLE issued_books
        ADD COLUMN returned_quantity INTEGER NOT NULL DEFAULT 0
        """)
        # Old records already marked Returned
        cur.execute("""
        UPDATE issued_books
        SET returned_quantity = quantity
        WHERE status = 'Returned'
        """)

    con.commit()
    con.close()
    print("Database created successfully!")

# 3. FIRST ADMIN REGISTRATION
def create_initial_admin():
    con = connect_db()
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM user")
    count = cur.fetchall()[0][0]
    con.close()
    if count == 0:
        print("\n FIRST ADMIN REGISTRATION ")
        while True:
            username = input("Enter Admin username: ").strip()
            if len(username) < 4:
                print("Username must contain at least 4 characters!")
                continue

            if " " in username:
                print("Username cannot contain spaces!")
                continue

            password = input("Enter Admin password: ")

            if len(password) < 8:
                print("Password must contain at least 8 characters!")
                continue

            confirm_password = input("Confirm password: ")

            if password != confirm_password:
                print("Passwords do not match!")
                continue

            con = connect_db()
            cur = con.cursor()

            try:
                cur.execute("""
                INSERT INTO user (username, password, role)
                VALUES (?, ?, 'Admin')
                """, (username, password))

                con.commit()
                print("\nAdmin account created successfully!")
                break

            except sqlite3.IntegrityError:
                print("Username already exists!")

            finally:
                con.close()

# 4. REGISTER LIBRARIAN
def register_librarian(user):
    if user[2] != "Admin":
        print("Access denied! Only Admin can register Librarians.")
        return

    con = connect_db()
    cur = con.cursor()

    print("\n LIBRARIAN REGISTRATION ")

    username = input("Enter username: ").strip()

    if len(username) < 4:
        print("Username must contain at least 4 characters!")
        con.close()
        return

    if " " in username:
        print("Username cannot contain spaces!")
        con.close()
        return

    password = input("Enter password: ")

    if len(password) < 8:
        print("Password must contain at least 8 characters!")
        con.close()
        return

    confirm_password = input("Confirm password: ")

    if password != confirm_password:
        print("Passwords do not match!")
        con.close()
        return

    try:
        # Role is automatically assigned as Librarian
        cur.execute("""
        INSERT INTO user (username, password, role)
        VALUES (?, ?, 'Librarian')
        """, (username, password))

        con.commit()
        print("\nLibrarian registered successfully!")

    except sqlite3.IntegrityError:
        print("Username already exists!")

    finally:
        con.close()

# 5. LOGIN
def login_user():
    con = connect_db()
    cur = con.cursor()
    print("\n LOGIN ")
    username = input("Enter username: ").strip()
    password = input("Enter password: ")

    cur.execute("""
    SELECT id, username, role
    FROM user
    WHERE username = ? AND password = ?
    """, (username, password))

    users = cur.fetchall()
    user = users[0] if users else None

    con.close()

    if user:

        print("\nLogin successful!")
        print("Welcome:", user[1])
        print("Role:", user[2])

        return user

    else:
        print("\nInvalid username or password!")
        return None

# 6. VALIDATION FUNCTIONS
def validate_author():
    while True:
        author = input("Enter author name: ").strip()

        if author == "":
            print("Author name cannot be empty!")
        elif not all(char.isalpha() or char in " '-" for char in author):
            print("Author name can contain only alphabets, spaces, apostrophes and hyphens!")
        elif not any(char.isalpha() for char in author):
            print("Author name must contain alphabets!")
        else:
            return author


def select_category():
    categories = [
        "Romance", "Romcom", "Programming", "Action",
        "Thriller", "Comedy", "Science Fiction", "Fantasy",
        "Horror", "Biography", "History", "Education"
    ]

    print("\n BOOK CATEGORIES ")
    for index, category in enumerate(categories, start=1):
        print(index, ".", category)

    while True:
        choice = input("Select category number: ").strip()
        if choice.isdecimal():
            choice = int(choice)
            if 1 <= choice <= len(categories):
                return categories[choice - 1]
        print("Invalid choice! Please select a valid category number.")


def validate_quantity():
    while True:
        quantity = input("Enter quantity: ").strip()
        if quantity.isdecimal():
            return int(quantity)
        print("Invalid quantity! Enter whole-number digits only.")

# 7. ADD BOOK
def add_book(user):
    if user[2] != "Librarian":
        print("Access denied! Only Librarians can add books.")
        return

    con = connect_db()
    cur = con.cursor()

    print("\n ADD BOOK ")

    title = input("Enter book title: ").strip()
    if title == "":
        print("Book title cannot be empty!")
        con.close()
        return

    author = validate_author()
    category = select_category()
    print("\n BOOK QUANTITY ")
    quantity = validate_quantity()

    try:
        cur.execute("""
        INSERT INTO books (title, author, category, quantity)
        VALUES (?, ?, ?, ?)
        """, (title, author, category, quantity))

        con.commit()
        print("\nBook added successfully!")

    except sqlite3.IntegrityError:
        print("\nThis book is already present in the database!")

    finally:
        con.close()

# 8. VIEW BOOKS
def view_books(user):
    if user[2] != "Librarian":
        print("Access denied!")
        return

    con = connect_db()
    cur = con.cursor()
    cur.execute("SELECT * FROM books ORDER BY book_id")
    books = cur.fetchall()

    print("\n BOOK DETAILS ")

    if len(books) == 0:
        print("No books found!")

    else:
        for book in books:

            print("--------------------------------")
            print("Book ID:", book[0])
            print("Title:", book[1])
            print("Author:", book[2])
            print("Category:", book[3])
            print("Total Quantity:", book[4])

            cur.execute("""
            SELECT COALESCE(SUM(quantity - returned_quantity), 0)
            FROM issued_books
            WHERE book_id = ?
            """, (book[0],))

            issued = cur.fetchall()[0][0]

            print("Issued Quantity:", issued)
            print("Available Quantity:", book[4] - issued)

    con.close()

def validate_title():
    while True:
        title = input("Enter book title: ").strip()
        if title == "":
            print("Book title cannot be empty!")
        else:
            return title

# 9. UPDATE BOOK
def update_book(user):
    if user[2] != "Librarian":
        print("Access denied!")
        return

    con = connect_db()
    cur = con.cursor()
    print("\n UPDATE BOOK ")

    book_id_text = input("Enter Book ID: ").strip()
    if not book_id_text.isdecimal() or int(book_id_text) <= 0:
        print("Enter a valid positive Book ID!")
        con.close()
        return

    book_id = int(book_id_text)
    cur.execute("SELECT * FROM books WHERE book_id = ?", (book_id,))
    books = cur.fetchall()
    book = books[0] if books else None

    if book is None:
        print("Book ID not found!")
        con.close()
        return

    # Display existing details
    print("\n EXISTING BOOK DETAILS ")
    print("Book ID:", book[0])
    print("Title:", book[1])
    print("Author:", book[2])
    print("Category:", book[3])
    print("Quantity:", book[4])
  
    print("\n UPDATE TITLE ")
    new_title = validate_title()

    print("\n UPDATE AUTHOR ")
    new_author = validate_author()

    print("\n UPDATE QUANTITY ")
    new_quantity = validate_quantity()

    print("\n UPDATE CATEGORY ")
    new_category = select_category()    
    cur.execute("""
    SELECT book_id FROM books
    WHERE title = ? AND author = ? AND book_id != ?
    """, (new_title, new_author, book_id))

    duplicate_books = cur.fetchall()

    if duplicate_books:
        print("\nThis book is already present in the database!")
        con.close()
        return
    # Check issued quantity
    cur.execute("""
    SELECT COALESCE(SUM(quantity - returned_quantity), 0)
    FROM issued_books
    WHERE book_id = ?
    """, (book_id,))

    issued_quantity = cur.fetchall()[0][0]
    if new_quantity < issued_quantity:
        print("Quantity cannot be less than issued copies!")
        con.close()
        return

    try:
        cur.execute("""
        UPDATE books
        SET title = ?, author = ?, quantity = ?, category = ?
        WHERE book_id = ?
        """, (new_title, new_author, new_quantity, new_category, book_id))

        con.commit()
        print("\nBook updated successfully!")
        # Display updated details
        cur.execute("SELECT * FROM books WHERE book_id = ?", (book_id,))
        updated_books = cur.fetchall()
        updated_book = updated_books[0]

        print("\n UPDATED BOOK DETAILS ")
        print("Book ID:", updated_book[0])
        print("Title:", updated_book[1])
        print("Author:", updated_book[2])
        print("Category:", updated_book[3])
        print("Quantity:", updated_book[4])

    except sqlite3.IntegrityError:
        print("This book is already present in the database!")

    finally:
        con.close()

# 10. DELETE BOOK
def delete_book(user):
    if user[2] != "Librarian":
        print("Access denied!")
        return

    con = connect_db()
    cur = con.cursor()

    print("\n DELETE BOOK ")

    print("1. Delete using Book ID")
    print("2. Delete using Book Name")
    print("3. Delete using Author Name")

    choice = input("Enter your choice: ")

    books = []

    if choice == "1":

        try:
            book_id = int(input("Enter Book ID: "))
            if book_id <= 0:
                print("Invalid Book ID!")
                con.close()
                return
        except ValueError:
            print("Enter a valid Book ID!")
            con.close()
            return

        cur.execute("""
        SELECT * FROM books
        WHERE book_id = ?
        """, (book_id,))
        books = cur.fetchall()

    elif choice == "2":
        title = input("Enter book name: ").strip()
        if title == "":
            print("Book name cannot be empty!")
            con.close()
            return

        cur.execute("""
        SELECT * FROM books
        WHERE title = ?
        """, (title,))

        books = cur.fetchall()

    elif choice == "3":
        author = input("Enter author name: ").strip()
        if author == "":
            print("Author name cannot be empty!")
            con.close()
            return

        cur.execute("""
        SELECT * FROM books
        WHERE author = ?
        """, (author,))

        books = cur.fetchall()
    else:
        print("Invalid choice!")
        con.close()
        return

    if len(books) == 0:
        print("Book not found!")
        con.close()
        return


    print("\n MATCHING BOOKS ")

    for book in books:

        print("--------------------------------")
        print("Book ID:", book[0])
        print("Title:", book[1])
        print("Author:", book[2])
        print("Category:", book[3])
        print("Quantity:", book[4])


    if len(books) > 1:

        try:
            selected_id = int(input("\nEnter Book ID to delete: "))

        except ValueError:
            print("Enter a valid Book ID!")
            con.close()
            return

        selected_book = None

        for book in books:
            if book[0] == selected_id:
                selected_book = book
                break

        if selected_book is None:
            print("Invalid Book ID!")
            con.close()
            return

        book = selected_book

    else:
        book = books[0]
    
    cur.execute("""
    SELECT COUNT(*)
    FROM issued_books
    WHERE book_id = ?
    """, (book[0],))

    issue_count = cur.fetchall()[0][0]

    if issue_count > 0:
        print("\nCannot delete! This book has issue history.")
        con.close()
        return

    confirm = input("\nAre you sure you want to delete this book? (yes/no): ").strip().lower()

    if confirm == "yes":
        cur.execute("""
        DELETE FROM books
        WHERE book_id = ?
        """, (book[0],))

        con.commit()
        print("\nBook deleted successfully!")

    elif confirm == "no":
        print("\nBook deletion cancelled!")

    else:
        print("\nEnter yes or no!")

    con.close()

# 11. ISSUE BOOK
def issue_book(user):
    if user[2] != "Librarian":
        print("Access denied!")
        return

    con = connect_db()
    cur = con.cursor()

    print("\n ISSUE BOOK ")

    try:
        book_id = int(input("Enter Book ID: "))
        if book_id <= 0:
            print("Invalid Book ID!")
            con.close()
            return
    except ValueError:
        print("Enter a valid Book ID!")
        con.close()
        return

    # Check book exists
    cur.execute("""
    SELECT * FROM books
    WHERE book_id = ?
    """, (book_id,))

    books = cur.fetchall()
    book = books[0] if books else None

    if book is None:
        print("Book not found!")
        con.close()
        return

    cur.execute("""
    SELECT COALESCE(SUM(quantity - returned_quantity), 0)
    FROM issued_books
    WHERE book_id = ?
    """, (book_id,))
    issued_quantity = cur.fetchall()[0][0]
    available_quantity = book[4] - issued_quantity
    print("\nBook Name:", book[1])
    print("Author:", book[2])
    print("Total Quantity:", book[4])
    print("Issued Quantity:", issued_quantity)
    print("Available Quantity:", available_quantity)

    if available_quantity <= 0:
        print("\nNo books available!")
        con.close()
        return

    try:
        quantity = int(input("\nEnter quantity to issue: "))
        if quantity <= 0:
            print("Quantity must be greater than zero!")
            con.close()
            return

    except ValueError:
        print("Enter a valid quantity!")
        con.close()
        return

    if quantity > available_quantity:
        print("Not enough books available!")
        con.close()
        return
    # Insert issue record
    cur.execute("""
    INSERT INTO issued_books (book_id, quantity)
    VALUES (?, ?)
    """, (book_id, quantity))

    con.commit()

    issue_id = cur.lastrowid
    print("\nBook issued successfully!")
    print("Issue ID:", issue_id)
    print("Book Name:", book[1])
    print("Issued Quantity:", quantity)
    print("Remaining Quantity:", available_quantity - quantity)

    con.close()

# 12. RETURN BOOK
def return_book(user):
    if user[2] != "Librarian":
        print("Access denied!")
        return

    con = connect_db()
    cur = con.cursor()

    print("\n RETURN BOOK ")

    try:
        issue_id = int(input("Enter Issue ID: "))
        if issue_id <= 0:
            print("Invalid Issue ID!")
            con.close()
            return

    except ValueError:
        print("Enter a valid Issue ID!")
        con.close()
        return

    # Get issue details
    cur.execute("""
    SELECT
        issued_books.issue_id,
        issued_books.book_id,
        issued_books.quantity,
        issued_books.returned_quantity,
        books.title,
        books.author
    FROM issued_books
    JOIN books
    ON issued_books.book_id = books.book_id
    WHERE issued_books.issue_id = ?
    """, (issue_id,))

    issues = cur.fetchall()
    issue = issues[0] if issues else None

    if issue is None:
        print("Issue ID not found!")
        con.close()
        return

    print("\n ISSUE DETAILS ")

    print("Issue ID:", issue[0])
    print("Book Name:", issue[4])
    print("Author:", issue[5])
    print("Issued Quantity:", issue[2])
    print("Already Returned:", issue[3])

    remaining = issue[2] - issue[3]
    print("Pending Return Quantity:", remaining)

    if remaining == 0:
        print("\nAll copies have already been returned!")
        con.close()
        return

    try:
        return_quantity = int(input("\nEnter return quantity: "))
        if return_quantity <= 0:
            print("Return quantity must be greater than zero!")
            con.close()
            return

    except ValueError:
        print("Enter a valid quantity!")
        con.close()
        return

    if return_quantity > remaining:
        print("Return quantity cannot exceed pending quantity!")
        con.close()
        return
    # Calculate total returned
    total_returned = issue[3] + return_quantity

    if total_returned == issue[2]:
        status = "Returned"
    else:
        status = "Issued"
    cur.execute("""
    UPDATE issued_books
    SET returned_quantity = ?,
        status = ?
    WHERE issue_id = ?
    """, (total_returned, status, issue_id))

    con.commit()
    print("\nBook returned successfully!")
    print("Returned Quantity:", return_quantity)
    print("Total Returned:", total_returned)
    print("Pending Quantity:", issue[2] - total_returned)
    print("Status:", status)

    con.close()

# 13. VIEW ISSUED BOOKS
def view_issued_books(user):
    if user[2] != "Librarian":
        print("Access denied!")
        return

    con = connect_db()
    cur = con.cursor()
    cur.execute("""
    SELECT
        issued_books.issue_id,
        books.title,
        books.author,
        issued_books.quantity,
        issued_books.returned_quantity,
        issued_books.quantity - issued_books.returned_quantity,
        issued_books.status
    FROM issued_books
    JOIN books
    ON issued_books.book_id = books.book_id
    ORDER BY issued_books.issue_id
    """)

    records = cur.fetchall()
    print("\n ISSUED BOOK DETAILS ")

    if len(records) == 0:
        print("No issued books found!")

    else:
        for record in records:

            print("--------------------------------")
            print("Issue ID:", record[0])
            print("Book Name:", record[1])
            print("Author:", record[2])
            print("Issued Quantity:", record[3])
            print("Returned Quantity:", record[4])
            print("Pending Quantity:", record[5])
            print("Status:", record[6])

    con.close()

# 14. ADMIN MENU
def admin_menu(user):
    if user[2] != "Admin":
        print("Access denied!")
        return
    while True:
        print("\n ADMIN MENU ")
        print("Welcome:", user[1])
        print("Role:", user[2])

        print("\n1. Register Librarian")
        print("2. Logout")
        choice = input("Enter your choice: ")

        if choice == "1":
            register_librarian(user)

        elif choice == "2":
            print("\nAdmin logged out!")
            break

        else:
         print("Invalid choice!")

# 15. LIBRARIAN MENU
def librarian_menu(user):
    if user[2] != "Librarian":
        print("Access denied!")
        return

    while True:

        print("\n LIBRARIAN MENU ")
        print("Welcome:", user[1])
        print("Role:", user[2])

        print("\n1. Add Book")
        print("2. View Books")
        print("3. Update Book")
        print("4. Delete Book")
        print("5. Issue Book")
        print("6. Return Book")
        print("7. View Issued Books")
        print("8. Logout")
        choice = input("Enter your choice: ")

        if choice == "1":
            add_book(user)

        elif choice == "2":
            view_books(user)

        elif choice == "3":
            update_book(user)

        elif choice == "4":
            delete_book(user)

        elif choice == "5":
            issue_book(user)

        elif choice == "6":
            return_book(user)

        elif choice == "7":
            view_issued_books(user)

        elif choice == "8":
            print("\nLibrarian logged out!")
            break
        else:
            print("Invalid choice!")

# 16. MAIN PROGRAM
create_tables()
create_initial_admin()
while True:
    print("\n LIBRARY MANAGEMENT SYSTEM ")
    print("1. Login")
    print("2. Exit")
    choice = input("Enter your choice: ")

    if choice == "1":
        user = login_user()
        if user:
            if user[2] == "Admin":
                admin_menu(user)
            elif user[2] == "Librarian":
                librarian_menu(user)
            else:
                print("Invalid user role!")

    elif choice == "2":
        print("\nThank you for using Library Management System!")
        break
    else:
        print("Invalid choice! Try again.")
