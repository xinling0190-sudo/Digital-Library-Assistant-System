""" BookBorrowingModule: user-interface and operations for this library module. 
    developed by: Lee Xin Ling
"""
from library_common import *

class BookBorrowingModule:
        def show_borrowing(self):
            """Show searchable book records as four-column cards."""
            self.new_page("BOOK SEARCH & BORROWING", "Borrow Date & Time are added automatically.")

            form = self.section("SEARCH BOOKS")

            self.label(form, "Book ID / Title / Author:").pack(anchor="w")
            self.search_entry = tk.Entry(form, font=("Arial", 15), relief="solid", bd=1)
            self.search_entry.pack(side="left", fill="x", expand=True, pady=5)
            self.button(form, "Search", self.search_books).pack(side="right", padx=(8, 0))

            records = self.section("SEARCH RESULTS", expand=True)

            holder = tk.Frame(records, bg=WHITE)
            holder.pack(fill="both", expand=True)

            self.book_cards_canvas = tk.Canvas(holder, bg=WHITE, highlightthickness=0)
            scrollbar = ttk.Scrollbar(holder, orient="vertical",
                                      command=self.book_cards_canvas.yview)
            self.book_cards_canvas.configure(yscrollcommand=scrollbar.set)
            self.book_cards_canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

            self.book_cards = tk.Frame(self.book_cards_canvas, bg=WHITE)
            self.book_cards_window = self.book_cards_canvas.create_window(
                (0, 0), window=self.book_cards, anchor="nw"
            )

            self.book_cards.bind("<Configure>", self._resize_card_canvas)
            self.book_cards_canvas.bind("<Configure>", self._resize_card_canvas)
            self.root.bind_all(
                "<MouseWheel>",
                lambda event: self.book_cards_canvas.yview_scroll(
                    int(-1 * (event.delta / 120)), "units"
                )
            )

            self.search_books()

        def _resize_card_canvas(self, event=None):
            """Keep the cards inside the scrollable canvas and update scroll height."""
            canvas_width = self.book_cards_canvas.winfo_width()
            if canvas_width > 1:
                self.book_cards_canvas.itemconfigure(
                    self.book_cards_window, width=canvas_width
                )
            self.book_cards_canvas.configure(
                scrollregion=self.book_cards_canvas.bbox("all")
            )

        def display_book_cards(self, books):
            """Arrange book cards in rows of four, with status and borrow actions."""
            for child in self.book_cards.winfo_children():
                child.destroy()

            if not books:
                self.label(
                    self.book_cards, "No books found.", 12
                ).grid(row=0, column=0, columnspan=4, pady=24)
                self.book_cards_canvas.configure(scrollregion=(0, 0, 0, 80))
                return

            for column in range(4):
                self.book_cards.columnconfigure(column, weight=1, uniform="bookcard")

            for index, book in enumerate(books):
                row, column = divmod(index, 4)
                card = tk.Frame(
                    self.book_cards,
                    bg=WHITE,
                    highlightbackground="#D5DEE8",
                    highlightthickness=1,
                    padx=12,
                    pady=11
                )
                card.grid(row=row, column=column, padx=6, pady=6,
                          sticky="nsew")

                tk.Label(
                    card,
                    text=book["title"],
                    bg=WHITE,
                    fg=NAVY,
                    font=("Georgia", 12, "bold"),
                    wraplength=170,
                    justify="left",
                    anchor="w"
                ).pack(fill="x")

                self.label(card, f"ID: {book['id']}", 9).pack(
                    anchor="w", pady=(7, 1)
                )
                self.label(card, f"Author: {book['author']}", 9).pack(
                    anchor="w", pady=1
                )
                self.label(card, f"Category: {book['category']}", 9).pack(
                    anchor="w", pady=(1, 7)
                )

                status = book["status"]
                status_color = "#16843B" if status == "Available" else "#C62828"
                bottom = tk.Frame(card, bg=WHITE)
                bottom.pack(side="bottom", fill="x")

                tk.Label(
                    bottom,
                    text=status,
                    bg=WHITE,
                    fg=status_color,
                    font=("Georgia", 10, "bold")
                ).pack(anchor="w", pady=(0, 8))

                if status == "Available":
                    tk.Button(
                        bottom,
                        text="Borrow",
                        command=lambda book_id=book["id"]: self.open_borrow_page(book_id),
                        bg=BLUE,
                        fg=WHITE,
                        activebackground=SIDEBAR_HOVER,
                        activeforeground=WHITE,
                        font=("Georgia", 10, "bold"),
                        relief="flat",
                        bd=0,
                        padx=10,
                        pady=7,
                        cursor="hand2"
                    ).pack(fill="x")

            self.book_cards.update_idletasks()
            self.book_cards_canvas.configure(
                scrollregion=self.book_cards_canvas.bbox("all")
            )

        def search_books(self):
            """Match Book ID, Title or Author without case sensitivity."""
            text = self.search_entry.get().strip().lower()
            found = [book for book in self.data["books"] if
                     text in book["id"].lower() or text in book["title"].lower()
                     or text in book["author"].lower()]

            self.display_book_cards(found)

        def open_borrow_page(self, book_id):
            """Open a borrowing page for the selected available book."""
            book = self.book_by_id(book_id)

            # Check if the book exists and is available for borrowing
            if not book:
                messagebox.showerror("Not Found", "This book could not be found.")
                return

            # Check if the book is already borrowed
            if book["status"] != "Available":
                messagebox.showwarning(
                    "Not Available", "This book is already borrowed."
                )
                self.search_books()
                return

            # Calculate borrow time and due time
            borrow_time = datetime.now().astimezone()
            due_time = borrow_time + timedelta(days=LOAN_DAYS)

            dialog = tk.Toplevel(self.root)
            dialog.title("Borrow Book")
            dialog.configure(bg=BACKGROUND)
            dialog.geometry("430x560")
            dialog.resizable(False, False)
            dialog.transient(self.root)
            dialog.grab_set()

            box = tk.Frame(dialog, bg=WHITE, padx=22, pady=18)
            box.pack(fill="both", expand=True, padx=12, pady=12)

            actions = tk.Frame(box, bg=WHITE)
            actions.pack(side="bottom", fill="x", pady=(8, 0))

            self.label(box, "BORROW BOOK", 16, True).pack(pady=(0, 12))
            self.label(box, f"Book ID: {book['id']}", 11).pack(anchor="w", pady=3)
            self.label(box, f"Title: {book['title']}", 11).pack(anchor="w", pady=3)
            self.label(box, f"Author: {book['author']}", 11).pack(anchor="w", pady=3)
            self.label(box, f"Category: {book['category']}", 11).pack(anchor="w", pady=3)

            tk.Label(
                box,
                text="Available",
                bg=WHITE,
                fg="#16843B",
                font=("Georgia", 10, "bold")
            ).pack(anchor="w", pady=(8, 10))

            self.label(
                box,
                f"Borrow Time: {borrow_time:%d/%m/%Y %I:%M %p}",
                10
            ).pack(anchor="w", pady=2)
            self.label(
                box,
                f"Overdue Time: {due_time:%d/%m/%Y %I:%M %p}",
                10
            ).pack(anchor="w", pady=2)

            self.label(
                box,
                f"Loan Period: {LOAN_DAYS} days",
                10
            ).pack(anchor="w", pady=(2, 8))

            self.label(box, "Borrower Name:", 11).pack(
                anchor="w", pady=(4, 5)
            )

            borrower_entry = tk.Entry(
                box,
                font=("Arial", 12),
                relief="solid",
                bd=1,
                bg="white"
            )

            borrower_entry.pack(
                fill="x",
                pady=(0, 12),
                ipady=10
            )

            borrower_entry.focus_set()

            self.button(
                actions,
                "Borrow Book",
                lambda: self.borrow_book(book_id, borrower_entry, dialog)
            ).pack(fill="x", pady=(0, 6), ipady=2)
            
            self.button(
                actions, "Cancel", dialog.destroy, bg=BLUE_LIGHT
            ).pack(fill="x", ipady=2)

        def borrow_book(self, book_id, borrower_entry, dialog):
            """Record a borrowing for the selected book and save it."""
            borrower = borrower_entry.get().strip()

            if not borrower:
                messagebox.showwarning(
                    "Name Required", "Enter Borrower Name.", parent=dialog
                )
                return

            book = self.book_by_id(book_id)

            if book["status"] != "Available":
                messagebox.showwarning(
                    "Not Available", "This book is already borrowed.", parent=dialog
                )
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

            dialog.destroy()
            self.search_books()

            messagebox.showinfo("Borrowed", f"Book: {book_id}\nBorrowed: {now:%d/%m/%Y %I:%M %p}\n"
                                f"Due: {due:%d/%m/%Y}\nReturn within {LOAN_DAYS} days.")
