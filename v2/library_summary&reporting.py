""" LibraryReportingModule: user-interface and operations for this library module. 
    developed by: Bey Xuan En
"""
from library_common import *

class LibraryReportingModule:
        def currently_overdue_count(self):
            """Count currently overdue books using the same report filter."""
            return len(self.summary_overdue_books())
    
        # STEP 1: Count Total, Available, Borrowed and Overdue books.
        # STEP 2: Make the four summary cards clickable.
        # STEP 3: Add Category browsing and the Excel Download option.
        def show_summary(self):
            """Create clickable summary cards and one switchable report table.
    
            The summary is a read-only reporting feature. It never changes
            books or borrowing records, and there is no manual Refresh button.
            """
            self.new_page("LIBRARY SUMMARY & REPORTING",
                            "Click a statistic to browse the corresponding books.")
            books = self.data["books"]
            total = len(books)
            # Count books by their CURRENT availability status, not old history.
            available = sum(book["status"] == "Available" for book in books)
            borrowed = sum(book["status"] == "Borrowed" for book in books)
            overdue = self.currently_overdue_count()
    
            summary_section = self.section("GENERAL SUMMARY")
            cards = [
                ("Total Registered Books", total, "all"),
                ("Available Books", available, "available"),
                ("Borrowed Books", borrowed, "borrowed"),
                ("Currently Overdue Books", overdue, "overdue"),
            ]
            self.summary_cards = {}
            for index, (title, value, mode) in enumerate(cards):
                # Use a Button so clicking anywhere on the summary card opens its records.
                # A Button rather than a Frame makes the entire card clickable.
                card = tk.Button(
                    summary_section,
                    text=f"{title}\n{value}",
                    command=lambda selected_mode=mode: self.show_summary_results(selected_mode),
                    bg=BLUE_LIGHT, fg=NAVY,
                    font=("Arial", 11, "bold"),
                    activebackground=BLUE, activeforeground=NAVY,
                    relief="flat", cursor="hand2", pady=9,
                    wraplength=290
                )
                card.grid(row=index // 2, column=index % 2,
                            sticky="nsew", padx=5, pady=4)
                self.summary_cards[mode] = card
            summary_section.columnconfigure(0, weight=1)
            summary_section.columnconfigure(1, weight=1)
    
            # Keep Export and the category selection accessible at the bottom.
            actions = tk.Frame(self.content, bg=BACKGROUND)
            actions.pack(side="bottom", fill="x", pady=(4, 0))
            self.button(actions, "Browse Books by Category",
                        lambda: self.show_summary_results("categories")).pack(side="left")
            self.button(actions, "EXPORT / DOWNLOAD EXCEL (.xlsx)",
                        self.download_excel).pack(side="right")
    
            # The heading and Treeview are rebuilt for the selected report type.
            self.summary_report_frame = self.section("REPORT DETAILS", expand=True)
            report_toolbar = tk.Frame(self.summary_report_frame, bg=WHITE)
            report_toolbar.pack(fill="x", pady=(0, 5))
            self.summary_report_heading = tk.StringVar(value="")
            tk.Label(report_toolbar, textvariable=self.summary_report_heading,
                        bg=WHITE, fg=NAVY, font=("Arial", 10, "bold"),
                        anchor="w").pack(side="left", fill="x", expand=True)
            self.summary_back_button = self.button(
                report_toolbar, "Back to Categories",
                lambda: self.show_summary_results("categories"))
    
            self.summary_table_holder = tk.Frame(self.summary_report_frame, bg=WHITE)
            self.summary_table_holder.pack(fill="both", expand=True)
            # Start by displaying category counts in the report table.
            self.summary_mode = None
            self.summary_category = None
            self.show_summary_results("categories")
    
        # Return only books still borrowed AND past their expected return date.
        def summary_overdue_books(self):
            """Return currently borrowed books past their expected return date."""
            today = datetime.now().astimezone().date()
            overdue_books = []
            for book in self.data["books"]:
                # Returned books must not appear in the current overdue count.
                if book.get("status") != "Borrowed":
                    continue
                due = book.get("due_at") or ""
                if not due:
                    loan = self.latest_loan_for_book(book["id"])
                    due = loan.get("due_at", "") if loan else ""
                try:
                    if due and datetime.fromisoformat(due).date() < today:
                        overdue_books.append(book)
                except ValueError:
                    pass
            return overdue_books
    
        # Change only the lower table when the user clicks a statistic or category.
        # This preserves the general summary and the Excel Download button.
        def show_summary_results(self, mode, category=None):
            """Swap the lower table based on the clicked summary card or category.
    
            Modes: all, available, borrowed, overdue, categories, category_books.
            Select a Category row to drill down into books of that category.
            """
            self.summary_mode = mode
            self.summary_category = category
            self.summary_back_button.pack_forget()
            for key, button in self.summary_cards.items():
                button.config(bg=BLUE if key == mode else BLUE_LIGHT)
    
            # Recreate just the report table; the summary cards and Export remain.
            for widget in self.summary_table_holder.winfo_children():
                widget.destroy()
    
            books = self.data["books"]
            # Count the registered books in every category.
            if mode == "categories":
                category_counts = {}
                for book in books:
                    category = book["category"]
                    category_counts[category] = category_counts.get(category, 0) + 1
                self.summary_report_heading.set(
                    "BOOKS BY CATEGORY — Click a category to browse its books")
                self.summary_tree = self.table(
                    self.summary_table_holder,
                    ("Category", "Number of Books"), widths=(250, 170))
                self.fill(self.summary_tree, sorted(category_counts.items()))
                # Bind a real row selection so the category acts as a drill-down.
                self.summary_tree.bind("<<TreeviewSelect>>", self.open_selected_summary_category)
                self.summary_tree.bind("<Return>", self.open_selected_summary_category)
                return
    
            # Show the list of books inside the category selected by the user.
            if mode == "category_books":
                filtered = [book for book in books if book["category"] == category]
                self.summary_report_heading.set(
                    f"CATEGORY: {category} — {len(filtered)} registered book(s)")
                self.summary_back_button.pack(side="right")
            elif mode == "all":
                filtered = books
                self.summary_report_heading.set(f"ALL REGISTERED BOOKS — {len(filtered)}")
            elif mode == "available":
                filtered = [book for book in books if book["status"] == "Available"]
                self.summary_report_heading.set(f"AVAILABLE BOOKS — {len(filtered)}")
            elif mode == "borrowed":
                filtered = [book for book in books if book["status"] == "Borrowed"]
                self.summary_report_heading.set(f"BORROWED BOOKS — {len(filtered)}")
            # Show borrowed books whose due date has already passed.
            elif mode == "overdue":
                filtered = self.summary_overdue_books()
                self.summary_report_heading.set(f"CURRENTLY OVERDUE BOOKS — {len(filtered)}")
            else:
                return
    
            # Show the proper columns for each group of books.
            if mode == "overdue":
                rows = []
                now_iso = datetime.now().astimezone().isoformat()
                for book in filtered:
                    loan = self.latest_loan_for_book(book["id"])
                    due = book.get("due_at") or (loan.get("due_at", "") if loan else "")
                    try:
                        days, fine = calculate_fine(due, now_iso)
                    except (ValueError, TypeError):
                        days, fine = 0, Decimal("0")
                    rows.append((book["id"], book["title"], book.get("borrower", ""),
                                    due[:10], days, f"RM{fine:.2f}"))
                headings = ("Book ID", "Title", "Current Borrower", "Due Date",
                            "Overdue Days", "Total Fine")
                widths = (90, 230, 140, 130, 120, 110)
            else:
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
            loans.extend((l.get("book_id", ""), l.get("title", ""), l.get("borrower", ""),
                            l.get("borrowed_at", ""), l.get("due_at", ""), l.get("returned_at", ""),
                            l.get("overdue_days", 0), l.get("fine", "0.00"),
                            l.get("cash_received", "0.00"), l.get("change", "0.00"),
                            l.get("payment_status", ""), l.get("outstanding_fine", "0.00"),
                            l.get("paid_at", "")) for l in self.data["loans"])
            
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
    
    