"""Book Registration module for the Digital Library Assistant System.

This module allows users to add, update, delete and view books.
All book information is shared with other modules.

    developed by: Foo Hui Qi
"""

# Import shared tools and settings from library_common.
from library_common import *


class BookRegistrationModule:
    """This class manages the Book Registration module."""

    # ---------- CREATE ACTION BUTTON ----------
    def create_action_button(self, parent, text, command):
        """Create a button for user actions."""

        return tk.Button(
            parent, text=text, command=command,
            font=("Arial", 9, "bold"), bg="#315B7D",
            fg="#FFFFFF", activebackground="#234767",
            activeforeground="#FFFFFF", relief="flat",
            bd=0, padx=12, pady=8, cursor="hand2"
        )

    # ---------- SHOW BOOK REGISTRATION ----------
    def show_registration(self):
        """Show all four Book Registration pages."""

        # Create the page title and description.
        self.new_page("BOOK REGISTRATION", "Register and manage books in the library.")

        # Set the style of the notebook tabs.
        style = ttk.Style()
        style.configure("Library.TNotebook", background=BACKGROUND, borderwidth=0)
        style.configure("Library.TNotebook.Tab", font=("Arial", 10, "bold"), padding=(22, 11), background=BLUE_LIGHT, foreground=NAVY)
        style.map("Library.TNotebook.Tab", background=[("selected", NAVY)], foreground=[("selected", WHITE)])

        # Set the style of the book records table.
        style.configure("Treeview", font=("Arial", 9), rowheight=30, background=WHITE, foreground=NAVY, fieldbackground=WHITE, borderwidth=1)
        style.configure("Treeview.Heading", font=("Arial", 9, "bold"), background=NAVY, foreground=WHITE, padding=(8, 10), relief="flat")
        style.map("Treeview", background=[("selected", BLUE)], foreground=[("selected", NAVY)])

        # Create the tab menu.
        self.registration_notebook = ttk.Notebook(self.content, style="Library.TNotebook")
        self.registration_notebook.pack(fill="both", expand=True, padx=8, pady=5)

        # Create four pages.
        self.add_page = tk.Frame(self.registration_notebook, bg=BACKGROUND)
        self.update_page = tk.Frame(self.registration_notebook, bg=BACKGROUND)
        self.delete_page = tk.Frame(self.registration_notebook, bg=BACKGROUND)
        self.view_page = tk.Frame(self.registration_notebook, bg=BACKGROUND)

        # Add the four pages to the tab menu.
        self.registration_notebook.add(self.add_page, text="  ADD  ")
        self.registration_notebook.add(self.update_page, text="  UPDATE  ")
        self.registration_notebook.add(self.delete_page, text="  DELETE  ")
        self.registration_notebook.add(self.view_page, text="  VIEW ALL  ")

        # Create the content of each page.
        self.create_add_page()
        self.create_update_page()
        self.create_delete_page()
        self.create_view_page()

        # Show all saved book records.
        self.refresh_all_tables()

        # Show the next automatic Book ID.
        self.book_id_var.set(f'M{self.data["next_book_number"]:02d}')

    # ---------- PAGE HEADING ----------
    def create_page_heading(self, parent, heading, description):
        """Create a title and description for a page."""

        heading_frame = tk.Frame(parent, bg=BACKGROUND)
        heading_frame.pack(fill="x", padx=18, pady=(15, 10))

        self.label(heading_frame, heading, 14, True).pack(anchor="w")
        self.label(heading_frame, description, 9).pack(anchor="w", pady=(3, 0))

    # ---------- BOOK INFORMATION FORM ----------
    def create_book_form(self, parent):
        """Create the form for entering book information."""

        # Create the outside border of the form.
        input_border = tk.Frame(parent, bg=BORDER, padx=1, pady=1)
        input_border.pack(fill="x", padx=18, pady=(0, 10))

        # Create the inside part of the form.
        input_frame = tk.Frame(input_border, bg=WHITE, padx=20, pady=12)
        input_frame.pack(fill="x")

        # Show the form title.
        self.label(input_frame, "BOOK INFORMATION", 11, True).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 8)
        )

        # Store the field names and their keys.
        fields = [
            ("Book ID:", "id"),
            ("Book Title:", "title"),
            ("Author:", "author"),
            ("Category:", "category")
        ]

        # Create an empty dictionary to store the input boxes.
        entries = {}

        # Create each input field.
        for row, (field_label, key) in enumerate(fields, start=1):

            # Show the field name.
            self.label(input_frame, field_label, 9, True).grid(
                row=row, column=0, sticky="w", pady=6
            )

            # Create an input box.
            entry = tk.Entry(input_frame, font=("Arial", 10), relief="solid", bd=1)
            entry.grid(row=row, column=1, sticky="ew", padx=(20, 5), pady=6, ipady=5)

            # Make the Book ID box read only.
            if key == "id":
                entry.configure(state="readonly", readonlybackground=BLUE_LIGHT)

            # Store the input box in the dictionary.
            entries[key] = entry

        # Allow the input boxes to use the available space.
        input_frame.grid_columnconfigure(1, weight=1)

        return entries

    # ---------- STATUS MESSAGE ----------
    def create_status_message(self, parent, message):
        """Create a box to show messages to users."""

        status_border = tk.Frame(parent, bg=BORDER, padx=1, pady=1)
        status_border.pack(fill="x", padx=18, pady=(0, 8))

        # Create the message label.
        status_label = tk.Label(
            status_border, text=message, bg=BLUE_LIGHT,
            fg=NAVY, font=("Arial", 9), anchor="w", padx=12
        )
        status_label.pack(fill="x", ipady=6)

        return status_label

    # ---------- BOOK RECORDS TABLE ----------
    def create_book_table(self, parent):
        """Create a table to show book records."""

        # Create the outside border of the table.
        records_border = tk.Frame(parent, bg=BORDER, padx=1, pady=1)
        records_border.pack(fill="both", expand=True, padx=18, pady=(3, 10))

        # Create the inside frame of the table.
        records_frame = tk.Frame(records_border, bg=WHITE, padx=8, pady=8)
        records_frame.pack(fill="both", expand=True)

        # Create the table with six columns.
        tree = self.table(
            records_frame,
            ("ID", "Title", "Author", "Category", "Status", "Borrower"),
            widths=(75, 170, 120, 105, 85, 100)
        )

        # Set two different colours for the table rows.
        tree.tag_configure("evenrow", background=WHITE)
        tree.tag_configure("oddrow", background="#EDF4FB")

        return tree

    # ---------- SEARCH BAR ----------
    def create_search_bar(self, parent, search_command):
        """Create a search bar to find a book by ID."""

        search_frame = tk.Frame(parent, bg=WHITE, padx=15, pady=10)
        search_frame.pack(fill="x", padx=18, pady=(0, 8))

        # Show the search label.
        self.label(search_frame, "Search Book ID:", 9, True).pack(side="left", padx=(0, 10))

        # Create a variable to store the search text.
        search_var = tk.StringVar()

        # Create the search input box.
        search_entry = tk.Entry(search_frame, textvariable=search_var, font=("Arial", 10), relief="solid", bd=1)
        search_entry.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 10))

        # Create the Search button.
        self.create_action_button(search_frame, "Search", search_command).pack(side="left")

        # Allow users to press Enter to search.
        search_entry.bind("<Return>", lambda event: search_command())

        return search_var

    # ==================================================
    # ADD PAGE
    # ==================================================

    def create_add_page(self):
        """Create the Add Book page."""

        self.create_page_heading(self.add_page, "ADD NEW BOOK", "Enter the book information to register a new book.")

        # Create the book information form.
        self.book_entries = self.create_book_form(self.add_page)

        # Create a variable for the automatic Book ID.
        self.book_id_var = tk.StringVar()
        self.book_entries["id"].configure(textvariable=self.book_id_var)

        # Show a message to guide users.
        self.registration_status = self.create_status_message(self.add_page, "Enter book information above.")

        # Create the area for action buttons.
        actions = tk.Frame(self.add_page, bg=BACKGROUND)
        actions.pack(fill="x", padx=18, pady=(0, 10))

        # Create the Add Book button.
        self.create_action_button(actions, "Add Book", self.add_book).pack(
            side="left", expand=True, fill="x", padx=(0, 6)
        )

        # Create the Clear button.
        self.create_action_button(actions, "Clear", self.clear_registration).pack(
            side="left", expand=True, fill="x", padx=(6, 0)
        )

    # ---------- CLEAR REGISTRATION ----------
    def clear_registration(self):
        """Clear all input boxes on the Add Book page."""

        # Clear the title, author and category.
        for key in ("title", "author", "category"):
            self.book_entries[key].delete(0, tk.END)

        # Show the next Book ID again.
        self.book_id_var.set(f'M{self.data["next_book_number"]:02d}')

        # Show a clear message.
        self.registration_status.config(text="Input fields cleared.")

    # ---------- GET REGISTRATION DETAILS ----------
    def get_registration_details(self, entries=None):
        """Get and check the book information entered by users."""

        if entries is None:
            entries = self.book_entries

        # Get the values and remove extra spaces.
        values = {key: entries[key].get().strip() for key in ("title", "author", "category")}

        # Make the first letter of Category a capital letter.
        if values["category"]:
            values["category"] = values["category"][0].upper() + values["category"][1:]

        # Check whether any required field is empty.
        if not all(values.values()):
            messagebox.showwarning("Missing Details", "Please enter Book Title, Author and Category.")
            return None

        # Do not allow the | character in the book information.
        if any("|" in value for value in values.values()):
            messagebox.showwarning("Invalid Character", "The | character is not allowed in book details.")
            return None

        return values

    # ---------- ADD BOOK ----------
    def add_book(self):
        """Add a new book to the library."""

        # Get and check the book information.
        values = self.get_registration_details(self.book_entries)

        if values is None:
            return

        # Create an automatic Book ID.
        book_id = f'M{self.data["next_book_number"]:02d}'

        # Store the new book information in a dictionary.
        new_book = {
            "id": book_id,
            **values,
            "status": "Available",
            "borrower": "",
            "borrowed_at": "",
            "due_at": ""
        }

        # Add the new book to the book list.
        self.data["books"].append(new_book)

        # Increase the Book ID number by one.
        self.data["next_book_number"] += 1

        # Save the new book information.
        if not self.save_data():
            self.data["books"].pop()
            self.data["next_book_number"] -= 1
            return

        # Clear the input boxes after adding the book.
        for key in ("title", "author", "category"):
            self.book_entries[key].delete(0, tk.END)

        # Update all book records tables.
        self.refresh_all_tables()

        # Show the next automatic Book ID.
        self.book_id_var.set(f'M{self.data["next_book_number"]:02d}')

        # Show a success message.
        self.registration_status.config(text=f"Book {book_id} registered successfully!")
        messagebox.showinfo("Book Registered", f"Book {book_id} has been registered successfully.")

    # ==================================================
    # UPDATE PAGE
    # ==================================================

    def create_update_page(self):
        """Create the Update Book page."""

        self.create_page_heading(self.update_page, "UPDATE BOOK", "Search for a book and update its information.")

        # Create the book information form.
        self.update_entries = self.create_book_form(self.update_page)

        # Create the Update button area.
        update_actions = tk.Frame(self.update_page, bg=BACKGROUND)
        update_actions.pack(fill="x", padx=18, pady=(0, 5))

        # Create the Update Book button.
        self.create_action_button(update_actions, "Update Book", self.update_book).pack(fill="x")

        # Show an instruction message.
        self.update_status = self.create_status_message(self.update_page, "Search or select a book record below.")

        # Show the table title.
        self.label(self.update_page, "BOOK RECORDS", 11, True).pack(anchor="w", padx=20, pady=(5, 5))

        # Create the Book ID search bar.
        self.update_search_var = self.create_search_bar(self.update_page, self.search_update_book)

        # Create the Update table.
        self.update_tree = self.create_book_table(self.update_page)

        # Allow users to select a book from the table.
        self.update_tree.bind("<<TreeviewSelect>>", self.select_update_registration)

    # ---------- SEARCH UPDATE BOOK ----------
    def search_update_book(self):
        """Find a book by its ID on the Update page."""

        book_id = self.update_search_var.get().strip().upper()

        # Show all books if the search box is empty.
        if not book_id:
            self.refresh_table(self.update_tree)
            self.clear_update_form()
            self.update_status.config(text="All book records displayed.")
            return

        # Find the book with the matching ID.
        matches = [book for book in self.data["books"] if book["id"].upper() == book_id]

        # Show the search results in the table.
        self.refresh_table(self.update_tree, matches)

        # Clear the old information in the form.
        self.clear_update_form()

        # Show the search result message.
        if matches:
            self.update_status.config(text=f"Book {book_id} found. Select the record below.")
        else:
            self.update_status.config(text="No matching book record found.")

    # ---------- SELECT UPDATE REGISTRATION ----------
    def select_update_registration(self, event=None):
        """Show the selected book information in the Update form."""

        selected = self.update_tree.selection()

        if not selected:
            return

        # Get the information from the selected table row.
        values = self.update_tree.item(selected[0], "values")

        # Show the selected Book ID.
        id_entry = self.update_entries["id"]
        id_entry.configure(state="normal")
        id_entry.delete(0, tk.END)
        id_entry.insert(0, values[0])
        id_entry.configure(state="readonly")

        # Show the selected title, author and category.
        for key, value in zip(("title", "author", "category"), values[1:4]):
            entry = self.update_entries[key]
            entry.delete(0, tk.END)
            entry.insert(0, value)

        # Tell users that the book is selected.
        self.update_status.config(text=f"Book {values[0]} selected. You can now edit its information.")

    # ---------- CLEAR UPDATE FORM ----------
    def clear_update_form(self):
        """Clear all input boxes on the Update page."""

        # Clear every input box.
        for entry in self.update_entries.values():
            entry.configure(state="normal")
            entry.delete(0, tk.END)

        # Make the Book ID box read only again.
        self.update_entries["id"].configure(state="readonly")

    # ---------- UPDATE BOOK ----------
    def update_book(self):
        """Save changes to the selected book."""

        # Get the selected book from the table.
        book = self.selected_registration_book(self.update_tree)

        if book is None:
            return

        # Get and check the new book information.
        values = self.get_registration_details(self.update_entries)

        if values is None:
            return

        # Ask users to confirm before updating.
        if not messagebox.askyesno("Confirm Update", f'Are you sure you want to update Book {book["id"]}?'):
            return

        # Keep the old information in case saving fails.
        old_values = {key: book[key] for key in ("title", "author", "category")}

        # Change the book information.
        book.update(values)

        # Save the updated information.
        if not self.save_data():
            book.update(old_values)
            return

        # Refresh all book records tables.
        self.refresh_all_tables()

        # Clear the form and search box.
        self.clear_update_form()
        self.update_search_var.set("")

        # Show a success message.
        self.update_status.config(text=f'Book {book["id"]} updated successfully!')
        messagebox.showinfo("Book Updated", f'Book {book["id"]} has been updated successfully.')

    # ==================================================
    # DELETE PAGE
    # ==================================================

    def create_delete_page(self):
        """Create the Delete Book page."""

        self.create_page_heading(self.delete_page, "DELETE BOOK", "Search for a book and remove it from the library.")

        # Create the book information form.
        self.delete_entries = self.create_book_form(self.delete_page)

        # Create the Delete button area.
        delete_actions = tk.Frame(self.delete_page, bg=BACKGROUND)
        delete_actions.pack(fill="x", padx=18, pady=(0, 5))

        # Create the Delete Book button.
        self.create_action_button(delete_actions, "Delete Book", self.delete_book).pack(fill="x")

        # Show an instruction message.
        self.delete_status = self.create_status_message(self.delete_page, "Search or select a book record below.")

        # Show the table title.
        self.label(self.delete_page, "BOOK RECORDS", 11, True).pack(anchor="w", padx=20, pady=(5, 5))

        # Create the Book ID search bar.
        self.delete_search_var = self.create_search_bar(self.delete_page, self.search_delete_book)

        # Create the Delete table.
        self.delete_tree = self.create_book_table(self.delete_page)

        # Allow users to select a book from the table.
        self.delete_tree.bind("<<TreeviewSelect>>", self.select_delete_registration)

    # ---------- SEARCH DELETE BOOK ----------
    def search_delete_book(self):
        """Find a book by its ID on the Delete page."""

        book_id = self.delete_search_var.get().strip().upper()

        # Show all books if the search box is empty.
        if not book_id:
            self.refresh_table(self.delete_tree)
            self.clear_delete_form()
            self.delete_status.config(text="All book records displayed.")
            return

        # Find the book with the matching ID.
        matches = [book for book in self.data["books"] if book["id"].upper() == book_id]

        # Show the search results in the table.
        self.refresh_table(self.delete_tree, matches)

        # Clear the old information in the form.
        self.clear_delete_form()

        # Show the search result message.
        if matches:
            self.delete_status.config(text=f"Book {book_id} found. Select the record below.")
        else:
            self.delete_status.config(text="No matching book record found.")

    # ---------- SELECT DELETE REGISTRATION ----------
    def select_delete_registration(self, event=None):
        """Show the selected book information in the Delete form."""

        selected = self.delete_tree.selection()

        if not selected:
            return

        # Get the information from the selected table row.
        values = self.delete_tree.item(selected[0], "values")

        # Show the selected Book ID.
        id_entry = self.delete_entries["id"]
        id_entry.configure(state="normal")
        id_entry.delete(0, tk.END)
        id_entry.insert(0, values[0])
        id_entry.configure(state="readonly")

        # Show the selected title, author and category.
        for key, value in zip(("title", "author", "category"), values[1:4]):
            entry = self.delete_entries[key]
            entry.delete(0, tk.END)
            entry.insert(0, value)

        # Tell users that the book is selected.
        self.delete_status.config(text=f"Book {values[0]} selected. You can now delete this book.")

    # ---------- CLEAR DELETE FORM ----------
    def clear_delete_form(self):
        """Clear all input boxes on the Delete page."""

        # Clear every input box.
        for entry in self.delete_entries.values():
            entry.configure(state="normal")
            entry.delete(0, tk.END)

        # Make the Book ID box read only again.
        self.delete_entries["id"].configure(state="readonly")

    # ---------- DELETE BOOK ----------
    def delete_book(self):
        """Remove the selected book from the library."""

        # Get the selected book from the table.
        book = self.selected_registration_book(self.delete_tree)

        if book is None:
            return

        # Do not allow users to delete a borrowed book.
        if book["status"] == "Borrowed":
            messagebox.showwarning("Book Borrowed", "A borrowed book cannot be deleted. Please return it first.")
            return

        # Ask users to confirm before deleting.
        if not messagebox.askyesno("Confirm Delete", f'Are you sure you want to delete Book {book["id"]}?'):
            return

        # Find the position of the book in the list.
        index = self.data["books"].index(book)

        # Remove the book from the list.
        self.data["books"].pop(index)

        # Save the updated book list.
        if not self.save_data():
            self.data["books"].insert(index, book)
            return

        # Keep the deleted Book ID for the message.
        deleted_id = book["id"]

        # Refresh all book records tables.
        self.refresh_all_tables()

        # Clear the form and search box.
        self.clear_delete_form()
        self.delete_search_var.set("")

        # Show a success message.
        self.delete_status.config(text=f"Book {deleted_id} deleted successfully!")
        messagebox.showinfo("Book Deleted", f"Book {deleted_id} has been deleted successfully.")

    # ==================================================
    # VIEW ALL PAGE
    # ==================================================

    def create_view_page(self):
        """Create the View All page."""

        self.create_page_heading(self.view_page, "BOOK RECORDS", "View all registered books in the library.")

        # Create the table to show all book records.
        self.reg_tree = self.create_book_table(self.view_page)

        # Show a message below the table.
        self.view_status = self.create_status_message(self.view_page, "All book records are displayed above.")

    # ==================================================
    # COMMON FUNCTIONS
    # ==================================================

    # ---------- SELECTED REGISTRATION BOOK ----------
    def selected_registration_book(self, tree):
        """Get the book selected by the user."""

        selected = tree.selection()

        # Check whether the user selected a book.
        if not selected:
            messagebox.showwarning("Select Book", "Please select a book from the table first.")
            return None

        # Get the Book ID from the selected row.
        book_id = tree.item(selected[0], "values")[0]

        # Find the book using its ID.
        book = self.book_by_id(book_id)

        # Check whether the book exists.
        if book is None:
            messagebox.showerror("Book Not Found", "The selected book could not be found.")
            return None

        return book

    # ---------- REFRESH TABLE ----------
    def refresh_table(self, tree, books=None):
        """Update the table with the latest book information."""

        # Show all books if no book list is given.
        if books is None:
            books = self.data["books"]

        # Remove all old rows from the table.
        for item in tree.get_children():
            tree.delete(item)

        # Get the information for each book.
        for index, row in enumerate(self.book_rows(books)):

            # Choose a colour for each row.
            tag = "evenrow" if index % 2 == 0 else "oddrow"

            # Add the book information to the table.
            tree.insert("", "end", values=row, tags=(tag,))

        # Update the table display.
        tree.update_idletasks()

    # ---------- REFRESH ALL TABLES ----------
    def refresh_all_tables(self):
        """Update all three book records tables."""

        # Refresh the Update, Delete and View All tables.
        self.refresh_table(self.update_tree)
        self.refresh_table(self.delete_tree)
        self.refresh_table(self.reg_tree)