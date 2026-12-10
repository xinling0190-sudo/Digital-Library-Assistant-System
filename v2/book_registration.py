"""Book Registration module integrated with the shared Digital Library application.

This module provides Add, Update, Delete and View All functions.
It uses LibraryBase's shared JSON data so all modules share the same book records.

    developed by: Foo Hui Qi
"""

# Import shared functions, classes and settings.
from library_common import *


class BookRegistrationModule:
    """Book registration interface and book management operations."""

    # ---------- CREATE ACTION BUTTON ----------
    def create_action_button(self, parent, text, command):
        """Create a button with a professional dark blue colour."""

        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Arial", 9, "bold"),
            bg="#315B7D",
            fg="#FFFFFF",
            activebackground="#234767",
            activeforeground="#FFFFFF",
            relief="flat",
            bd=0,
            padx=12,
            pady=8,
            cursor="hand2"
        )

    # ---------- SHOW BOOK REGISTRATION ----------
    def show_registration(self):
        """Display the four Book Registration pages."""

        # Create the page title and description.
        self.new_page(
            "BOOK REGISTRATION",
            "Register and manage books in the library."
        )

        # ---------- PAGE STYLE ----------
        style = ttk.Style()

        style.configure(
            "Library.TNotebook",
            background=BACKGROUND,
            borderwidth=0
        )

        style.configure(
            "Library.TNotebook.Tab",
            font=("Arial", 10, "bold"),
            padding=(22, 11),
            background=BLUE_LIGHT,
            foreground=NAVY
        )

        style.map(
            "Library.TNotebook.Tab",
            background=[("selected", NAVY)],
            foreground=[("selected", WHITE)]
        )

        # Set the table appearance.
        style.configure(
            "Treeview",
            font=("Arial", 9),
            rowheight=30,
            background=WHITE,
            foreground=NAVY,
            fieldbackground=WHITE,
            borderwidth=1
        )

        style.configure(
            "Treeview.Heading",
            font=("Arial", 9, "bold"),
            background=NAVY,
            foreground=WHITE,
            padding=(8, 10),
            relief="flat"
        )

        style.map(
            "Treeview",
            background=[("selected", BLUE)],
            foreground=[("selected", NAVY)]
        )

        # Create the tab navigation.
        self.registration_notebook = ttk.Notebook(
            self.content,
            style="Library.TNotebook"
        )

        self.registration_notebook.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=5
        )

        # Create four separate pages.
        self.add_page = tk.Frame(
            self.registration_notebook,
            bg=BACKGROUND
        )

        self.update_page = tk.Frame(
            self.registration_notebook,
            bg=BACKGROUND
        )

        self.delete_page = tk.Frame(
            self.registration_notebook,
            bg=BACKGROUND
        )

        self.view_page = tk.Frame(
            self.registration_notebook,
            bg=BACKGROUND
        )

        # Add the pages to the notebook.
        self.registration_notebook.add(
            self.add_page, text="  ADD  "
        )

        self.registration_notebook.add(
            self.update_page, text="  UPDATE  "
        )

        self.registration_notebook.add(
            self.delete_page, text="  DELETE  "
        )

        self.registration_notebook.add(
            self.view_page, text="  VIEW ALL  "
        )

        # Create the four pages.
        self.create_add_page()
        self.create_update_page()
        self.create_delete_page()
        self.create_view_page()

        # Display all existing book records.
        self.refresh_all_tables()

        # Display the next automatic Book ID.
        self.book_id_var.set(
            f'M{self.data["next_book_number"]:02d}'
        )

    # ---------- PAGE HEADING ----------
    def create_page_heading(self, parent, heading, description):
        """Create a consistent page heading."""

        heading_frame = tk.Frame(
            parent,
            bg=BACKGROUND
        )

        heading_frame.pack(
            fill="x",
            padx=18,
            pady=(15, 10)
        )

        self.label(
            heading_frame,
            heading,
            14,
            True
        ).pack(anchor="w")

        self.label(
            heading_frame,
            description,
            9
        ).pack(
            anchor="w",
            pady=(3, 0)
        )

    # ---------- BOOK INFORMATION FORM ----------
    def create_book_form(self, parent):
        """Create input fields for book information."""

        # Create the outside border.
        input_border = tk.Frame(
            parent,
            bg=BORDER,
            padx=1,
            pady=1
        )

        input_border.pack(
            fill="x",
            padx=18,
            pady=(0, 10)
        )

        # Create the inside frame.
        input_frame = tk.Frame(
            input_border,
            bg=WHITE,
            padx=20,
            pady=12
        )

        input_frame.pack(fill="x")

        # Display the form heading.
        self.label(
            input_frame,
            "BOOK INFORMATION",
            11,
            True
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            pady=(0, 8)
        )

        # Store field names and keys.
        fields = [
            ("Book ID:", "id"),
            ("Book Title:", "title"),
            ("Author:", "author"),
            ("Category:", "category")
        ]

        # Create a dictionary for the input boxes.
        entries = {}

        # Create each input field.
        for row, (field_label, key) in enumerate(fields, start=1):

            # Display the field name.
            self.label(
                input_frame,
                field_label,
                9,
                True
            ).grid(
                row=row,
                column=0,
                sticky="w",
                pady=6
            )

            # Create the input box.
            entry = tk.Entry(
                input_frame,
                font=("Arial", 10),
                relief="solid",
                bd=1
            )

            entry.grid(
                row=row,
                column=1,
                sticky="ew",
                padx=(20, 5),
                pady=6,
                ipady=5
            )

            # Make Book ID read only.
            if key == "id":
                entry.configure(
                    state="readonly",
                    readonlybackground=BLUE_LIGHT
                )

            # Store the input box.
            entries[key] = entry

        # Allow the input column to expand.
        input_frame.grid_columnconfigure(
            1,
            weight=1
        )

        return entries

    # ---------- STATUS MESSAGE ----------
    def create_status_message(self, parent, message):
        """Create a status message area."""

        status_border = tk.Frame(
            parent,
            bg=BORDER,
            padx=1,
            pady=1
        )

        status_border.pack(
            fill="x",
            padx=18,
            pady=(0, 8)
        )

        status_label = tk.Label(
            status_border,
            text=message,
            bg=BLUE_LIGHT,
            fg=NAVY,
            font=("Arial", 9),
            anchor="w",
            padx=12
        )

        status_label.pack(
            fill="x",
            ipady=6
        )

        return status_label

    # ---------- BOOK RECORDS TABLE ----------
    def create_book_table(self, parent):
        """Create a book records table."""

        records_border = tk.Frame(
            parent,
            bg=BORDER,
            padx=1,
            pady=1
        )

        records_border.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=(3, 10)
        )

        records_frame = tk.Frame(
            records_border,
            bg=WHITE,
            padx=8,
            pady=8
        )

        records_frame.pack(
            fill="both",
            expand=True
        )

        # Create the table.
        tree = self.table(
            records_frame,
            ("ID", "Title", "Author", "Category", "Status", "Borrower"),
            widths=(75, 170, 120, 105, 85, 100)
        )

        # Set alternating row colours.
        tree.tag_configure(
            "evenrow",
            background=WHITE
        )

        tree.tag_configure(
            "oddrow",
            background="#EDF4FB"
        )

        return tree

    # ---------- SEARCH BAR ----------
    def create_search_bar(self, parent, search_command):
        """Create a reusable Book ID search bar."""

        search_frame = tk.Frame(
            parent,
            bg=WHITE,
            padx=15,
            pady=10
        )

        search_frame.pack(
            fill="x",
            padx=18,
            pady=(0, 8)
        )

        # Display the search label.
        self.label(
            search_frame,
            "Search Book ID:",
            9,
            True
        ).pack(
            side="left",
            padx=(0, 10)
        )

        # Create the search variable.
        search_var = tk.StringVar()

        # Create the search input box.
        search_entry = tk.Entry(
            search_frame,
            textvariable=search_var,
            font=("Arial", 10),
            relief="solid",
            bd=1
        )

        search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=6,
            padx=(0, 10)
        )

        # Create the Search button.
        self.create_action_button(
            search_frame,
            "Search",
            search_command
        ).pack(side="left")

        # Allow Enter key to perform the search.
        search_entry.bind(
            "<Return>",
            lambda event: search_command()
        )

        return search_var

    # ==================================================
    # ADD PAGE
    # ==================================================

    def create_add_page(self):
        """Create the Add Book page."""

        self.create_page_heading(
            self.add_page,
            "ADD NEW BOOK",
            "Enter the book information to register a new book."
        )

        # Create the Book Information form.
        self.book_entries = self.create_book_form(
            self.add_page
        )

        # Create the automatic Book ID variable.
        self.book_id_var = tk.StringVar()

        self.book_entries["id"].configure(
            textvariable=self.book_id_var
        )

        # Create the status message.
        self.registration_status = self.create_status_message(
            self.add_page,
            "Enter book information above."
        )

        # Create the button area.
        actions = tk.Frame(
            self.add_page,
            bg=BACKGROUND
        )

        actions.pack(
            fill="x",
            padx=18,
            pady=(0, 10)
        )

        # Add button.
        self.create_action_button(
            actions,
            "Add Book",
            self.add_book
        ).pack(
            side="left",
            expand=True,
            fill="x",
            padx=(0, 6)
        )

        # Clear button.
        self.create_action_button(
            actions,
            "Clear",
            self.clear_registration
        ).pack(
            side="left",
            expand=True,
            fill="x",
            padx=(6, 0)
        )

    # ---------- CLEAR REGISTRATION ----------
    def clear_registration(self):
        """Clear all Add Book input fields."""

        for key in ("title", "author", "category"):
            self.book_entries[key].delete(
                0,
                tk.END
            )

        # Reset Book ID.
        self.book_id_var.set(
            f'M{self.data["next_book_number"]:02d}'
        )

        # Display the clear message.
        self.registration_status.config(
            text="Input fields cleared."
        )

    # ---------- GET REGISTRATION DETAILS ----------
    def get_registration_details(self, entries=None):
        """Validate and return book information."""

        if entries is None:
            entries = self.book_entries

        # Get the input values.
        values = {
            key: entries[key].get().strip()
            for key in ("title", "author", "category")
        }

        # Capitalize the first letter of Category.
        if values["category"]:
            values["category"] = (
                values["category"][0].upper()
                + values["category"][1:]
            )

        # Check for empty fields.
        if not all(values.values()):

            messagebox.showwarning(
                "Missing Details",
                "Please enter Book Title, Author and Category."
            )

            return None

        # Check for the | character.
        if any(
            "|" in value
            for value in values.values()
        ):

            messagebox.showwarning(
                "Invalid Character",
                "The | character is not allowed in book details."
            )

            return None

        return values

    # ---------- ADD BOOK ----------
    def add_book(self):
        """Add a new book to the shared JSON data."""

        values = self.get_registration_details(
            self.book_entries
        )

        if values is None:
            return

        # Generate automatic Book ID.
        book_id = f'M{self.data["next_book_number"]:02d}'

        # Create the new book dictionary.
        new_book = {
            "id": book_id,
            **values,
            "status": "Available",
            "borrower": "",
            "borrowed_at": "",
            "due_at": ""
        }

        # Add the new book.
        self.data["books"].append(new_book)

        # Increase the book number.
        self.data["next_book_number"] += 1

        # Save the data.
        if not self.save_data():

            self.data["books"].pop()
            self.data["next_book_number"] -= 1

            return

        # Clear the input fields.
        for key in ("title", "author", "category"):
            self.book_entries[key].delete(0, tk.END)

        # Refresh all tables.
        self.refresh_all_tables()

        # Display the next Book ID.
        self.book_id_var.set(
            f'M{self.data["next_book_number"]:02d}'
        )

        # Display success message.
        self.registration_status.config(
            text=f"Book {book_id} registered successfully!"
        )

        messagebox.showinfo(
            "Book Registered",
            f"Book {book_id} has been registered successfully."
        )

    # ==================================================
    # UPDATE PAGE
    # ==================================================

    def create_update_page(self):
        """Create the Update Book page."""

        self.create_page_heading(
            self.update_page,
            "UPDATE BOOK",
            "Search for a book and update its information."
        )

        # Book Information at the top.
        self.update_entries = self.create_book_form(
            self.update_page
        )

        # Update button area.
        update_actions = tk.Frame(
            self.update_page,
            bg=BACKGROUND
        )

        update_actions.pack(
            fill="x",
            padx=18,
            pady=(0, 5)
        )

        # Update button.
        self.create_action_button(
            update_actions,
            "Update Book",
            self.update_book
        ).pack(fill="x")

        # Display the instruction below the button.
        self.update_status = self.create_status_message(
            self.update_page,
            "Search or select a book record below."
        )

        # Book Records heading.
        self.label(
            self.update_page,
            "BOOK RECORDS",
            11,
            True
        ).pack(
            anchor="w",
            padx=20,
            pady=(5, 5)
        )

        # Search Book ID.
        self.update_search_var = self.create_search_bar(
            self.update_page,
            self.search_update_book
        )

        # Create the Update table.
        self.update_tree = self.create_book_table(
            self.update_page
        )

        # Select a book from the table.
        self.update_tree.bind(
            "<<TreeviewSelect>>",
            self.select_update_registration
        )

    # ---------- SEARCH UPDATE BOOK ----------
    def search_update_book(self):
        """Search for a book in the Update page."""

        book_id = self.update_search_var.get().strip().upper()

        # If search is empty, display all records.
        if not book_id:
            self.refresh_table(self.update_tree)
            self.clear_update_form()
            self.update_status.config(
                text="All book records displayed."
            )
            return

        # Find matching books.
        matches = [
            book for book in self.data["books"]
            if book["id"].upper() == book_id
        ]

        # Display search results.
        self.refresh_table(
            self.update_tree,
            matches
        )

        # Clear old form information.
        self.clear_update_form()

        # Display the search result.
        if matches:
            self.update_status.config(
                text=f"Book {book_id} found. Select the record below."
            )
        else:
            self.update_status.config(
                text="No matching book record found."
            )

    # ---------- SELECT UPDATE REGISTRATION ----------
    def select_update_registration(self, event=None):
        """Copy selected book information into the Update form."""

        selected = self.update_tree.selection()

        if not selected:
            return

        # Get the selected book information.
        values = self.update_tree.item(
            selected[0],
            "values"
        )

        # Display the Book ID.
        id_entry = self.update_entries["id"]

        id_entry.configure(state="normal")
        id_entry.delete(0, tk.END)
        id_entry.insert(0, values[0])
        id_entry.configure(state="readonly")

        # Display title, author and category.
        for key, value in zip(
            ("title", "author", "category"),
            values[1:4]
        ):

            entry = self.update_entries[key]

            entry.delete(0, tk.END)
            entry.insert(0, value)

        self.update_status.config(
            text=f"Book {values[0]} selected. You can now edit its information."
        )

    # ---------- CLEAR UPDATE FORM ----------
    def clear_update_form(self):
        """Clear the Update form."""

        for entry in self.update_entries.values():
            entry.configure(state="normal")
            entry.delete(0, tk.END)

        self.update_entries["id"].configure(
            state="readonly"
        )

    # ---------- UPDATE BOOK ----------
    def update_book(self):
        """Update the selected book information."""

        book = self.selected_registration_book(
            self.update_tree
        )

        if book is None:
            return

        # Get and validate new information.
        values = self.get_registration_details(
            self.update_entries
        )

        if values is None:
            return

        # Confirm before updating.
        if not messagebox.askyesno(
            "Confirm Update",
            f'Are you sure you want to update Book {book["id"]}?'
        ):
            return

        # Store old information.
        old_values = {
            key: book[key]
            for key in ("title", "author", "category")
        }

        # Update the book information.
        book.update(values)

        # Save the updated information.
        if not self.save_data():

            book.update(old_values)
            return

        # Refresh all tables.
        self.refresh_all_tables()

        # Clear the Update form and search.
        self.clear_update_form()
        self.update_search_var.set("")

        # Display success message.
        self.update_status.config(
            text=f'Book {book["id"]} updated successfully!'
        )

        messagebox.showinfo(
            "Book Updated",
            f'Book {book["id"]} has been updated successfully.'
        )

    # ==================================================
    # DELETE PAGE
    # ==================================================

    def create_delete_page(self):
        """Create the Delete Book page."""

        self.create_page_heading(
            self.delete_page,
            "DELETE BOOK",
            "Search for a book and remove it from the library."
        )

        # Book Information at the top, same layout as Update.
        self.delete_entries = self.create_book_form(
            self.delete_page
        )

        # Delete button area.
        delete_actions = tk.Frame(
            self.delete_page,
            bg=BACKGROUND
        )

        delete_actions.pack(
            fill="x",
            padx=18,
            pady=(0, 5)
        )

        # Delete button.
        self.create_action_button(
            delete_actions,
            "Delete Book",
            self.delete_book
        ).pack(fill="x")

        # Display the instruction below the button.
        self.delete_status = self.create_status_message(
            self.delete_page,
            "Search or select a book record below."
        )

        # Book Records heading.
        self.label(
            self.delete_page,
            "BOOK RECORDS",
            11,
            True
        ).pack(
            anchor="w",
            padx=20,
            pady=(5, 5)
        )

        # Search Book ID.
        self.delete_search_var = self.create_search_bar(
            self.delete_page,
            self.search_delete_book
        )

        # Create the Delete table.
        self.delete_tree = self.create_book_table(
            self.delete_page
        )

        # Select a book from the table.
        self.delete_tree.bind(
            "<<TreeviewSelect>>",
            self.select_delete_registration
        )

    # ---------- SEARCH DELETE BOOK ----------
    def search_delete_book(self):
        """Search for a book in the Delete page."""

        book_id = self.delete_search_var.get().strip().upper()

        # If search is empty, display all records.
        if not book_id:
            self.refresh_table(self.delete_tree)
            self.clear_delete_form()
            self.delete_status.config(
                text="All book records displayed."
            )
            return

        # Find matching books.
        matches = [
            book for book in self.data["books"]
            if book["id"].upper() == book_id
        ]

        # Display search results.
        self.refresh_table(
            self.delete_tree,
            matches
        )

        # Clear old form information.
        self.clear_delete_form()

        # Display the search result.
        if matches:
            self.delete_status.config(
                text=f"Book {book_id} found. Select the record below."
            )
        else:
            self.delete_status.config(
                text="No matching book record found."
            )

    # ---------- SELECT DELETE REGISTRATION ----------
    def select_delete_registration(self, event=None):
        """Copy selected book information into the Delete form."""

        selected = self.delete_tree.selection()

        if not selected:
            return

        # Get the selected book information.
        values = self.delete_tree.item(
            selected[0],
            "values"
        )

        # Display the Book ID.
        id_entry = self.delete_entries["id"]

        id_entry.configure(state="normal")
        id_entry.delete(0, tk.END)
        id_entry.insert(0, values[0])
        id_entry.configure(state="readonly")

        # Display title, author and category.
        for key, value in zip(
            ("title", "author", "category"),
            values[1:4]
        ):

            entry = self.delete_entries[key]

            entry.delete(0, tk.END)
            entry.insert(0, value)

        self.delete_status.config(
            text=f"Book {values[0]} selected. You can now delete this book."
        )

    # ---------- CLEAR DELETE FORM ----------
    def clear_delete_form(self):
        """Clear the Delete form."""

        for entry in self.delete_entries.values():
            entry.configure(state="normal")
            entry.delete(0, tk.END)

        self.delete_entries["id"].configure(
            state="readonly"
        )

    # ---------- DELETE BOOK ----------
    def delete_book(self):
        """Delete a selected available book."""

        book = self.selected_registration_book(
            self.delete_tree
        )

        if book is None:
            return

        # Prevent deleting borrowed books.
        if book["status"] == "Borrowed":

            messagebox.showwarning(
                "Book Borrowed",
                "A borrowed book cannot be deleted. Please return it first."
            )

            return

        # Confirm before deleting.
        if not messagebox.askyesno(
            "Confirm Delete",
            f'Are you sure you want to delete Book {book["id"]}?'
        ):
            return

        # Find the book position.
        index = self.data["books"].index(book)

        # Remove the book.
        self.data["books"].pop(index)

        # Save the updated data.
        if not self.save_data():

            self.data["books"].insert(index, book)
            return

        deleted_id = book["id"]

        # Refresh all tables.
        self.refresh_all_tables()

        # Clear the Delete form and search.
        self.clear_delete_form()
        self.delete_search_var.set("")

        # Display success message.
        self.delete_status.config(
            text=f"Book {deleted_id} deleted successfully!"
        )

        messagebox.showinfo(
            "Book Deleted",
            f"Book {deleted_id} has been deleted successfully."
        )

    # ==================================================
    # VIEW ALL PAGE
    # ==================================================

    def create_view_page(self):
        """Create the View All page."""

        self.create_page_heading(
            self.view_page,
            "BOOK RECORDS",
            "View all registered books in the library."
        )

        # Create the Book Records table directly.
        # No Search Book ID bar is needed.
        self.reg_tree = self.create_book_table(
            self.view_page
        )

        # Create the status message.
        self.view_status = self.create_status_message(
            self.view_page,
            "All book records are displayed above."
        )

    # ==================================================
    # COMMON FUNCTIONS
    # ==================================================

    # ---------- SELECTED REGISTRATION BOOK ----------
    def selected_registration_book(self, tree):
        """Return the selected book record."""

        selected = tree.selection()

        # Check whether a book is selected.
        if not selected:

            messagebox.showwarning(
                "Select Book",
                "Please select a book from the table first."
            )

            return None

        # Get the Book ID.
        book_id = tree.item(
            selected[0],
            "values"
        )[0]

        # Find the book using its ID.
        book = self.book_by_id(book_id)

        # Check whether the book exists.
        if book is None:

            messagebox.showerror(
                "Book Not Found",
                "The selected book could not be found."
            )

            return None

        return book

    # ---------- REFRESH TABLE ----------
    def refresh_table(self, tree, books=None):
        """Refresh a table using the latest book information."""

        # Use all books if no rows are supplied.
        if books is None:
            books = self.data["books"]

        # Remove old records.
        for item in tree.get_children():
            tree.delete(item)

        # Get the book information.
        for index, row in enumerate(
            self.book_rows(books)
        ):

            # Set alternating row colours.
            tag = (
                "evenrow"
                if index % 2 == 0
                else "oddrow"
            )

            # Insert the book information.
            tree.insert(
                "",
                "end",
                values=row,
                tags=(tag,)
            )

        # Update the table display.
        tree.update_idletasks()

    # ---------- REFRESH ALL TABLES ----------
    def refresh_all_tables(self):
        """Refresh all book records tables."""

        self.refresh_table(self.update_tree)
        self.refresh_table(self.delete_tree)
        self.refresh_table(self.reg_tree)