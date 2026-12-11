""" LibraryInventoryModule: user-interface and operations for this library module. 
    developed by: Bey Xuan En
"""

from library_common import *

class LibraryInventoryModule:
            
            # Find the latest loan that has not been returned.
            def latest_loan_for_book(self, book_id):
                """Return the latest active loan for the given Book ID."""

                # Check borrowing records from the last record to the first.
                for loan in reversed(self.data["loans"]):

                    # Match the Book ID and check that the book has not been returned.
                    if loan.get("book_id") == book_id and not loan.get("returned_at"):
                        return loan

                # Return None if no active loan is found.
                return None
        
            # Sum earlier payments so the same loan is not counted as unpaid twice.
            def loan_total_paid(self, loan):
                """Read the amount previously paid for this specific loan record."""
                payments = loan.get("fine_payments", [])
                if payments:
                    # Use Decimal to avoid floating-point errors in money calculations.
                    return sum((Decimal(str(payment.get("amount", "0"))) 
                                for payment in payments), Decimal("0"))
                if loan.get("payment_status") == "Paid":
                    return Decimal(str(loan.get("fine", "0")))
                return Decimal("0")
        
            # Calculate the original fine and how much remains outstanding.
            def loan_balance(self, loan):
                """Calculate overdue days, total assessed fine and unpaid balance.
        
                Active borrowing is evaluated against today's date. Returned loans
                use their recorded final fine, avoiding a growing fine after return.
                """
                if loan.get("returned_at"):
                    days = int(loan.get("overdue_days", 0))
                    assessed = Decimal(str(loan.get("fine", "0")))
                else:
                    try:
                        days, assessed = calculate_fine(
                            loan["due_at"], datetime.now().astimezone().isoformat()
                        )
                    except (ValueError, KeyError):
                        days, assessed = 0, Decimal("0")
                
                # Never show a negative outstanding amount after a payment.
                outstanding = max(Decimal("0"), assessed - self.loan_total_paid(loan))
                return days, assessed, outstanding
        
            # STEP 1: Open the inventory page and display the Search / Show controls.
            # STEP 2: Build the three-column, read-only Book Details area.
            # STEP 3: Build the scrollable Book Inventory table and display book records.
            def show_inventory(self):
                """Show registered books and an inline, read-only Book Details section."""
                self.new_page("LIBRARY INVENTORY MANAGEMENT",
                              "View registered books, availability, borrowing and overdue details.")
        
                controls = self.section("INVENTORY FILTER")
                self.label(controls, "Search Book ID:").pack(side="left")
                self.inventory_search_entry = tk.Entry(controls, width=14, font=("Arial", 15), relief="solid", bd=1)
                self.inventory_search_entry.pack(side="left", padx=(7, 4))
                self.button(controls, "Search", self.search_inventory_by_id).pack(
                    side="left", padx=(0, 16)
                )
        
                self.label(controls, "Show:").pack(side="left")
                self.inventory_filter = ttk.Combobox(
                    # Prevent users from typing custom filter options.
                    controls, values=("All Books", "Available", "Borrowed", "Overdue"),
                    state="readonly", width=18
                )
                self.inventory_filter.set("All Books")
                self.inventory_filter.pack(side="left", padx=(7, 0))
                # Automatically filter books when the dropdown selection changes.
                self.inventory_filter.bind("<<ComboboxSelected>>", self.filter_inventory)
                self.button(controls, "View Details", self.show_book_details).pack(side="right")
        
        
                details_frame = tk.LabelFrame(
                    self.content, text="SELECTED BOOK DETAILS (VIEW ONLY)",
                    bg=WHITE, fg=NAVY, font=("Arial", 13, "bold"),
                    padx=15, pady=12
                )
                details_frame.pack(side="bottom", fill="both", expand=True, pady=(0, 4))

                # Allocate more vertical space for book details.
                details_frame.rowconfigure(0, weight=1, minsize=150)

                # Use three frames so book, borrowing and fine information align neatly.
                self.detail_frames = []
                for column in range(3):
                    frame = tk.Frame(details_frame, bg=WHITE, padx=8, pady=8)
                    frame.grid(row=0, column=column, sticky="nsew", padx=5)
                    details_frame.columnconfigure(column, weight=1, uniform="details")
                    self.detail_frames.append(frame)
        
                # The Treeview shows the shared book records without editing them.
                records = self.section("BOOK INVENTORY RECORDS", expand=False)
                self.inventory_tree = self.table(
                    records, ("ID", "Title", "Author", "Category", "Status", "Borrower")
                )
                self.inventory_tree.configure(height=5)
                self.filter_inventory()
        
            # Clear and rebuild the three detail columns when a new book is selected.
            def display_detail_columns(self, headings, rows_by_column):
                """Build aligned, left-justified details in three separate columns.
        
                rows_by_column holds a list of (label, value) pairs for each column.
                The columns are rebuilt when a different book is selected.
                """
                # Process each frame together with its heading and information.
                for frame, heading, rows in zip(self.detail_frames, headings, rows_by_column):

                    # Clear old details before showing the currently selected book.
                    for child in frame.winfo_children():
                        child.destroy()
        
                    tk.Label(frame, text=heading, bg=WHITE, fg=NAVY,
                             font=("Arial", 11, "bold"), anchor="w").pack(
                                 fill="x", pady=(0, 8))
                    
                    
                    # Highlight overdue fine values in red.
                    for label, value in rows:
                        if heading == "FINE INFORMATION" and label in (
                            "Overdue", "Total Fine", "Outstanding Fine", "Payment"
                        ):
                            row_frame = tk.Frame(frame, bg=WHITE)
                            row_frame.pack(fill="x", anchor="w", pady=3)

                            tk.Label(row_frame, text=f"{label}: ",
                                    bg=WHITE, fg=NAVY,
                                    font=("Arial", 11)).pack(side="left")

                            tk.Label(row_frame, text=str(value),
                                    bg=WHITE, fg="#DC2626",
                                    font=("Arial", 11, "bold")).pack(side="left")

                        else:
                            text = f"{label}: {value}" if label else str(value)
                            tk.Label(frame, text=text, bg=WHITE, fg=NAVY,
                                    font=("Arial", 11), anchor="w", justify="left",
                                    wraplength=230).pack(fill="x", anchor="w", pady=3)
                    
        
            # STEP 1: Read and standardise the entered Book ID.
            # STEP 2: Find only that exact ID in the registered book list.
            # STEP 3: Show its row, or tell the user if it cannot be found.
            def search_inventory_by_id(self):
                """Search for one exact Book ID; do not search titles or authors."""

                # Remove extra spaces and normalise letters for easier ID matching.
                book_id = self.inventory_search_entry.get().strip().upper()
                if not book_id:
                    messagebox.showwarning("Book ID Required", "Please enter a Book ID.")
                    return

                # Reset the filter when searching by Book ID.
                self.inventory_filter.set("All Books")
                
                # Create a list containing only books with the matching ID.
                matching_books = [book for book in self.data["books"]
                                  if book["id"].upper() == book_id]
                self.fill(self.inventory_tree, self.book_rows(matching_books))
                self.display_detail_columns(
                    ["BOOK INFORMATION", "BORROWING INFORMATION", "FINE INFORMATION"],
                    [[("", "Select a book and click View Details.")], [], []]
                )
                if matching_books:

                    # Select the only matching row so View Details is ready to use.
                    # Get the first row from the search result.
                    row = self.inventory_tree.get_children()[0]

                    # Highlight the matching row.
                    self.inventory_tree.selection_set(row)

                    # Set focus to the matching row.
                    self.inventory_tree.focus(row)

                    # Scroll to make sure the selected row is visible.
                    self.inventory_tree.see(row)
                else:
                    messagebox.showinfo("Not Found", f"No book found with ID {book_id}.")
        
            # Filter All Books / Available / Borrowed / Overdue independently from ID search.
            # Allow this function to be called directly or by a Tkinter event.
            def filter_inventory(self, event=None):
                """Show the selected availability group without requiring a Search."""

                # Choosing Show resets the previous Book ID search.
                self.inventory_search_entry.delete(0, tk.END)
                choice = self.inventory_filter.get()

                # Use the same overdue rule as Module 5 without changing book status.
                if choice == "Overdue":
                    selected = self.summary_overdue_books()
                else:
                    # Include all books or only books matching the selected status.
                    selected = [book for book in self.data["books"]
                                if choice == "All Books" or book["status"] == choice]
                
                self.fill(self.inventory_tree, self.book_rows(selected))
                self.display_detail_columns(
                    ["BOOK INFORMATION", "BORROWING INFORMATION", "FINE INFORMATION"],
                    [[("", "Select a book and click View Details.")], [], []]
                )
        
            # STEP 1: Read the selected book from the inventory table.
            # STEP 2: Show book identification fields on the LEFT.
            # STEP 3: Show CURRENT loan and expected return on the MIDDLE.
            # STEP 4: Show any overdue fine on the RIGHT (view-only).
            def show_book_details(self):
                """Show the selected book's information in LEFT / MIDDLE / RIGHT areas.
        
                - Book fields always appear in the left column.
                - Current borrowing and expected return date appear in the middle.
                - Fine status and amounts appear on the right only when relevant.
                - Previous borrowers are not shown once the book is available.
                """
                selected = self.inventory_tree.selection()
                if not selected:
                    self.display_detail_columns(
                        ["BOOK INFORMATION", "BORROWING INFORMATION", "FINE INFORMATION"],
                        [[("", "Please select a book first.")], [], []]
                    )
                    return

                # Retrieve the Book ID from the first column of the selected row.
                book_id = self.inventory_tree.item(selected[0], "values")[0]
                book = self.book_by_id(book_id)
                if book is None:
                    self.display_detail_columns(
                        ["BOOK INFORMATION", "BORROWING INFORMATION", "FINE INFORMATION"],
                        [[("", "Book not found.")], [], []]
                    )
                    return
        
                # LEFT COLUMN: basic registered book information.
                left = [
                    ("Book ID", book["id"]),
                    ("Title", book["title"]),
                    ("Author", book["author"]),
                    ("Category", book["category"]),
                ]
        
                # MIDDLE COLUMN: current borrowing information only.
                middle = [("Book Status", book["status"])]
                right = []
        
                if book["status"] == "Available":
                    
                    # Hide previous borrowers, past due dates and old fines for privacy.
                    middle.append(("Current Borrower", "None"))
                else:
                    # Find the current active loan for the selected book.
                    active_loan = self.latest_loan_for_book(book_id)

                    # Use book data first, then loan data if information is missing.
                    borrower = (book.get("borrower") or
                                (active_loan.get("borrower", "") if active_loan else "")
                                or "None")
                    borrowed_at = (str(book.get("borrowed_at", "")) or
                                   (str(active_loan.get("borrowed_at", ""))
                                    if active_loan else ""))
                    due_at = (str(book.get("due_at", "")) or
                              (str(active_loan.get("due_at", ""))
                               if active_loan else ""))
        
                    # If the due date is missing, calculate it using the configured loan period.
                    if not due_at and borrowed_at:
                        try:
                            due_at = (datetime.fromisoformat(borrowed_at) +
                                      timedelta(days=LOAN_DAYS)).isoformat()
                        except ValueError:
                            pass

                    # Add borrowing details and display only the date using [:10].
                    middle.extend([
                        ("Current Borrower", borrower),
                        ("Borrow Date", borrowed_at[:10] if borrowed_at else "Not recorded"),
                        ("Expected Return", due_at[:10] if due_at else "Not recorded"),
                    ])
        
                    # RIGHT COLUMN: overdue days, fine amounts and payment status.
                    # These are read-only: all payment actions belong to Module 3.
                    if active_loan:
                        overdue_days, total_fine, outstanding = self.loan_balance(active_loan)
                    else:
                        try:
                            overdue_days, total_fine = calculate_fine(
                                due_at, datetime.now().astimezone().isoformat())
                        except (ValueError, TypeError):
                            overdue_days, total_fine = 0, Decimal("0")
                        outstanding = total_fine
        
                    # Display fine amounts only when a charge actually exists.
                    if total_fine > 0:
                        # Determine payment status based on the remaining unpaid fine.
                        payment_status = "Unpaid" if outstanding > 0 else "Paid"
                        right = [
                            ("Overdue", f"{overdue_days} day(s)"),
                            ("Total Fine", f"RM{total_fine:.2f}"),
                            ("Outstanding Fine", f"RM{outstanding:.2f}"),
                            ("Payment", payment_status),
                        ]
                    else:
                        right = [("Fine", "No fine (RM0.00)")]
        
                self.display_detail_columns(
                    ["BOOK INFORMATION", "BORROWING INFORMATION", "FINE INFORMATION"],
                    [left, middle, right]
                )