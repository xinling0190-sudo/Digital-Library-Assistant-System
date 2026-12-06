""" BookRegistrationModule: user-interface and operations for this library module. """
from library_common import *

class BookRegistrationModule:
        def show_registration(self):
            """Create a blue/white framed form to add, edit, search, view, delete books."""
            self.new_page("BOOK REGISTRATION", "Register and manage books in the library.")
            form = self.section("BOOK INFORMATION")
            self.book_id_var = tk.StringVar(value=f'M{self.data["next_book_number"]:02d}')
            self.book_entries = {}

            fields = [("Book ID (automatic)", "id"), ("Book Title", "title"),
                      ("Author", "author"), ("Category", "category")]
            
            for index, (label, key) in enumerate(fields):
                self.label(form, label + ":").grid(row=index, column=0, sticky="w", pady=3)
                entry = tk.Entry(form, font=("Arial", 10))
                entry.grid(row=index, column=1, sticky="ew", padx=(12, 0), pady=3)

                if key == "id":
                    entry.configure(textvariable=self.book_id_var, state="readonly",
                                    readonlybackground=BLUE_LIGHT)
                    
                self.book_entries[key] = entry

            form.columnconfigure(1, weight=1)

            # Reserve the bottom area FIRST so the expanding book table cannot
            # push Add / Update / Delete / Search / View All / Clear off-screen.
            # Packing side="bottom" before the table keeps every action clickable.

            actions = tk.Frame(self.content, bg=BACKGROUND)
            actions.pack(side="bottom", fill="x", pady=(4, 0))

            cmds = [("Add", self.add_book), ("Update", self.update_book),
                    ("Delete", self.delete_book), ("Search", self.search_registration),
                    ("View All", self.update_registration_table), ("Clear", self.clear_registration)]
            
            for i, (name, command) in enumerate(cmds):
                self.button(actions, name, command).grid(row=i // 3, column=i % 3,
                                                         sticky="ew", padx=3, pady=2)
                
            for col in range(3):
                actions.columnconfigure(col, weight=1)

            # The table now fills only the remaining space ABOVE the buttons.
            records = self.section("BOOK RECORDS", expand=True)
            self.reg_tree = self.table(records,
                                       ("ID", "Title", "Author", "Category", "Status", "Borrower"))
            self.update_registration_table()
            self.reg_tree.bind("<<TreeviewSelect>>", self.select_registration)

        def update_registration_table(self):
            """Display all book records in Module 1's table."""
            self.fill(self.reg_tree, self.book_rows(self.data["books"]))
            self.book_id_var.set(f'M{self.data["next_book_number"]:02d}')

        def clear_registration(self):
            """Clear inputs and show the next ID for a new registration."""
            for key in ("title", "author", "category"):
                self.book_entries[key].delete(0, tk.END)

            self.book_id_var.set(f'M{self.data["next_book_number"]:02d}')
            self.reg_tree.selection_remove(self.reg_tree.selection())

        def select_registration(self, event=None):
            """Load a selected record into the fields for updating/deleting."""
            selected = self.reg_tree.selection()

            if not selected:
                return
            
            record = self.reg_tree.item(selected[0], "values")
            self.book_id_var.set(record[0])

            for key, value in zip(("title", "author", "category"), record[1:4]):
                self.book_entries[key].delete(0, tk.END)
                self.book_entries[key].insert(0, value)

        def add_book(self):
            """Register a book with a sequential, automatic M01/M02/... ID."""
            values = {key: self.book_entries[key].get().strip() for key in ("title", "author", "category")}

            if not all(values.values()):
                messagebox.showwarning("Missing Details", "Enter Title, Author and Category.")
                return
            
            new_id = f'M{self.data["next_book_number"]:02d}'
            new_book = {"id": new_id, **values, "status": "Available", "borrower": "",
                        "borrowed_at": "", "due_at": ""}
            
            self.data["books"].append(new_book)
            self.data["next_book_number"] += 1

            if not self.save_data():
                self.data["books"].pop()
                self.data["next_book_number"] -= 1
                return
            
            self.clear_registration()
            self.update_registration_table()

            messagebox.showinfo("Registered", f"Book {new_id} has been registered.")

        def selected_book_id(self):
            """Return the selected registration row's ID, or None if unselected."""
            selected = self.reg_tree.selection()

            if not selected:
                messagebox.showwarning("Select Book", "Select a book from the table first.")
                return None
            
            return self.reg_tree.item(selected[0], "values")[0]
        
        def update_book(self):
            """Edit a selected book's details while leaving its permanent ID unchanged."""
            book_id = self.selected_book_id()

            if not book_id:
                return
            
            book = self.book_by_id(book_id)
            updated = {key: self.book_entries[key].get().strip()
                       for key in ("title", "author", "category")}
            
            if not all(updated.values()):
                messagebox.showwarning("Missing Details", "All book details are required.")
                return
            
            original = {key: book[key] for key in updated}
            book.update(updated)

            if not self.save_data():
                book.update(original)
                return
            
            self.update_registration_table()
            messagebox.showinfo("Updated", f"Book {book_id} updated.")

        def delete_book(self):
            """Delete only available books; borrowed books must first be returned."""
            book_id = self.selected_book_id()

            if not book_id:
                return
            
            book = self.book_by_id(book_id)

            if book["status"] == "Borrowed":
                messagebox.showwarning("Borrowed", "Cannot delete a currently borrowed book.")
                return
            
            if messagebox.askyesno("Confirm Delete", f"Delete book {book_id}?"):
                index = self.data["books"].index(book)
                self.data["books"].pop(index)

                if not self.save_data():
                    self.data["books"].insert(index, book)
                    return
                
                self.clear_registration()
                self.update_registration_table()

        def search_registration(self):
            """Search registration records using the title/author/category input fields."""
            terms = [self.book_entries[key].get().strip().lower()
                     for key in ("title", "author", "category")]
            
            selected = [book for book in self.data["books"] if all(
                not term or term in book[key].lower()
                for term, key in zip(terms, ("title", "author", "category")))]
            
            self.fill(self.reg_tree, self.book_rows(selected))
