# Digital Library Assistant System

A desktop library management application built with Python and Tkinter. It helps library staff register books, manage borrowing and returns, calculate overdue fines, view inventory details, and export reports.

## Features

- Staff account setup and login
- Add, update, delete, search, and view book records
- Search books by ID, title, or author
- Borrow available books with a 14-day loan period
- Record borrowers and expected return dates
- Process overdue returns and cash fine payments
- View available, borrowed, and overdue inventory
- View book, borrowing, fine, and payment details
- Browse library totals and category counts
- Export inventory, borrowing history, and summary reports as `.xlsx` files
- Store books and borrowing records locally in JSON files

## Requirements

- Windows 10 or later
- Python 3.10 or later
- Tkinter, included with the standard Python installation on Windows

No third-party Python packages are required.

## Installation

1. Clone or download this repository.
2. Open a terminal in the project directory.
3. Verify Python is available:

   ```powershell
   python --version
   ```

4. Start the application:

   ```powershell
   cd ".\Source code"
   python main.py
   ```

The application window should open automatically.

## First-Time Login

On the first launch:

1. Enter a staff name.
2. Enter a password containing at least 8 characters.
3. Select **CREATE STAFF ACCOUNT**.

The staff account is saved with a salted PBKDF2-SHA256 password hash in `library_staff.json`. On later launches, enter the same staff name and password to log in.

## Using the System

### Book Registration

Use **Book Registration** to add a new book, update book information, delete a record, or view all registered books. The system creates the next book ID automatically.

### Search and Borrowing

Use **Search & Borrowing** to find a book by ID, title, or author. Available books can be borrowed by entering a borrower name. Each loan is due after 14 days.

### Book Return

Use **Book Return** to process a return. The system calculates overdue time from the due date. If a fine is due, staff enter the cash received, calculate the change, confirm receipt, and complete the return.

The late fee is **RM0.50 per overdue day**.

### Library Inventory

Use **Library Inventory** to filter books by availability or overdue status, search by exact book ID, and view selected book details.

### Summary and Reporting

Use **Summary & Reporting** to view totals for registered, available, borrowed, and overdue books. Browse books by category or export a complete Excel workbook to a location of your choice.

## Data Files

The application keeps local data beside the source files:

- `Source code/library_data.json` - books and borrowing/payment records
- `Source code/library_staff.json` - staff account credentials

Keep backups of these files, especially `library_data.json`, before moving or reinstalling the application.

## Project Structure

```text
Digital-Library-Assistant-System/
|-- README.md
|-- Source code/
|   |-- main.py
|   |-- library_common.py
|   |-- book_registration.py
|   |-- book_search&borrowing.py
|   |-- book_return.py
|   |-- library_inventory.py
|   |-- library_summary&reporting.py
|   |-- library_data.json
|   `-- library_staff.json
`-- v2/
    `-- __pycache__/
```

The `v2` directory contains cached Python bytecode and is not required to run the application.

## Troubleshooting

- **The window does not open:** Run `python main.py` from the `Source code` directory and check the terminal for errors.
- **Tkinter is missing:** Reinstall or repair Python and enable the Tcl/Tk component.
- **The data file cannot be read:** Back up `library_data.json`, confirm it contains valid JSON, and restore a known-good copy.
- **Excel export fails:** Check that the destination folder exists and is writable.