# Digital Library Assistant System

A desktop library management application built with Python and Tkinter. It helps library staff register books, manage borrowing and returns, calculate overdue fines, view inventory details, and export reports.

## Features

- Staff login and account setup
- Book registration, search, borrowing, and returns
- Inventory and library summaries
- Excel reports and PDF payment receipts
- Local JSON storage for library and staff records

## Requirements

- Python 3 with Tkinter available

No third-party Python packages are required.

## Installation

1. Clone or download this repository.
2. To run in Visual Studio Code, open the `Source Code` folder, open `main.py`, and click **Run Python File**.
3. Alternatively, open a terminal in the project directory and verify Python is available:

   ```powershell
   python --version
   ```

4. From the terminal, start the application:

   ```powershell
   cd ".\Source Code"
   python main.py
   ```

The application window should open automatically.

## First-Time Login

If `Source Code/library_staff.json` does not exist, the login screen offers staff account creation:

1. Enter a staff name.
2. Enter a password containing at least 8 characters.
3. Select **CREATE STAFF ACCOUNT**.

Select **Show Password** to reveal or mask the password. Passwords are stored as salted PBKDF2-SHA256 hashes, not as plain text. After account creation, the system automatically logs in. On subsequent launches, enter the existing staff name and password and select **LOGIN**.

## Using the System

### Book Registration

Use **Book Registration** to add, update, delete, or view books. Book IDs are generated automatically; currently borrowed books cannot be deleted.

### Search and Borrowing

Use **Search & Borrowing** to search books by ID, title, or author and borrow an available book. Borrowing and expected return dates are generated automatically for the 14-day loan period.

### Book Return

Use **Book Return** to process returns and any cash fine payment, including change calculation and payment confirmation. The late fee is **RM0.50 per overdue day**. After a successful fine payment, a receipt is displayed and can be downloaded as a PDF file.

### Library Inventory

Use **Library Inventory** to filter by **All Books**, **Available**, **Borrowed**, or **Overdue**, or search by exact Book ID. **View Details** shows Book Information, Borrowing Information, and Fine Information; all book details are read-only.

### Summary and Reporting

Use **Summary & Reporting** to view the total number of registered, available, borrowed, and currently overdue books. Browse books by category and return to the list with **Back to Categories**. Excel exports contain three worksheets: **Book Inventory**, **Borrowing and Fines**, and **Library Summary**. Current fines are recalculated for active loans in the export only; the original JSON data and historical borrowing and payment records are not modified.

## Data Files

The application keeps local data beside the source files:

- `Source Code/library_data.json` - registered books, next Book ID, and borrowing, return, fine, and payment records
- `Source Code/library_staff.json` - staff account names, salts, and password hashes; passwords are not stored in plain text

Keep backups of these files, especially `library_data.json`, before moving or reinstalling the application.

## Project Structure

```text
Digital-Library-Assistant-System/
|-- README.md
`-- Source Code/
    |-- main.py
    |-- library_common.py
    |-- book_registration.py
    |-- book_search&borrowing.py
    |-- book_return.py
    |-- library_inventory.py
    |-- library_summary&reporting.py
    |-- library_data.json
    `-- library_staff.json
```

## Troubleshooting

- **The application does not start:** Open a terminal in the `Source Code` folder, run `python main.py`, and check for errors. Confirm that Python and Tkinter are available.
- **Login fails:** Check the staff name and password. If `library_staff.json` exists, use its existing account; setup is available only when the file is absent.
- **The data file cannot be read:** Back up `library_data.json`, confirm it contains valid JSON, and restore a known-good copy.
- **An export fails:** Choose a destination folder that exists and is writable.