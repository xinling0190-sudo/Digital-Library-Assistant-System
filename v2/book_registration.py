"""Book Registration module integrated with the shared Digital Library application.

This module keeps the layout and operations from the supplied standalone program,
but uses LibraryBase's shared JSON data so borrowing, returns, inventory and
reporting all see the same book records.

    developed by: Foo Hui Qi
"""

# Import the shared functions, classes and settings from library_common.
from library_common import *


# Create the Book Registration module.
class BookRegistrationModule:
    """Book registration interface and Add,Update,Delete,View All operations."""

    # Display the Book Registration page.
    def show_registration(self):
        """Display the Book Registration form and the shared book records."""

        # Create the page title and description.
        self.new_page(
            "BOOK REGISTRATION",
            "Register and manage books in the library."
        )

        # ---------- BOOK INFORMATION ----------
        # Create an outside frame as the border of the form.
        input_border = tk.Frame(
            self.content, bg=BORDER, padx=1, pady=1
        )
        input_border.pack(fill="x", pady=(0, 8))

        # Create an inside frame to hold the book information.
        input_frame = tk.Frame(
            input_border, bg=WHITE, padx=18, pady=10
        )
        input_frame.pack(fill="x")

        # Display the BOOK INFORMATION heading at the top of the form.
        self.label(input_frame, "BOOK INFORMATION", 11, True).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 7)
        )

        # Create an empty dictionary to store all input boxes.
        self.book_entries = {}

        # Store the field names and their keys in a list.
        fields = [
            ("Book ID:", "id"),
            ("Book Title:", "title"),
            ("Author:", "author"),
            ("Category:", "category"),
        ]

        # Use a loop to go each field and create its input section
        for row, (field_label, key) in enumerate(fields, start=1):

            # Display the name of each field.
            self.label(input_frame, field_label, 9, True).grid(
                row=row, column=0, sticky="w", pady=5
            )

            # Create an input box for the user to enter book information.
            entry = tk.Entry(
                input_frame,
                font=("Arial", 10),
                relief="solid",
                bd=1
            )

            # Set the position and spacing of the input box.
            entry.grid(
                row=row, column=1, sticky="ew",
                padx=(15, 5), pady=5, ipady=5
            )

            # Check whether the current field is Book ID.
            if key == "id":

                # Create a variable to store the automatic Book ID.
                self.book_id_var = tk.StringVar()

                # Make Book ID read only so users cannot change it manually.
                entry.configure(
                    textvariable=self.book_id_var,
                    state="readonly",
                    readonlybackground=BLUE_LIGHT
                )

            # Store each input box in the dictionary.
            self.book_entries[key] = entry

        # Allow the second column to expand when the window is resized.
        input_frame.grid_columnconfigure(1, weight=1)

        # ---------- STATUS MESSAGE ----------
        # Create a border for the status message.
        status_border = tk.Frame(self.content, bg=BORDER, padx=1, pady=1)
        status_border.pack(fill="x", pady=(0, 7))

        # Create a label to show messages to the user.
        self.registration_status = tk.Label(
            status_border,
            text="Enter book information below.",
            bg=BLUE_LIGHT,
            fg=NAVY,
            font=("Arial", 9),
            anchor="w",
            padx=12
        )

        # Display the status message across the frame.
        self.registration_status.pack(fill="x", ipady=6)

        # ---------- BUTTONS ----------
        # Create a frame to place all buttons.
        actions = tk.Frame(self.content, bg=BACKGROUND)
        actions.pack(fill="x", pady=(0, 7))

        # Store each button name and its function in a list.
        commands = [
            ("Add", self.add_book),
            ("Update", self.update_book),
            ("Delete", self.delete_book),
            ("View All", self.update_registration_table),
            ("Clear", self.clear_registration),
        ]

        # Use a loop to create all button.
        for index, (text, command) in enumerate(commands):

            # Create each button and connect it to its function.
            self.button(actions, text, command).grid(
                row=0,
                column=index,
                sticky="ew",
                padx=5,
                pady=3
            )

        # Give all button column equal space.
        for column in range(len(commands)):
            actions.grid_columnconfigure(column, weight=1)


        # ---------- BOOK RECORDS TABLE ----------
        # Create the outside border of the records table.
        records_border = tk.Frame(self.content, bg=BORDER, padx=1, pady=1)
        records_border.pack(fill="both", expand=True, pady=(0, 5))

        # Create an inside frame to hold the table.
        records_frame = tk.Frame(
            records_border, bg=WHITE, padx=10, pady=8
        )
        records_frame.pack(fill="both", expand=True)

        # Display the BOOK RECORDS heading.
        self.label(records_frame, "BOOK RECORDS", 11, True).pack(
            anchor="w", pady=(0, 7)
        )

        # ---------- SEARCH BOOK ID ----------
        # Create a frame to hold the Book ID search box and button.
        search_frame = tk.Frame(records_frame, bg=WHITE)
        search_frame.pack(fill="x", pady=(0, 8))

        # Display a label to tell users to search by Book ID.
        self.label(search_frame, "Search Book ID:", 9, True).pack(
            side="left", padx=(0, 8)
       )
        
        # Create a variable to store the Book ID search keyword.
        self.search_id_var = tk.StringVar()

        # Create an input box for entering Book ID.
        self.search_id_entry = tk.Entry(
            search_frame,
            textvariable=self.search_id_var,
            font=("Arial", 10),
            relief="solid",
            bd=1
        )
        self.search_id_entry.pack(
            side="left", fill="x", expand=True, ipady=5, padx=(0, 8)
        )

        # Create a Search button and connect it to the search function.
        self.button(
            search_frame,
            "Search",
            self.search_book_id
        ).pack(side="left")

        # Create a table to display all book information.
        self.reg_tree = self.table(
            records_frame,
            ("ID", "Title", "Author", "Category", "Status", "Borrower"),
            widths=(75, 170, 120, 105, 85, 100)
        )

        # Set the background colour for even-numbered rows.
        self.reg_tree.tag_configure("evenrow", background=WHITE)

        # Set the background colour for odd-numbered rows.
        self.reg_tree.tag_configure("oddrow", background="#EDF4FB")

        # Allow users to select a book from the table.
        self.reg_tree.bind(
            "<<TreeviewSelect>>", self.select_registration
        )

        # Display all existing book records when the page opens.
        self.update_registration_table()

        # Display the next automatic Book ID.
        self.book_id_var.set(
            f'M{self.data["next_book_number"]:02d}'
        )

    # ---------- UPDATE REGISTRATION TABLE ----------
    # Refresh the table and display the latest book records.
    def update_registration_table(self, rows=None):
        """Refresh the table using all shared book records or supplied search rows."""

        # Get all  records, or use the given rows
        books = self.data["books"] if rows is None else rows

        # Remove all old records from the table.
        for item in self.reg_tree.get_children():
            self.reg_tree.delete(item)

        # Get the book information and display each record.
        for index, row in enumerate(self.book_rows(books)):

            # Use different colours for even and odd rows.
            tag = "evenrow" if index % 2 == 0 else "oddrow"

            # Insert the book information into the table.
            self.reg_tree.insert(
                "", "end", values=row, tags=(tag,)
            )

        # Show this message when all book records are displayed.
        if rows is None:
            self.registration_status.config(
                text="All book records displayed."
            )

        # Check whether no book is currently selected.
        if not self.reg_tree.selection():

            # Display the next available automatic Book ID.
            self.book_id_var.set(
                f'M{self.data["next_book_number"]:02d}'
            )

        # Update the table display immediately.
        self.reg_tree.update_idletasks()

    # ---------- CLEAR REGISTRATION ----------
    # Clear all book information from the input fields.
    def clear_registration(self):
        """Clear the text fields and reset the automatic Book ID."""

        # Clear the title, author and category input field.
        for key in ("title", "author", "category"):
            self.book_entries[key].delete(0, tk.END)

        # Remove the current selection from the table.
        self.reg_tree.selection_remove(self.reg_tree.selection())

        # Reset Book ID to the next number.
        self.book_id_var.set(
            f'M{self.data["next_book_number"]:02d}'
        )

        # Show a message to inform the user that the fields are cleared.
        self.registration_status.config(
            text="Input fields cleared."
        )

    # ---------- SELECT REGISTRATION ----------
    # Display the selected book information in the input field.
    def select_registration(self, event=None):
        """Copy the selected table row into the form fields."""

        # Get the selected row from the table.
        selected = self.reg_tree.selection()

        # Stop the function if no row is selected.
        if not selected:
            return

        # Get all values from the selected row.
        values = self.reg_tree.item(selected[0], "values")

        # Display the selected book ID.
        self.book_id_var.set(values[0])

        # Copy the title, author and category into the input boxes.
        for key, value in zip(
            ("title", "author", "category"), values[1:4]
        ):

            # Get the input box for the current field.
            entry = self.book_entries[key]

            # Remove the old information.
            entry.delete(0, tk.END)

            # Insert the selected book information.
            entry.insert(0, value)

        # Display the selected book ID in the status message.
        self.registration_status.config(
            text=f"Book {values[0]} selected."
        )

    # ---------- GET REGISTRATION DETAILS ----------
    # Get and check the information entered by the user.
    def get_registration_details(self):
        """Validate and return the entered title, author and category."""

        # Get the input values and remove unnecessary spaces.
        values = {
            key: self.book_entries[key].get().strip()
            for key in ("title", "author", "category")
        }

        # Check whether any required field is empty.
        if not all(values.values()):

            # Display an error message on the page.
            self.registration_status.config(
                text="Please fill in all fields."
            )

            # Show a warning message box.
            messagebox.showwarning(
                "Missing Details",
                "Please enter Book Title, Author and Category."
            )

            # Stop the function because some information is missing.
            return None

        # Check whether the user entered the | character.
        if any("|" in value for value in values.values()):

            # Display an error message on the page.
            self.registration_status.config(
                text="Please do not enter the | character."
            )

            # Show a warning message box.
            messagebox.showwarning(
                "Invalid Character",
                "The | character is not allowed in book details."
            )

            # Stop the function because the character is not allowed.
            return None

        # Return the valid book information.
        return values

  
    # ------------- ADD BOOK --------------
    # Add a new book to the library.
    def add_book(self):
        """Add a new book to the shared JSON data."""

        # Get and validate the book information.
        values = self.get_registration_details()

        # Stop if the information is invalid.
        if values is None:
            return

        # Generate automatic Book ID, for example M01.
        book_id = f'M{self.data["next_book_number"]:02d}'

        # Create a dictionary to store the new book information.
        new_book = {
            "id": book_id,
            **values,
            "status": "Available",
            "borrower": "",
            "borrowed_at": "",
            "due_at": ""
        }

        # Add the new book to the shared book list.
        self.data["books"].append(new_book)

        # Increase the book number for the next new book.
        self.data["next_book_number"] += 1

        # Save the updated book information into the JSON file.
        if not self.save_data():

            # Remove the new book if saving fails.
            self.data["books"].pop()

            # Restore the previous book number.
            self.data["next_book_number"] -= 1
            return

        # Clear the input boxes after adding the book.
        self.clear_registration()

        # Refresh the table to show the newly added book.
        self.update_registration_table()

        # Update the table display immediately.
        self.reg_tree.update_idletasks()

        # Display the next automatic Book ID.
        self.book_id_var.set(
            f'M{self.data["next_book_number"]:02d}'
        )

        # Display a success message on the page.
        self.registration_status.config(
            text=f"Book {book_id} registered successfully!"
        )

        # Show a success message box.
        messagebox.showinfo(
            "Book Registered",
            f"Book {book_id} has been registered successfully."
        )

    # ---------- SELECTED REGISTRATION BOOK ----------
    # Find the book selected by the user.
    def selected_registration_book(self):
        """Return the selected book record, or show a selection warning."""

        # Get the selected row from the table.
        selected = self.reg_tree.selection()

        # Check whether the user has selected a book.
        if not selected:

            # Show a warning if no book is selected.
            messagebox.showwarning(
                "Select Book",
                "Please select a book from the table first."
            )

            # Stop the function.
            return None

        # Get the Book ID from the selected row.
        book_id = self.reg_tree.item(selected[0], "values")[0]

        # Find the complete book information using its ID.
        book = self.book_by_id(book_id)

        # Check whether the book exists.
        if book is None:

            # Show an error if the book cannot be found.
            messagebox.showerror(
                "Book Not Found",
                "The selected book could not be found."
            )

            # Stop the function.
            return None

        # Return the selected book information.
        return book

    # ---------- UPDATE BOOK ----------
    # Update the information of an existing book.
    def update_book(self):
        """Update the selected book while keeping its permanent ID unchanged."""

        # Get the selected book.
        book = self.selected_registration_book()

        # Stop if no valid book is selected.
        if book is None:
            return

        # Get and validate the new book information.
        values = self.get_registration_details()

        # Stop if the information is invalid.
        if values is None:
            return

        # Store the old information in case saving fails.
        old_values = {
            key: book[key] for key in ("title", "author", "category")
        }

        # Replace the old information with the new information.
        book.update(values)

        # Save the updated information.
        if not self.save_data():

            # Restore the old information if saving fails.
            book.update(old_values)
            return

        # Refresh the table to show the updated information.
        self.update_registration_table()

        # Display a success message on the page.
        self.registration_status.config(
            text=f'Book {book["id"]} updated successfully!'
        )

        # Show a success message box.
        messagebox.showinfo(
            "Book Updated",
            f'Book {book["id"]} has been updated successfully.'
        )

    # ---------- DELETE BOOK ----------
    # Delete an existing book from the library.
    def delete_book(self):
        """Delete a selected available book from the shared library data."""

        # Get the selected book.
        book = self.selected_registration_book()

        # Stop if no valid book is selected.
        if book is None:
            return

        # Check whether the book is currently borrowed.
        if book["status"] == "Borrowed":

            # Show a warning because borrowed books cannot be deleted.
            messagebox.showwarning(
                "Book Borrowed",
                "A borrowed book cannot be deleted. Please return it first."
            )

            # Stop the function.
            return

        # Ask the user to confirm before deleting the book.
        if not messagebox.askyesno(
            "Confirm Delete",
            f'Are you sure you want to delete Book {book["id"]}?'
        ):

            # Stop if the user chooses No.
            return

        # Find the position of the book in the book list.
        index = self.data["books"].index(book)

        # Remove the selected book from the book list.
        self.data["books"].pop(index)

        # Save the updated book list.
        if not self.save_data():

            # Restore the deleted book if saving fails.
            self.data["books"].insert(index, book)
            return

        # Store the deleted Book ID.
        deleted_id = book["id"]

        # Clear the input fields.
        self.clear_registration()

        # Refresh the table after deleting the book.
        self.update_registration_table()

        # Display a success message on the page.
        self.registration_status.config(
            text=f"Book {deleted_id} deleted successfully!"
        )

    # ---------- SEARCH BOOK ID ----------
    # Search for a book using its Book ID.
    def search_book_id(self):
        """Search and display a book using its Book ID."""

        # Get the Book ID entered by the user.
        book_id = self.search_id_var.get().strip().upper()

        # Check whether the search box is empty.
        if not book_id:
            self.update_registration_table()
            self.registration_status.config(
                text="Please enter a Book ID to search."
            )
            return

        # Find the book with the matching Book ID.
        matches = [
            book for book in self.data["books"]
            if book["id"].upper() == book_id
        ]

        # Display the matching book record.
        self.update_registration_table(matches)

        # Display the search result message.
        if matches:
            self.registration_status.config(
                text=f"Book {book_id} found."
            )
        else:
            self.registration_status.config(
                text=f"Book {book_id} not found."
            )