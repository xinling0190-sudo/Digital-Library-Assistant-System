""" BookReturnModule: user-interface and operations for this library module. 
    developed by: Lee Xin Ling
"""
from library_common import *

class BookReturnModule:
        def show_return(self):
            """Show borrowed books and a Return button to process cash fine payments."""
            self.new_page("BOOK RETURN MANAGEMENT", "Late fee: RM0.50 per overdue day after 14 days.")

            form = self.section("RETURN A BOOK")

            self.label(form, "Book ID (e.g. M01):").pack(side="left")
            self.return_id = tk.Entry(form, font=("Arial", 15), width=20, relief="solid", bd=1)
            self.return_id.pack(side="left", padx=10)
            self.button(form, "Return Book", self.return_book).pack(side="left")

            records = self.section("CURRENTLY BORROWED BOOKS", expand=True)

            self.return_tree = self.table(records, ("ID", "Title", "Borrower", "Borrowed At", "Due Date"),
                                          widths=(80, 160, 125, 170, 145))
            
            self.refresh_return_list()
            self.return_tree.bind("<<TreeviewSelect>>", self.select_return_book)

        def select_return_book(self, event=None):
            """Copy the selected borrowed Book ID into the Return input field."""
            chosen = self.return_tree.selection()

            if chosen:
                book_id = self.return_tree.item(chosen[0], "values")[0]
                self.return_id.delete(0, tk.END)
                self.return_id.insert(0, book_id)

        def refresh_return_list(self):
            """Show only books whose current status is Borrowed."""
            rows = [(b["id"], b["title"], b["borrower"],
                     b["borrowed_at"].replace("T", " ")[:16],
                     b["due_at"][:10]) for b in self.data["books"]
                    if b["status"] == "Borrowed"]
            
            self.fill(self.return_tree, rows)

        def return_book(self):
            """Calculate fine; ask for cash if overdue, then finalize the book return."""
            book_id = self.return_id.get().strip().upper()
            book = self.book_by_id(book_id)

            if not book:
                messagebox.showerror("Not Found", "This Book ID is not registered.")
                return
            
            if book["status"] != "Borrowed":
                messagebox.showwarning("Already Returned", "This book is not currently borrowed.")
                return
            
            now = datetime.now().astimezone()
            days, fine = calculate_fine(book["due_at"], now.isoformat())

            if fine > 0:
                self.ask_cash_payment(book, now, days, fine)

            elif messagebox.askyesno("Confirm Return", f"Return {book_id}?\nFine: RM0.00"):
                self.finalize_return(book, now, days, fine, Decimal("0"), Decimal("0"))

        def ask_cash_payment(self, book, now, days, fine):
            """Show a cash preview; staff must CONFIRM payment before clearing the fine.
            Entering an amount or clicking Calculate Change never changes book records.
            Payment is saved only after the staff ticks the received-cash confirmation.
            """
            dialog = tk.Toplevel(self.root)

            dialog.title("Fine Payment Confirmation")
            dialog.configure(bg=BACKGROUND)
            dialog.geometry("440x465")
            dialog.resizable(False, False)
            dialog.transient(self.root)
            dialog.grab_set()  # Prevent accidentally opening two payment dialogs.

            outer = tk.Frame(dialog, bg=WHITE, padx=18, pady=14)
            outer.pack(fill="both", expand=True, padx=12, pady=12)
            self.label(outer, "LIBRARY FINE PAYMENT", 14, True).pack(pady=(0, 8))
            self.label(outer, f'Book: {book["id"]}  |  Borrower: {book["borrower"]}').pack()
            self.label(outer, f"Overdue: {days} day(s)").pack(pady=3)
            self.label(outer, f"Fine to Pay: RM{fine:.2f}", 12, True).pack(pady=5)
            self.label(outer, "Cash Received (RM):").pack(anchor="w", pady=(7, 2))

            money_entry = tk.Entry(outer, font=("Arial", 12), relief="solid", bd=1)
            money_entry.pack(fill="x")
            money_entry.focus_set()

            # Changes in the amount invalidate any earlier payment confirmation.
            confirm_var = tk.BooleanVar(value=False)
            change_label = self.label(outer, "Enter cash and click CALCULATE CHANGE.", 9)
            change_label.pack(pady=7)
            ready = {"cash": None, "change": None}

            def calculate_change():
                """Calculate and DISPLAY the change, but do not take payment yet."""
                ready["cash"] = None
                ready["change"] = None

                confirm_var.set(False)

                try:
                    cash = Decimal(money_entry.get().strip())

                except InvalidOperation:
                    messagebox.showerror("Invalid Amount", "Enter a number such as 5 or 10.", parent=dialog)
                    return
                
                if not cash.is_finite() or cash < 0 or cash.as_tuple().exponent < -2:
                    messagebox.showerror("Invalid Amount", "Enter a valid RM amount with up to 2 decimals.", parent=dialog)
                    return
                
                if cash < fine:
                    change_label.config(text=f"Not enough cash. RM{fine - cash:.2f} more needed.")
                    return
                
                ready["cash"] = cash
                ready["change"] = cash - fine
                change_label.config(text=f"Cash RM{cash:.2f}  |  CHANGE RM{cash - fine:.2f}")

            def amount_edited(event=None):
                """Recalculate if user changes cash after preview; prevent stale confirmation."""
                ready["cash"] = None
                ready["change"] = None

                confirm_var.set(False)
                change_label.config(text="Cash changed. Click CALCULATE CHANGE again.")

            money_entry.bind("<KeyRelease>", amount_edited)
            self.button(outer, "CALCULATE CHANGE", calculate_change).pack(fill="x", pady=(2, 5))

            # An explicit acknowledgement is needed before a paid fine is cleared.
            checkbox = tk.Checkbutton(
                outer, text="I confirm the cash has been received.",
                variable=confirm_var, bg=WHITE, fg=NAVY, activebackground=WHITE,
                anchor="w", font=("Arial", 9)
            )
            checkbox.pack(fill="x", pady=(4, 3))

            def confirm_paid():
                """Commit once: save PAID status, clear balance, and record the return."""
                cash, change = ready["cash"], ready["change"]

                if cash is None:
                    messagebox.showwarning("Calculate First", "Click CALCULATE CHANGE first.", parent=dialog)
                    return
                
                if not confirm_var.get():
                    messagebox.showwarning("Confirmation Required", "Tick the box after receiving the cash.", parent=dialog)
                    return
                
                if not messagebox.askyesno(
                    "Confirm Payment",
                    f"Fine: RM{fine:.2f}\nCash: RM{cash:.2f}\n"
                    f"Change: RM{change:.2f}\n\nMark fine as PAID and clear its balance?",
                    parent=dialog
                ):
                    return
                
                paid_at = datetime.now().astimezone()

                if self.finalize_return(book, paid_at, days, fine, cash, change):
                    dialog.destroy()
                    self.show_payment_receipt(book["id"], book["title"], fine, cash, change, paid_at)

            self.button(outer, "CONFIRM PAID & CLEAR FINE", confirm_paid).pack(fill="x", pady=3)
            self.button(outer, "CANCEL", dialog.destroy, bg=BLUE_LIGHT).pack(fill="x", pady=3)

        def show_payment_receipt(self, book_id, title, fine, cash, change, paid_at):
            """Give staff clear proof that the fine has been paid and the balance is zero."""
            receipt = tk.Toplevel(self.root)
            receipt.title("Payment Receipt - Paid")
            receipt.configure(bg=BACKGROUND)
            receipt.geometry("390x365")
            receipt.resizable(False, False)
            receipt.transient(self.root)

            box = tk.Frame(receipt, bg=WHITE, padx=22, pady=18)
            box.pack(fill="both", expand=True, padx=12, pady=12)
            self.label(box, "LIBRARY PAYMENT RECEIPT", 14, True).pack(pady=(0, 8))

            for item in (
                f"Book ID: {book_id}", f"Title: {title}",
                f"Payment Date: {paid_at:%d/%m/%Y %I:%M %p}",
                f"Fine: RM{fine:.2f}", f"Cash Received: RM{cash:.2f}",
                f"Change: RM{change:.2f}", "Payment Status: PAID",
                "Outstanding Fine: RM0.00", "Book Status: Available"
            ):
                self.label(box, item, 10, item.startswith("Payment Status")).pack(pady=2)

            self.button(box, "CLOSE RECEIPT", receipt.destroy).pack(fill="x", pady=(10, 0))

        def finalize_return(self, book, now, days, fine, cash, change):
            """Save payment history and return the book; never erase original fine amounts."""
            old_book = book.copy()

            loan = next((l for l in reversed(self.data["loans"])
                         if l["book_id"] == book["id"] and not l.get("returned_at")), None)
            
            if loan is None:
                messagebox.showerror("Loan Record", "Active borrowing record is missing.")
                return False
            
            old_loan = loan.copy()

            loan.update({"returned_at": now.isoformat(timespec="seconds"),
                         "overdue_days": days, "fine": f"{fine:.2f}",
                         "cash_received": f"{cash:.2f}", "change": f"{change:.2f}",
                         "payment_status": "Paid" if fine else "No Fine",
                         "outstanding_fine": "0.00",
                         "paid_at": now.isoformat(timespec="seconds") if fine else ""})
            
            book.update({"status": "Available", "borrower": "", "borrowed_at": "", "due_at": ""})

            if not self.save_data():
                loan.update(old_loan)
                book.update(old_book)
                return False
            
            self.return_id.delete(0, tk.END)
            self.refresh_return_list()
            
            if fine == 0:
                messagebox.showinfo("Return Completed", f'Returned {book["id"]}.\nNo fine required.')
            return True
