""" BookReturnModule: user-interface and operations for this library module. 
    developed by: Lee Xin Ling
"""
from library_common import *

class BookReturnModule:
        def show_return(self):
            """Show borrowed books and a Return button to process returns."""
            # Create a new page for the Book Return Management module, with a title and a note about the late fee policy.
            self.new_page("BOOK RETURN MANAGEMENT", "Late fee: RM0.50 per overdue day after 14 days.")

            # Create a form for returning a book, with an input field for the Book ID and a button to initiate the return process.
            form = self.section("RETURN A BOOK")

            self.label(form, "Book ID (e.g. M01):").pack(side="left")
            self.return_id = tk.Entry(form, font=("Arial", 15), width=20, relief="solid", bd=1)
            self.return_id.pack(side="left", padx=10)
            self.button(form, "Return Book", self.return_book).pack(side="left")

            # Create a table to display the list of currently borrowed books, with columns for ID, Title, Borrower, Borrowed At, and Due Date.
            records = self.section("CURRENTLY BORROWED BOOKS", expand=True)

            self.return_tree = self.table(records, ("ID", "Title", "Borrower", "Borrowed At", "Due Date"),
                                          widths=(80, 160, 125, 170, 145))
            # Refresh the list of borrowed books to show only those that are currently borrowed, and bind a selection event to copy the selected Book ID into the Return input field.
            self.refresh_return_list()
            self.return_tree.bind("<<TreeviewSelect>>", self.select_return_book)

        def select_return_book(self, event=None):
            """Copy the selected borrowed Book ID into the Return input field."""
            chosen = self.return_tree.selection()

            # If a book is selected, retrieve its ID and insert it into the Return input field, replacing any existing text.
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
            # Sort the list of borrowed books by their due date in ascending order, so that the most overdue books appear first.
            self.fill(self.return_tree, rows)

        def return_book(self):
            """Calculate fine; ask for cash if overdue, then finalize the book return."""
            # Get the Book ID from the Return input field, convert it to uppercase, and look up the corresponding book record in the library data.
            book_id = self.return_id.get().strip().upper()
            book = self.book_by_id(book_id)

            # If the book is not found in the library data, show an error message and return early.
            if not book:
                messagebox.showerror("Not Found", "This Book ID is not registered.")
                return

            # If the book is not currently borrowed, show a warning message and return early.
            if book["status"] != "Borrowed":
                messagebox.showwarning("Already Returned", "This book is not currently borrowed.")
                return

            # Calculate the current date and time, then calculate the number of overdue days and the corresponding fine based on the book's due date.
            now = datetime.now().astimezone()
            days, fine = calculate_fine(book["due_at"], now.isoformat())

            # If there is a fine, prompt the staff to process a cash payment; otherwise, confirm the return without any fine.
            if fine > 0:
                self.ask_cash_payment(book, now, days, fine)

            elif messagebox.askyesno("Confirm Return", f"Return {book_id}?\nFine: RM0.00"):
                self.finalize_return(book, now, days, fine, Decimal("0"), Decimal("0"))

        def ask_cash_payment(self, book, now, days, fine):
            """Show a cash preview; staff must CONFIRM payment before clearing the fine.
            Entering an amount or clicking Calculate Change never changes book records.
            Payment is saved only after the staff ticks the received-cash confirmation.
            """
            # Create a modal dialog to prevent accidental double payment.
            dialog = tk.Toplevel(self.root)
    
            dialog.title("Fine Payment Confirmation")
            dialog.configure(bg=BACKGROUND)
            dialog.geometry("440x465")
            dialog.resizable(False, False)
            dialog.transient(self.root)
            dialog.grab_set()  # Prevent accidentally opening two payment dialogs.

            # Create a frame to hold the payment form and its labels.
            outer = tk.Frame(dialog, bg=WHITE, padx=18, pady=14)
            outer.pack(fill="both", expand=True, padx=12, pady=12)

            # Display the book and fine details, then ask for cash received.
            self.label(outer, "LIBRARY FINE PAYMENT", 14, True).pack(pady=(0, 8))
            self.label(outer, f'Book: {book["id"]}  |  Borrower: {book["borrower"]}').pack()
            self.label(outer, f"Overdue: {days} day(s)").pack(pady=3)
            self.label(outer, f"Fine to Pay: RM{fine:.2f}", 12, True).pack(pady=5)
            self.label(outer, "Cash Received (RM):").pack(anchor="w", pady=(7, 2))

            # Create an entry box for the staff to input the cash received from the borrower.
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

                # Validate the cash input: must be a finite decimal >= 0 with at most 2 decimal places.
                try:
                    cash = Decimal(money_entry.get().strip())

                except InvalidOperation:
                    messagebox.showerror("Invalid Amount", "Enter a number such as 5 or 10.", parent=dialog)
                    return

                if not cash.is_finite() or cash < 0 or cash.as_tuple().exponent < -2:
                    messagebox.showerror("Invalid Amount", "Enter a valid RM amount with up to 2 decimals.", parent=dialog)
                    return

                # Check if the cash is enough to cover the fine; if not, show how much more is needed.
                if cash < fine:
                    change_label.config(text=f"Not enough cash. RM{fine - cash:.2f} more needed.")
                    return

                # If the cash is valid and sufficient, calculate the change and display it.
                ready["cash"] = cash
                ready["change"] = cash - fine
                change_label.config(text=f"Cash RM{cash:.2f}  |  CHANGE RM{cash - fine:.2f}")

            def amount_edited(event=None):
                """Recalculate if user changes cash after preview; prevent stale confirmation."""
                ready["cash"] = None
                ready["change"] = None

                confirm_var.set(False)
                change_label.config(text="Cash changed. Click CALCULATE CHANGE again.")

            # Bind the cash entry box to recalculate change whenever the user types or deletes a character.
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

                # If the staff has not clicked CALCULATE CHANGE, warn them to do so first.
                if cash is None:
                    messagebox.showwarning("Calculate First", "Click CALCULATE CHANGE first.", parent=dialog)
                    return

                # If the staff has not ticked the confirmation box, warn them to do so before proceeding.
                if not confirm_var.get():
                    messagebox.showwarning("Confirmation Required", "Tick the box after receiving the cash.", parent=dialog)
                    return

                # If the staff has not confirmed the payment, ask them to confirm before finalizing the return.
                if not messagebox.askyesno(
                    "Confirm Payment",
                    f"Fine: RM{fine:.2f}\nCash: RM{cash:.2f}\n"
                    f"Change: RM{change:.2f}\n\nMark fine as PAID and clear its balance?",
                    parent=dialog
                ):
                    return

                # Record the current date and time as the payment timestamp.
                paid_at = datetime.now().astimezone()

                # If the payment is successfully finalized, close the dialog and show a receipt; otherwise, do nothing.
                if self.finalize_return(book, paid_at, days, fine, cash, change):
                    dialog.destroy()
                    self.show_payment_receipt(book["id"], book["title"], fine, cash, change, paid_at)

            # Add buttons for staff to confirm payment or cancel the operation.
            self.button(outer, "CONFIRM PAID & CLEAR FINE", confirm_paid).pack(fill="x", pady=3)
            self.button(outer, "CANCEL", dialog.destroy, bg=BLUE_LIGHT).pack(fill="x", pady=3)

        def show_payment_receipt(self, book_id, title, fine, cash, change, paid_at):
            """Give staff clear proof that the fine has been paid and the balance is zero."""
            # Create a modal dialog to display the payment receipt.
            receipt = tk.Toplevel(self.root)
            receipt.title("Payment Receipt - Paid")
            receipt.configure(bg=BACKGROUND)
            receipt.geometry("390x365")
            receipt.resizable(False, False)
            receipt.transient(self.root)

            # Create a frame to hold the receipt details and buttons.
            box = tk.Frame(receipt, bg=WHITE, padx=22, pady=18)
            box.pack(fill="both", expand=True, padx=12, pady=12)
            self.label(box, "LIBRARY PAYMENT RECEIPT", 14, True).pack(pady=(0, 8))

            # Display the payment receipt details in a clear format
            for item in (
                f"Book ID: {book_id}", f"Title: {title}",
                f"Payment Date: {paid_at:%d/%m/%Y %I:%M %p}",
                f"Fine: RM{fine:.2f}", f"Cash Received: RM{cash:.2f}",
                f"Change: RM{change:.2f}", "Payment Status: PAID",
                "Outstanding Fine: RM0.00", "Book Status: Available"
            ):
                self.label(box, item, 10, item.startswith("Payment Status")).pack(pady=2)

            # Add buttons to download the receipt as a PDF or close the receipt window.
            self.button(
                box, "DOWNLOAD PDF",
                lambda: self.download_payment_receipt(
                    book_id, title, fine, cash, change, paid_at
                )
            ).pack(fill="x", pady=(10, 0))

            # Add a button to close the receipt window.
            self.button(box, "CLOSE RECEIPT", receipt.destroy).pack(fill="x", pady=(10, 0))

        def download_payment_receipt(self, book_id, title, fine, cash, change, paid_at):
            """Save the displayed fine receipt as a neat, read-only PDF."""
            # Ask the user where to save the PDF file, with a default filename based on the book ID and payment timestamp.
            filename = f"fine_receipt_{book_id}_{paid_at:%Y%m%d_%H%M%S}.pdf"
            file_path = filedialog.asksaveasfilename(
                title="Save Fine Receipt",
                initialfile=filename,
                defaultextension=".pdf",
                filetypes=(("PDF files", "*.pdf"), ("All files", "*.*"))
            )
            # If the user cancels the save dialog, do nothing and return.
            if not file_path:
                return

            # Prepare the receipt lines to be included in the PDF, including book details, payment information, and status.
            receipt_lines = (
                "LIBRARY PAYMENT RECEIPT",
                f"Book ID: {book_id}",
                f"Title: {title}",
                f"Payment Date: {paid_at:%d/%m/%Y %I:%M %p}",
                f"Fine: RM{fine:.2f}",
                f"Cash Received: RM{cash:.2f}",
                f"Change: RM{change:.2f}",
                "Payment Status: PAID",
                "Outstanding Fine: RM0.00",
                "Book Status: Available",
            )
            # Attempt to create the PDF content from the receipt lines, handling any Unicode encoding errors that may arise due to unsupported characters.
            try:
                pdf = self.create_receipt_pdf(receipt_lines)
            except UnicodeEncodeError:
                messagebox.showerror(
                    "Unsupported Characters",
                    "The receipt contains characters that cannot be represented "
                    "by the built-in PDF font.",
                    parent=self.root
                )
                return

            # Attempt to write the PDF content to the specified file path, handling any file system errors that may occur during the save operation.
            try:
                Path(file_path).write_bytes(pdf)
            except OSError as error:
                messagebox.showerror(
                    "Save Failed", f"Could not save the receipt PDF:\n{error}",
                    parent=self.root
                )
                return

            # Mark the downloaded file read-only. This prevents accidental or
            # ordinary edits in PDF viewers and file managers.
            try:
                os.chmod(file_path, 0o444)
            except OSError as error:
                messagebox.showwarning(
                    "Read-Only Protection",
                    f"The PDF was saved, but read-only protection could not be "
                    f"applied:\n{error}",
                    parent=self.root
                )

            # If the PDF is successfully saved, inform the user of the successful save operation and the location of the saved file.
            messagebox.showinfo(
                "Receipt Saved",
                f"Fine receipt saved as read-only PDF:\n{file_path}",
                parent=self.root
            )

        @staticmethod
        def create_receipt_pdf(receipt_lines):
            """Build a neat one-page PDF without requiring an additional package."""
            def pdf_text(value):
                """Escape text for PDF content stream; use WinAnsiEncoding for built-in Helvetica font."""
                encoded = str(value).encode("cp1252")
                escaped = bytearray(b"(")
                # Escape parentheses, backslashes, and non-printable characters in the text for PDF content stream.
                for byte in encoded:
                    if byte in (ord("("), ord(")"), ord("\\")):
                        escaped.append(ord("\\"))
                        escaped.append(byte)
                    elif byte < 32 or byte > 126:
                        escaped.extend(f"\\{byte:03o}".encode("ascii"))
                    else:
                        escaped.append(byte)
                escaped.append(ord(")"))
                return bytes(escaped)

            def text(x, y, size, value, font="F1"):
                """Create one positioned text command."""
                return (
                    b"BT\n/" + font.encode("ascii") + b" " +
                    str(size).encode("ascii") + b" Tf\n" +
                    str(x).encode("ascii") + b" " +
                    str(y).encode("ascii") + b" Td\n" +
                    pdf_text(value) + b" Tj\nET"
                )

            def wrap_text(value, limit=62):
                """Wrap long book titles into short PDF lines."""
                words = str(value).split()
                lines = []
                current = ""

                # Build lines by adding words until the line exceeds the character limit, then start a new line.
                for word in words:
                    candidate = word if not current else f"{current} {word}"
                    if len(candidate) <= limit:
                        current = candidate
                    else:
                        if current:
                            lines.append(current)
                        current = word
                if current:
                    lines.append(current)
                return lines or [""]

            # Create the PDF content stream with a light blue header, the receipt title, and the receipt details, including book information and payment status.
            commands = [
                b"q",
                b"0.078 0.255 0.447 rg",
                b"0 696 612 96 re f",
                b"Q",
                text(72, 742, 16, "DIGITAL LIBRARY ASSISTANT SYSTEM", "F2"),
                text(72, 716, 20, receipt_lines[0], "F2"),
                b"0.78 0.86 0.92 RG",
                b"72 682 m 540 682 l S",
            ]
            # Start at y=650 and process each line of the receipt, wrapping long titles and formatting labels and values appropriately.
            y = 650
            for line in receipt_lines[1:]:
                if line.startswith("Title: "):
                    title_value = line.split(": ", 1)[1]
                    title_lines = wrap_text(title_value)
                    commands.append(text(72, y, 10, "Title", "F2"))
                    for offset, title_line in enumerate(title_lines):
                        commands.append(text(175, y - (offset * 16), 11, title_line))
                    y -= max(34, len(title_lines) * 16 + 18)
                    continue

                label, separator, value = line.partition(": ")
                if not separator:
                    label, value = line, ""

                if label == "Payment Status":
                    commands.extend((
                        b"q",
                        b"0.83 0.93 0.86 rg",
                        b"72 " + str(y - 12).encode("ascii") + b" 468 30 re f",
                        b"Q",
                    ))
                    commands.append(text(82, y, 11, "Payment Status", "F2"))
                    commands.append(text(405, y, 11, value, "F2"))
                else:
                    commands.append(text(72, y, 10, label, "F2"))
                    commands.append(text(175, y, 11, value))

                # Decrease y by 34 for the next line, ensuring proper spacing between lines in the PDF.
                y -= 34
                
            # Add a footer line and a note indicating that the receipt is read-only, then join all commands into a single content stream for the PDF.
            commands.extend((
                b"0.78 0.86 0.92 RG",
                b"72 70 m 540 70 l S",
                text(72, 48, 9, "Official payment receipt - this document is read-only"),
            ))
            content = b"\n".join(commands)

            # Define the PDF objects for the catalog, pages, page content, font, and content stream, including the length of the content stream.
            objects = [
                b"<< /Type /Catalog /Pages 2 0 R >>",
                b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
                (b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
                 b"/Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>"),
                b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica "
                b"/Encoding /WinAnsiEncoding >>",
                b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold "
                b"/Encoding /WinAnsiEncoding >>",
                (b"<< /Length " + str(len(content)).encode("ascii")
                 + b" >>\nstream\n" + content + b"\nendstream"),
            ]

            # Build the PDF file by concatenating the header, objects, cross-reference table, and trailer, calculating offsets for each object and the xref table.
            pdf = bytearray(b"%PDF-1.4\n")
            offsets = [0]
            for number, body in enumerate(objects, start=1):
                offsets.append(len(pdf))
                pdf.extend(
                    f"{number} 0 obj\n".encode("ascii")
                    + body + b"\nendobj\n"
                )

            # Write the cross-reference table and trailer, including the size of the PDF and the root object reference.
            xref_offset = len(pdf)
            pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
            pdf.extend(b"0000000000 65535 f \n")
            for offset in offsets[1:]:
                pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
            pdf.extend(
                f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
                f"startxref\n{xref_offset}\n%%EOF\n".encode("ascii")
            )
            return bytes(pdf)

        def finalize_return(self, book, now, days, fine, cash, change):
            """Save payment history and return the book; never erase original fine amounts."""
            # Save the original book and loan records in case saving fails, so they can be restored.
            old_book = book.copy()

            loan = next((l for l in reversed(self.data["loans"])
                         if l["book_id"] == book["id"] and not l.get("returned_at")), None)

            # If no active loan record is found for the book, show an error message and return False to indicate that the return process cannot proceed.
            if loan is None:
                messagebox.showerror("Loan Record", "Active borrowing record is missing.")
                return False

            # Save the original loan record in case saving fails, so it can be restored.
            old_loan = loan.copy()

            # Update the loan record 
            loan.update({"returned_at": now.isoformat(timespec="seconds"),
                         "overdue_days": days, "fine": f"{fine:.2f}",
                         "cash_received": f"{cash:.2f}", "change": f"{change:.2f}",
                         "payment_status": "Paid" if fine else "No Fine",
                         "outstanding_fine": "0.00",
                         "paid_at": now.isoformat(timespec="seconds") if fine else ""})

            # Update the book record to mark it as available and clear borrower information.
            book.update({"status": "Available", "borrower": "", "borrowed_at": "", "due_at": ""})

            # Attempt to save the updated data; if saving fails, restore the original loan and book records and return False.
            if not self.save_data():
                loan.update(old_loan)
                book.update(old_book)
                return False

            # Clear the Return input field and refresh the list of currently borrowed books to reflect the return.
            self.return_id.delete(0, tk.END)
            self.refresh_return_list()

            # If there was no fine, show a message indicating that the return was completed without any fine required.
            if fine == 0:
                messagebox.showinfo("Return Completed", f'Returned {book["id"]}.\nNo fine required.')
            return True
