 Library Management System

1. Project Overview

The Library Management System is a Python-based application developed using SQLite database integration. It helps manage library operations such as book management, issuing books, returning books, and maintaining book records.

The application provides two types of user roles: Admin and Librarian. Each role has specific permissions to ensure proper access control.

2 Technologies Used

Programming Language: Python
*Database: SQLite
Database Connectivity: Python sqlite3 module
Version Control: Git and GitHub

3 Project Requirements
Software Requirements
Python 3.x
Visual Studio Code (or any Python-supported IDE)
SQLite database

Functional Requirements
Admin registration and login.
Librarian registration by Admin.
Secure role-based access control.
Add, view, update and delete books.
Issue books to library users.
Return issued books.
View issued book records.
Maintain book availability and quantity.

4 User Roles and Functionalities

 Admin
 Register Librarians.
 Login and logout.
 Access the Admin menu.

 Librarian
 Login and logout.
 Add new books.
 View available books.
 Update book details.
 Delete books.
 Issue books.
 Return books.
 View issued book records.

5 Database Schema

The application uses an SQLite database named library.db with three tables.

 1. User Table

Stores Admin and Librarian account details.

 Column - Description 

 id - Primary key 
 username - Unique username 
 password - User password 
 role - Admin or Librarian 

2. Books Table

Stores library book information.

Column - Description 

book_id - Primary key 
title - Book title 
author - Author name 
category - Book category 
quantity - Total number of copies 

 3. Issued Books Table
Maintains book issue and return records.

Column  Description 
issue_id - Primary key 
book_id - Foreign key referencing books 
quantity - Number of copies issued 
returned_quantity - Number of copies returned 
status  Issued or Returned 

 6. Key Features

 Role-based authentication for Admin and Librarian.
 Input validation for usernames, passwords and quantities.
 Prevention of duplicate book entries.
 Automatic calculation of issued and available book quantities.
 Partial book return functionality.
 Prevention of deleting books with issue history.
 SQLite foreign key constraints.
 Automatic database table creation.
 Database migration support for the returned_quantity column.

## 7. How to Run the Project

Follow these steps to execute the application.

Step 1: Install Python
Install Python 3.x on your computer.

Step 2: Download the Project
Clone the GitHub repository:
git clone https://github.com/ashwinpc/entriassignments4.git

Step 3: Open the Project Folder
cd entriassignments4

Step 4: Run the Python Application
python lib.py

Step 5: Initial Admin Registration
On the first execution, the application automatically creates the required database tables.
If no user exists, it prompts for initial Admin registration.
Create an Admin username and password.

Step 6: Login
Login using the registered Admin credentials.
The Admin can register Librarians.
Librarians can log in using their registered credentials and access the library management features.



9. Screenshots

Screenshots of the application can be added here to demonstrate its functionality.
Login Screen
Admin Menu
Librarian Menu
Add and View Books
Update and Delete Books
Issue and Return Books
View Issued Books

10 GitHub Repository

Project Repository:

https://github.com/ashwinpc/entriassignments4

11 Conclusion

The Library Management System provides a simple and efficient way to manage library operations using Python and SQLite. It demonstrates database connectivity, CRUD operations, role-based access control, input validation and transaction management.

