""" LibraryReportingModule: user-interface and operations for this library module. 
    developed by: Bey Xuan En
"""
from library_common import *

class LibraryReportingModule:
        def show_summary(self):
            """Compute the General Summary and provide one Excel export action."""
            self.new_page("LIBRARY SUMMARY & REPORTING", "Latest figures are calculated automatically.")
            books = self.data["books"]
            total = len(books)
            available = sum(b["status"] == "Available" for b in books)
            borrowed = sum(b["status"] == "Borrowed" for b in books)
            fine_total = sum((Decimal(l.get("fine", "0")) for l in self.data["loans"]
                              if l.get("payment_status") == "Paid"), Decimal("0"))
            stats = self.section("GENERAL SUMMARY")

            for i, (title, value) in enumerate([
                ("Total Registered Books", total),
                ("Available Books", available),
                ("Borrowed Books", borrowed),
                ("Total Fine Collected", f"RM{fine_total:.2f}")
            ]):
                tile = tk.Frame(stats, bg=BLUE_LIGHT, padx=12, pady=13)
                tile.grid(row=i // 2, column=i % 2, sticky="ew", padx=5, pady=5)
                self.label(tile, title, 9, bg=BLUE_LIGHT).pack()
                self.label(tile, str(value), 16, True, bg=BLUE_LIGHT).pack()

            stats.columnconfigure(0, weight=1)
            stats.columnconfigure(1, weight=1)

            categories = {}

            for book in books:
                category = book["category"]
                categories[category] = categories.get(category, 0) + 1

            # Keep Export button fixed at the bottom, not clipped by the table.
            actions = tk.Frame(self.content, bg=BACKGROUND)
            actions.pack(side="bottom", fill="x", pady=(5, 0))
            self.button(actions, "EXPORT / DOWNLOAD EXCEL (.xlsx)",
                        self.download_excel).pack(side="right")
            category_frame = self.section("BOOKS BY CATEGORY", expand=True)
            self.summary_tree = self.table(category_frame, ("Category", "Number of Books"), widths=(200, 130))
            self.fill(self.summary_tree, sorted(categories.items()))

        def download_excel(self):
            """Export book inventory, loan/payment history, and summary as a real .xlsx file."""
            chosen = filedialog.asksaveasfilename(parent=self.root, title="Export Library to Excel",
                                                  defaultextension=".xlsx", filetypes=[("Excel workbook", "*.xlsx")],
                                                  initialfile="Library_Report.xlsx")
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

            fine_paid = sum((Decimal(l.get("fine", "0")) for l in self.data["loans"]
                             if l.get("payment_status") == "Paid"), Decimal("0"))
            
            summary = [("Metric", "Value"), ("Total Registered Books", len(self.data["books"])),
                       ("Available Books", sum(b["status"] == "Available" for b in self.data["books"])),
                       ("Borrowed Books", sum(b["status"] == "Borrowed" for b in self.data["books"])),
                       ("Total Fine Collected (RM)", f"{fine_paid:.2f}"), ("", ""),
                       ("Category", "Number of Books")]
            
            summary.extend(sorted(categories.items()))

            try:
                export_xlsx(chosen, {"Book Inventory": inventory,
                                     "Borrowing and Fines": loans,
                                     "Library Summary": summary})
                
            except (OSError, ValueError) as exc:
                messagebox.showerror("Export Failed", f"Could not export Excel file:\n{exc}")
                return
            
            messagebox.showinfo("Export Complete", f"Excel workbook saved to:\n{chosen}")
