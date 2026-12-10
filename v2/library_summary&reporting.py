""" LibraryReportingModule: user-interface and operations for this library module. 
    developed by: Bey Xuan En
"""
from library_common import *

class LibraryReportingModule:
        def currently_overdue_count(self):
            """Count currently overdue books using the same report filter."""
            return len(self.summary_overdue_books())
    
        # STEP 1: Count Total, Available, Borrowed and Overdue books.
        # STEP 2: Display the four summary cards as read-only statistics.
        # STEP 3: Add Category browsing and the Excel Download option.
        def show_summary(self):
            """Display library statistics, category browsing and Excel export.

            This is a read-only reporting feature that does not modify library records.
            """
            self.new_page("LIBRARY SUMMARY & REPORTING",
                        "View library statistics, browse books by category, and export reports.")
            books = self.data["books"]
            total = len(books)

            # Count books by current status, where True is 1 and False is 0.
            available = sum(book["status"] == "Available" for book in books)
            borrowed = sum(book["status"] == "Borrowed" for book in books)
            overdue = self.currently_overdue_count()
    
            summary_section = self.section("GENERAL SUMMARY")

            # Set different colours for each summary card.
            cards = [
                ("Total Registered Books", total, "#CFE3F8", NAVY),
                ("Available Books", available, "#D5EEDC", "#24643A"),
                ("Borrowed Books", borrowed, "#FFF0BF", "#946200"),
                ("Currently Overdue Books", overdue, "#FADADA", "#B42318"),
            ]

            # Display summary statistics with their respective colours.
            for index, (title, value, bg_color, fg_color) in enumerate(cards):
                card = tk.Label(
                    summary_section,
                    text=f"{title}\n{value}",
                    bg=bg_color, fg=fg_color,
                    font=("Arial", 11, "bold"),
                    relief="flat", pady=9,
                    wraplength=290
                )

                # Arrange four cards in two rows and two columns.
                card.grid(row=index // 2, column=index % 2,
                        sticky="nsew", padx=5, pady=4)

            summary_section.columnconfigure(0, weight=1)
            summary_section.columnconfigure(1, weight=1)
    
            # Keep the Excel Export button fixed at the bottom.
            actions = tk.Frame(self.content, bg=BACKGROUND)
            actions.pack(side="bottom", fill="x", pady=(4, 0))
            self.button(actions, "EXPORT / DOWNLOAD EXCEL (.xlsx)",
                        self.download_excel).pack(side="right")
    
            # The heading and Treeview are rebuilt for the selected report type.
            self.summary_report_frame = self.section("BOOK CATEGORY BROWSER", expand=True)
            report_toolbar = tk.Frame(self.summary_report_frame, bg=WHITE)
            report_toolbar.pack(fill="x", pady=(0, 5))

            # Use StringVar to update the heading without recreating the label.
            self.summary_report_heading = tk.StringVar(value="")
            tk.Label(report_toolbar, textvariable=self.summary_report_heading,
                        bg=WHITE, fg=NAVY, font=("Arial", 10, "bold"),
                        anchor="w").pack(side="left", fill="x", expand=True)
            self.summary_back_button = self.button(
                report_toolbar, "Back to Categories",
                # Call the category list function only when the button is clicked.
                lambda: self.show_summary_results("categories"))
    
            self.summary_table_holder = tk.Frame(self.summary_report_frame, bg=WHITE)
            self.summary_table_holder.pack(fill="both", expand=True)

            # Start by displaying category counts in the report table.
            self.show_summary_results("categories")
    
        # Return only books still borrowed AND past their expected return date.
        def summary_overdue_books(self):
            """Return currently borrowed books past their expected return date."""
            # Get today's local date without the time.
            today = datetime.now().astimezone().date()
            overdue_books = []
            for book in self.data["books"]:
                
                # Returned books must not appear in the current overdue count.
                if book.get("status") != "Borrowed":
                    continue
                # Check the book's due date first and use the active loan as a backup.
                due = book.get("due_at") or ""
                if not due:
                    loan = self.latest_loan_for_book(book["id"])
                    due = loan.get("due_at", "") if loan else ""
                try:
                    # A book is overdue only if its due date is earlier than today.
                    if due and datetime.fromisoformat(due).date() < today:
                        overdue_books.append(book)
                except ValueError:
                    pass
            return overdue_books
    
        # Switch between the category list and the selected category's books.
        # This preserves the general summary and the Excel Download button.
        # Mode determines which table to display; category identifies the selected group.
        def show_summary_results(self, mode, category=None):
            """Display the category list or books in a selected category.
    
            Modes: categories, category_books.
            """
            # Temporarily hide the Back button without destroying it.
            self.summary_back_button.pack_forget()
    
            # Remove the previous table while keeping the summary cards and Export button.
            for widget in self.summary_table_holder.winfo_children():
                widget.destroy()
    
            books = self.data["books"]

            # Count the registered books in every category.
            if mode == "categories":
                category_counts = {}
                for book in books:
                    category = book["category"]
                    # Start the category count at zero and add one for each book.
                    category_counts[category] = category_counts.get(category, 0) + 1 
                    
                self.summary_report_heading.set(
                    "Select a category to view its books.")
                    
                self.summary_tree = self.table(
                    self.summary_table_holder,
                    ("Category", "Number of Books"), widths=(250, 170))
                self.fill(self.summary_tree, sorted(category_counts.items()))

                # Open the selected category when the user selects a row.
                self.summary_tree.bind("<<TreeviewSelect>>", self.open_selected_summary_category)
                return
    
            # Show the list of books inside the category selected by the user.
            if mode == "category_books":
                filtered = [book for book in books if book["category"] == category]
                self.summary_report_heading.set(
                    f"CATEGORY: {category} — {len(filtered)} registered book(s)")
                self.summary_back_button.pack(side="right")
            else:
                return

            # Display books in the selected category.
            headings = ("Book ID", "Title", "Author", "Category", "Status", "Borrower")
            widths = (85, 245, 180, 160, 120, 125)
            rows = self.book_rows(filtered)
    
            self.summary_tree = self.table(self.summary_table_holder, headings, widths=widths)
            self.fill(self.summary_tree, rows)
    
        # Read the selected category and open its matching book list.
        def open_selected_summary_category(self, event=None):
            """Display books belonging to the selected Category row."""
            selection = self.summary_tree.selection()
            if not selection:
                return
            category = self.summary_tree.item(selection[0], "values")[0]
            self.show_summary_results("category_books", category=category)

    
        # ==================================================
        # EXCEL REPORT DOWNLOAD
        # ==================================================
        # STEP 1: Ask the user to choose where to save the workbook.
        # STEP 2: Prepare inventory, borrowing and summary worksheets.
        # STEP 3: Export COMPLETE records, not only the filtered table.

        def download_excel(self):
            """Export book inventory, loan/payment history, and summary as a real .xlsx file."""
            chosen = filedialog.asksaveasfilename(parent=self.root, title="Export Library to Excel",
                                                    defaultextension=".xlsx", filetypes=[("Excel workbook", "*.xlsx")],
                                                    initialfile="Library_Report.xlsx")
            
            # Cancel the export if the user closes the Save As dialog.
            if not chosen:
                return

            inventory = [("Book ID", "Title", "Author", "Category", "Status", "Borrower", "Borrowed At", "Due Date")]
            inventory.extend((b["id"], b["title"], b["author"], b["category"], b["status"],
                                b.get("borrower", ""), b.get("borrowed_at", ""), b.get("due_at", ""))
                                for b in self.data["books"])
            
            loans = [("Book ID", "Title", "Borrower", "Borrowed At", "Due Date", "Returned At",
                        "Overdue Days", "Fine (RM)", "Cash (RM)", "Change (RM)", "Payment Status",
                        "Outstanding Fine (RM)", "Paid At")]
            
            # Export borrowing records in Book ID order.
            for loan in sorted(self.data["loans"],
                            key=lambda loan: loan.get("book_id", "")):

                # Copy the record without modifying the original stored data.
                record = loan.copy()

                # Update the current fine for active loans only.
                if not record.get("returned_at"):
                    days, total_fine, outstanding = self.loan_balance(record)

                    if days > 0:
                        record["overdue_days"] = days
                        record["fine"] = f"{total_fine:.2f}"
                        record["outstanding_fine"] = f"{outstanding:.2f}"
                        record["payment_status"] = "Unpaid" if outstanding > 0 else "Paid"

                # Include both active and historical borrowing records.
                loans.append((
                    record.get("book_id", ""),
                    record.get("title", ""),
                    record.get("borrower", ""),
                    record.get("borrowed_at", ""),
                    record.get("due_at", ""),
                    record.get("returned_at", ""),
                    record.get("overdue_days", 0),
                    record.get("fine", "0.00"),
                    record.get("cash_received", "0.00"),
                    record.get("change", "0.00"),
                    record.get("payment_status", ""),
                    record.get("outstanding_fine", "0.00"),
                    record.get("paid_at", "")
                ))
            
            categories = {}

            for b in self.data["books"]:
                categories[b["category"]] = categories.get(b["category"], 0) + 1

            summary = [("Metric", "Value"), ("Total Registered Books", len(self.data["books"])),
                        ("Available Books", sum(b["status"] == "Available" for b in self.data["books"])),
                        ("Borrowed Books", sum(b["status"] == "Borrowed" for b in self.data["books"])),
                        ("Currently Overdue Books", self.currently_overdue_count()), ("", ""),
                        ("Category", "Number of Books")]
            
            # Keep the category totals in the exported Summary worksheet.
            summary.extend(sorted(categories.items()))

            try:
                export_xlsx(chosen, {"Book Inventory": inventory,
                                        "Borrowing and Fines": loans,
                                        "Library Summary": summary})
                
            except (OSError, ValueError) as exc:
                messagebox.showerror("Export Failed", f"Could not export Excel file:\n{exc}")
                return
            
            messagebox.showinfo("Export Complete", f"Excel workbook saved to:\n{chosen}")
    
    