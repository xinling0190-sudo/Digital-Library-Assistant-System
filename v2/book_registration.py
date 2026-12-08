"""Book Registration module integrated with the shared Digital Library application.

This module keeps the layout and operations from the supplied standalone program,
but uses LibraryBase's shared JSON data so borrowing, returns, inventory and
reporting all see the same book records.

    developed by: Foo Hui Qi
"""
from library_common import *


class BookRegistrationModule:
    """Book registration interface and CRUD operations."""

    def show_registration(self):
        """Display the Book Registration form and the shared book records."""
        self.new_page(
            "BOOK REGISTRATION",
            "Register and manage books in the library."
        )

        # BOOK INFORMATION
        input_border = tk.Frame(
            self.content, bg=BORDER, padx=1, pady=1
        )
        input_border.pack(fill="x", pady=(0, 8))

        input_frame = tk.Frame(
            input_border, bg=WHITE, padx=18, pady=10
        )
        input_frame.pack(fill="x")

        self.label(input_frame, "BOOK INFORMATION", 11, True).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 7)
        )

        self.book_entries = {}

        fields = [
            ("Book ID:", "id"),
            ("Book Title:", "title"),
            ("Author:", "author"),
            ("Category:", "category"),
        ]

        for row, (field_label, key) in enumerate(fields, start=1):
            self.label(input_frame, field_label, 9, True).grid(
                row=row, column=0, sticky="w", pady=5
            )

            entry = tk.Entry(
                input_frame,
                font=("Arial", 10),
                relief="solid",
                bd=1
            )
            entry.grid(
                row=row, column=1, sticky="ew",
                padx=(15, 5), pady=5, ipady=5
            )

            if key == "id":
                self.book_id_var = tk.StringVar()
                entry.configure(
                    textvariable=self.book_id_var,
                    state="readonly",
                    readonlybackground=BLUE_LIGHT
                )

            self.book_entries[key] = entry

        input_frame.grid_columnconfigure(1, weight=1)

        # STATUS MESSAGE
        status_border = tk.Frame(self.content, bg=BORDER, padx=1, pady=1)
        status_border.pack(fill="x", pady=(0, 7))

        self.registration_status = tk.Label(
            status_border,
            text="Enter book information below.",
            bg=BLUE_LIGHT,
            fg=NAVY,
            font=("Arial", 9),
            anchor="w",
            padx=12
        )
        self.registration_status.pack(fill="x", ipady=6)

        # BUTTONS
        actions = tk.Frame(self.content, bg=BACKGROUND)
        actions.pack(fill="x", pady=(0, 7))

        commands = [
            ("Add", self.add_book),
            ("Update", self.update_book),
            ("Delete", self.delete_book),
            ("View All", self.update_registration_table),
            ("Clear", self.clear_registration),
        ]

        for index, (text, command) in enumerate(commands):
            self.button(actions, text, command).grid(
                row=0,
                column=index,
                sticky="ew",
                padx=5,
                pady=3
            )

        for column in range(len(commands)):
            actions.grid_columnconfigure(column, weight=1)

        # BOOK RECORDS TABLE
        records_border = tk.Frame(self.content, bg=BORDER, padx=1, pady=1)
        records_border.pack(fill="both", expand=True, pady=(0, 5))

        records_frame = tk.Frame(
            records_border, bg=WHITE, padx=10, pady=8
        )
        records_frame.pack(fill="both", expand=True)

        # BOOK RECORDS TITLE
        self.label(records_frame, "BOOK RECORDS", 11, True).pack(
            anchor="w", pady=(0, 7)
        )

        self.reg_tree = self.table(
            records_frame,
            ("ID", "Title", "Author", "Category", "Status", "Borrower"),
            widths=(75, 170, 120, 105, 85, 100)
        )

        self.reg_tree.tag_configure("evenrow", background=WHITE)
        self.reg_tree.tag_configure("oddrow", background="#EDF4FB")
        self.reg_tree.bind(
            "<<TreeviewSelect>>", self.select_registration
        )

        # DISPLAY ALL BOOK RECORDS
        self.update_registration_table()

        # DISPLAY AUTOMATIC BOOK ID
        self.book_id_var.set(
            f'M{self.data["next_book_number"]:02d}'
        )

    def update_registration_table(self, rows=None):
        """Refresh the table using all shared book records or supplied search rows."""
        books = self.data["books"] if rows is None else rows

        for item in self.reg_tree.get_children():
            self.reg_tree.delete(item)

        for index, row in enumerate(self.book_rows(books)):
            tag = "evenrow" if index % 2 == 0 else "oddrow"
            self.reg_tree.insert(
                "", "end", values=row, tags=(tag,)
            )

        if rows is None:
            self.registration_status.config(
                text="All book records displayed."
            )

        # DISPLAY NEXT AUTOMATIC BOOK ID
        if not self.reg_tree.selection():
            self.book_id_var.set(
                f'M{self.data["next_book_number"]:02d}'
            )

        # REFRESH TABLE DISPLAY
        self.reg_tree.update_idletasks()

    def clear_registration(self):
        """Clear the text fields and reset the automatic Book ID."""
        for key in ("title", "author", "category"):
            self.book_entries[key].delete(0, tk.END)

        self.reg_tree.selection_remove(self.reg_tree.selection())

        # DISPLAY NEXT AUTOMATIC BOOK ID
        self.book_id_var.set(
            f'M{self.data["next_book_number"]:02d}'
        )

        self.registration_status.config(
            text="Input fields cleared."
        )

    def select_registration(self, event=None):
        """Copy the selected table row into the form fields."""
        selected = self.reg_tree.selection()
        if not selected:
            return

        values = self.reg_tree.item(selected[0], "values")
        self.book_id_var.set(values[0])

        for key, value in zip(
            ("title", "author", "category"), values[1:4]
        ):
            entry = self.book_entries[key]
            entry.delete(0, tk.END)
            entry.insert(0, value)

        self.registration_status.config(
            text=f"Book {values[0]} selected."
        )

    def get_registration_details(self):
        """Validate and return the entered title, author and category."""
        values = {
            key: self.book_entries[key].get().strip()
            for key in ("title", "author", "category")
        }

        if not all(values.values()):
            self.registration_status.config(
                text="Please fill in all fields."
            )
            messagebox.showwarning(
                "Missing Details",
                "Please enter Book Title, Author and Category."
            )
            return None

        if any("|" in value for value in values.values()):
            self.registration_status.config(
                text="Please do not enter the | character."
            )
            messagebox.showwarning(
                "Invalid Character",
                "The | character is not allowed in book details."
            )
            return None

        return values

    def add_book(self):
        """Add a new book to the shared JSON data."""
        values = self.get_registration_details()
        if values is None:
            return

        book_id = f'M{self.data["next_book_number"]:02d}'

        new_book = {
            "id": book_id,
            **values,
            "status": "Available",
            "borrower": "",
            "borrowed_at": "",
            "due_at": ""
        }

        self.data["books"].append(new_book)
        self.data["next_book_number"] += 1

        if not self.save_data():
            self.data["books"].pop()
            self.data["next_book_number"] -= 1
            return

        # CLEAR INPUT FIELDS
        self.clear_registration()

        # REFRESH BOOK RECORDS IMMEDIATELY
        self.update_registration_table()
        self.reg_tree.update_idletasks()

        # DISPLAY NEXT AUTOMATIC BOOK ID
        self.book_id_var.set(
            f'M{self.data["next_book_number"]:02d}'
        )

        self.registration_status.config(
            text=f"Book {book_id} registered successfully!"
        )

        messagebox.showinfo(
            "Book Registered",
            f"Book {book_id} has been registered successfully."
        )

    def selected_registration_book(self):
        """Return the selected book record, or show a selection warning."""
        selected = self.reg_tree.selection()
        if not selected:
            messagebox.showwarning(
                "Select Book",
                "Please select a book from the table first."
            )
            return None

        book_id = self.reg_tree.item(selected[0], "values")[0]
        book = self.book_by_id(book_id)

        if book is None:
            messagebox.showerror(
                "Book Not Found",
                "The selected book could not be found."
            )
            return None

        return book

    def update_book(self):
        """Update the selected book while keeping its permanent ID unchanged."""
        book = self.selected_registration_book()
        if book is None:
            return

        values = self.get_registration_details()
        if values is None:
            return

        old_values = {
            key: book[key] for key in ("title", "author", "category")
        }
        book.update(values)

        if not self.save_data():
            book.update(old_values)
            return

        self.update_registration_table()

        self.registration_status.config(
            text=f'Book {book["id"]} updated successfully!'
        )

        messagebox.showinfo(
            "Book Updated",
            f'Book {book["id"]} has been updated successfully.'
        )

    def delete_book(self):
        """Delete a selected available book from the shared library data."""
        book = self.selected_registration_book()
        if book is None:
            return

        if book["status"] == "Borrowed":
            messagebox.showwarning(
                "Book Borrowed",
                "A borrowed book cannot be deleted. Please return it first."
            )
            return

        if not messagebox.askyesno(
            "Confirm Delete",
            f'Are you sure you want to delete Book {book["id"]}?'
        ):
            return

        index = self.data["books"].index(book)
        self.data["books"].pop(index)

        if not self.save_data():
            self.data["books"].insert(index, book)
            return

        deleted_id = book["id"]

        self.clear_registration()
        self.update_registration_table()

        self.registration_status.config(
            text=f"Book {deleted_id} deleted successfully!"
        )

    def search_registration(self):
        """Search books by any combination of title, author and category."""
        terms = {
            key: self.book_entries[key].get().strip().lower()
            for key in ("title", "author", "category")
        }

        if not any(terms.values()):
            self.update_registration_table()
            self.registration_status.config(
                text="Enter a title, author or category to search."
            )
            return

        matches = [
            book for book in self.data["books"]
            if all(
                not term or term in book[key].lower()
                for key, term in terms.items()
            )
        ]

        self.update_registration_table(matches)

        self.registration_status.config(
            text=f"{len(matches)} matching book(s) found."
        )
        