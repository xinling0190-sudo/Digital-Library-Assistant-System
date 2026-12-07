""" LibraryInventoryModule: user-interface and operations for this library module. 
    developed by: Bey Xuan En
"""
from library_common import *

class LibraryInventoryModule:
        def show_inventory(self):
            """Show the inventory table and an INLINE details panel, without pop-up windows."""
            self.new_page("LIBRARY INVENTORY MANAGEMENT", "View all registered books and their status.")

            # The filter controls remain at the top of the right-side page.
            controls = self.section("INVENTORY FILTER")
            self.label(controls, "Show:").pack(side="left")
            self.inventory_filter = ttk.Combobox(
                controls, values=("All Books", "Available", "Borrowed"),
                state="readonly", width=19
            )

            self.inventory_filter.set("All Books")
            self.inventory_filter.pack(side="left", padx=10)
            self.inventory_filter.bind("<<ComboboxSelected>>", self.filter_inventory)
            self.button(controls, "View Details", self.show_book_details).pack(side="right")

            # IMPORTANT: reserve a fixed place for details at the bottom FIRST.
            # This keeps details visible while the table uses only the remaining space.
            details_frame = tk.LabelFrame(
                self.content, text="SELECTED BOOK DETAILS", bg=WHITE, fg=NAVY,
                font=("Arial", 9, "bold"), padx=12, pady=7
            )

            details_frame.pack(side="bottom", fill="x", pady=(0, 4))

            # A StringVar makes it easy to change the text without rebuilding the page.
            self.inventory_details = tk.StringVar(
                value="Select a book in the table, then click View Details."
            )

            tk.Label(
                details_frame, textvariable=self.inventory_details,
                bg=WHITE, fg=NAVY, font=("Arial", 9), anchor="w",
                justify="left", wraplength=800
            ).pack(fill="x")

            # The Treeview is above the details section and expands to fill free space.
            records = self.section("BOOK INVENTORY RECORDS", expand=True)
            self.inventory_tree = self.table(
                records, ("ID", "Title", "Author", "Category", "Status", "Borrower")
            )
            self.filter_inventory()

        def filter_inventory(self, event=None):
            """Show books matching the filter and clear old selection details."""
            choice = self.inventory_filter.get()
            selected = [b for b in self.data["books"] if
                        choice == "All Books" or b["status"] == choice]
            self.fill(self.inventory_tree, self.book_rows(selected))

            # The previous selected row may disappear when the filter changes.
            self.inventory_details.set("Select a book in the table, then click View Details.")

        def show_book_details(self):
            """Display selected book information BELOW the inventory table, not in a pop-up."""
            selected = self.inventory_tree.selection()

            if not selected:
                self.inventory_details.set("Please select a book from the table first.")
                return

            book_id = self.inventory_tree.item(selected[0], "values")[0]
            book = self.book_by_id(book_id)
            
            if book is None:
                self.inventory_details.set("This book could not be found in the records.")
                return

            # Read from the shared book dictionary so dates and status are current.
            # Two lines keep the details area compact on a laptop display.
            details = (
                f'Book ID: {book["id"]}    |    Title: {book["title"]}\n'
                f'Author: {book["author"]}    |    Category: {book["category"]}\n'
                f'Status: {book["status"]}    |    Borrower: {book.get("borrower", "") or "None"}\n'
                f'Borrowed At: {book.get("borrowed_at", "") or "—"}    |    '
                f'Due Date: {book.get("due_at", "")[:10] or "—"}'
            )
            # The label updates immediately; there is no messagebox.showinfo call.
            self.inventory_details.set(details)
