""" BookBorrowingModule: user-interface and operations for this library module. 
    developed by: Lee Xin Ling
"""
from library_common import *

class BookBorrowingModule:
        def show_borrowing(self):
            """Let staff search books, enter borrower name, and borrow the selected book."""
            self.new_page("BOOK SEARCH & BORROWING", "Borrow Date & Time are added automatically.")

            form = self.section("SEARCH BOOKS")

            self.label(form, "Book ID / Title / Author:").pack(anchor="w")
            self.search_entry = tk.Entry(form, font=("Arial", 11), relief="solid", bd=1)
            self.search_entry.pack(side="left", fill="x", expand=True, pady=5)
            self.button(form, "Search", self.search_books).pack(side="right", padx=(8, 0))

            # Reserve space for the Borrower Name and Borrow button BEFORE
            # creating the expandable results table, preventing clipped controls.

            bottom = tk.LabelFrame(self.content, text="BORROWING DETAILS", bg=WHITE,
                                   fg=NAVY, font=("Arial", 9, "bold"), padx=9, pady=7)            
            bottom.pack(side="bottom", fill="x", pady=(5, 0))

            self.label(bottom, "Borrower Name:").pack(side="left")

            self.borrow_name = tk.Entry(bottom, font=("Arial", 10), relief="solid", bd=1)
            self.borrow_name.pack(side="left", fill="x", expand=True, padx=9)

            self.button(bottom, "Borrow Selected", self.borrow_book).pack(side="right")

            records = self.section("SEARCH RESULTS", expand=True)

            self.borrow_tree = self.table(records, ("ID", "Title", "Author", "Category", "Status", "Borrower"))
            
            self.fill(self.borrow_tree, self.book_rows(self.data["books"]))

        def search_books(self):
            """Match Book ID, Title or Author without case sensitivity."""
            text = self.search_entry.get().strip().lower()
            found = [book for book in self.data["books"] if
                     text in book["id"].lower() or text in book["title"].lower()
                     or text in book["author"].lower()]
            
            self.fill(self.borrow_tree, self.book_rows(found))

        def borrow_book(self):
            """Record who borrowed a book and automatically save borrowing/due dates."""
            selected = self.borrow_tree.selection()
            borrower = self.borrow_name.get().strip()

            if not selected:
                messagebox.showwarning("Book Required", "Select a book in the table.")
                return
            
            if not borrower:
                messagebox.showwarning("Name Required", "Enter Borrower Name.")
                return
            
            book_id = self.borrow_tree.item(selected[0], "values")[0]
            book = self.book_by_id(book_id)

            if book["status"] != "Available":
                messagebox.showwarning("Not Available", "This book is already borrowed.")
                return
            
            now = datetime.now().astimezone()
            due = now + timedelta(days=LOAN_DAYS)
            previous = book.copy()

            book.update({"status": "Borrowed", "borrower": borrower,
                         "borrowed_at": now.isoformat(timespec="seconds"),
                         "due_at": due.isoformat(timespec="seconds")})
            
            loan = {"book_id": book_id, "title": book["title"], "borrower": borrower,
                    "borrowed_at": book["borrowed_at"], "due_at": book["due_at"],
                    "returned_at": "", "overdue_days": 0, "fine": "0.00",
                    "cash_received": "0.00", "change": "0.00", "payment_status": "Not Due",
                    "outstanding_fine": "0.00", "paid_at": ""}
            
            self.data["loans"].append(loan)

            if not self.save_data():
                book.update(previous)
                self.data["loans"].pop()
                return
            
            self.search_books()
            self.borrow_name.delete(0, tk.END)
            
            messagebox.showinfo("Borrowed", f"Book: {book_id}\nBorrowed: {now:%d/%m/%Y %I:%M %p}\n"
                                f"Due: {due:%d/%m/%Y}\nReturn within {LOAN_DAYS} days.")
