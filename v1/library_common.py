"""Shared configuration, storage helpers and common application behaviour."""

import hashlib
import hmac
import json
import os
import secrets
import tempfile
import tkinter as tk
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from xml.sax.saxutils import escape
from zipfile import ZipFile, ZIP_DEFLATED

# Set the window icon to a blue book, embedded as PNG data so no separate file is needed.
BOOK_WINDOW_ICON_PNG = (
    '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'
)

# ==================================================
# File paths settings
# ==================================================
BASE_DIR = Path(__file__).resolve().parent
BOOK_FILE = BASE_DIR / "library_data.json"
STAFF_FILE = BASE_DIR / "library_staff.json"

# ==================================================
# Loan and fine settings
# ==================================================
LOAN_DAYS = 3  # New loans must be returned within 3 days.
DAILY_FINE = Decimal("0.50")

# ==================================================
# COLOUR SETTINGS
# ==================================================
# Define the colours used throughout the system.
NAVY = "#234767"
BLUE = "#B9D7F0"
BLUE_LIGHT = "#DFECFA"
BACKGROUND = "#F0F6FC"
WHITE = "#FFFFFF"
BORDER = "#C7DAEA"

def read_json(path, default):
    """Read a JSON file; missing files use a default, corrupt files raise an error."""
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)
    
def write_json(path, data):
    """Save JSON safely by replacing the old file after the write completes."""
    temporary = None

    try:
        with tempfile.NamedTemporaryFile("w", dir=str(path.parent),
                                         encoding="utf-8", delete=False) as file:
            temporary = Path(file.name)
            json.dump(data, file, indent=2, ensure_ascii=False)
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()

def password_digest(password, salt):
    """PBKDF2 password hash: passwords are never saved as plain text."""
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"),
                               bytes.fromhex(salt), 250_000).hex()

def calculate_fine(due_iso, return_iso):
    """Find overdue calendar days and the fine amount, using exact Decimal money."""
    due_day = datetime.fromisoformat(due_iso).date()
    returned_day = datetime.fromisoformat(return_iso).date()
    days = max(0, (returned_day - due_day).days)
    return days, DAILY_FINE * days

def export_xlsx(file_path, sheets):
    """Write a real .xlsx workbook using only Python's standard library.

    The workbook stores cell contents as inline strings and has no macros.
    This avoids installing extra packages when only tkinter/standard library
    modules are allowed by the lecturer.
    """

    def xml_cell(value):
        text = "" if value is None else str(value)
        # Prevent Excel formula injection when a book title begins with =, +, - or @.
        if text.lstrip().startswith(("=", "+", "-", "@")):
            text = "'" + text
        return f'<c t="inlineStr"><is><t>{escape(text)}</t></is></c>'

    sheet_xml = []

    for rows in sheets.values():
        row_xml = []
        
        for number, row in enumerate(rows, 1):
            row_xml.append(f'<row r="{number}">' + "".join(xml_cell(x) for x in row) + '</row>')
        sheet_xml.append('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                         '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                         '<sheetData>' + "".join(row_xml) + '</sheetData></worksheet>')

    content_types = ['<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
                     '<Default Extension="xml" ContentType="application/xml"/>',
                     '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>']
    
    for i in range(len(sheets)):
        content_types.append(f'<Override PartName="/xl/worksheets/sheet{i+1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>')

    workbook = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
                '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>']
    relations = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
                 '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
    
    for i, name in enumerate(sheets, 1):
        workbook.append(f'<sheet name="{escape(name)}" sheetId="{i}" r:id="rId{i}"/>')
        relations.append(f'<Relationship Id="rId{i}" '
                         'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
                         f'Target="worksheets/sheet{i}.xml"/>')
    workbook.append('</sheets></workbook>')
    relations.append('</Relationships>')

    with ZipFile(file_path, "w", ZIP_DEFLATED) as archive:
        archive.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?>'
                         '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                         + "".join(content_types) + '</Types>')
        archive.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?>'
                         '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                         '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
                         'Target="xl/workbook.xml"/></Relationships>')
        archive.writestr('xl/workbook.xml', "".join(workbook))
        archive.writestr('xl/_rels/workbook.xml.rels', "".join(relations))
        for i, content in enumerate(sheet_xml, 1):
            archive.writestr(f'xl/worksheets/sheet{i}.xml', content)


class LibraryBase:
        def __init__(self, root):
            self.root = root
            self.root.title("Digital Library Assistant System")
            # Set the Windows title-bar / taskbar icon to a blue book.

            # The image is embedded as PNG data so no separate icon file is needed.
            # Keep a reference on self to prevent Tkinter from losing the image.
            self.book_window_icon = tk.PhotoImage(data=BOOK_WINDOW_ICON_PNG)
            self.root.iconphoto(True, self.book_window_icon)
            self.root.geometry("980x640")
            self.root.minsize(860, 570)
            self.root.configure(bg=BACKGROUND)
            self.root.update_idletasks()
            x = max(0, (root.winfo_screenwidth() - 980) // 2)
            y = max(0, (root.winfo_screenheight() - 640) // 2)
            self.root.geometry(f"980x640+{x}+{y}")
            self.data = self.load_data()
            self.content = None
            self.current_staff = ""
            self.style = ttk.Style()
            self.style.theme_use("clam")
            self.style.configure("Library.Treeview", rowheight=28, font=("Arial", 9),
                                 background=WHITE, foreground=NAVY, fieldbackground=WHITE)
            self.style.configure("Library.Treeview.Heading", background=BLUE_LIGHT,
                                 foreground=NAVY, font=("Arial", 9, "bold"))
            self.show_login()
        
        def load_data(self):
            """Load shared book/loan/payment data from an external JSON file."""
            try:
                result = read_json(BOOK_FILE, {"next_book_number": 1,
                                               "books": [], "loans": []})
                if not isinstance(result, dict) or not isinstance(result.get("books"), list) or not isinstance(result.get("loans"), list):
                    raise ValueError("Data file does not have the correct structure")
                # Prevent ID reuse if an existing file is from an earlier version.
                highest = max([int(book.get("id", "M0")[1:]) for book in result["books"]
                               if str(book.get("id", "")).startswith("M") and str(book["id"])[1:].isdigit()] + [0])
                result["next_book_number"] = max(highest + 1, int(result.get("next_book_number", 1)))
                return result
            except (OSError, ValueError, json.JSONDecodeError) as exc:
                messagebox.showerror("Data Error", f"Cannot read library data:\n{exc}\n\nPlease fix/backup the file before continuing.")
                self.root.destroy()
                raise SystemExit(1)
        
        def save_data(self):
            """Save all shared library records; report failures to the staff member."""
            try:
                write_json(BOOK_FILE, self.data)
                return True
            except OSError as exc:
                messagebox.showerror("Save Error", f"Cannot save data:\n{exc}")
                return False
        
        def clear(self):
            """Clear the current window, used for Login and Logout screens."""
            for widget in self.root.winfo_children():
                widget.destroy()
        
        def label(self, parent, text, size=10, bold=False, bg=WHITE):
            """Create a consistent navy label for a form or content section."""
            return tk.Label(parent, text=text, bg=bg, fg=NAVY,
                            font=("Arial", size, "bold" if bold else "normal"))
        
        def button(self, parent, text, command, bg=BLUE, width=None):
            """Create a light-blue button that runs a function when clicked."""
            options = {"text": text, "command": command, "bg": bg, "fg": NAVY,
                       "activebackground": BLUE_LIGHT, "font": ("Arial", 9, "bold"),
                       "relief": "flat", "padx": 10, "pady": 6, "cursor": "hand2"}
            if width:
                options["width"] = width
            return tk.Button(parent, **options)
        
        def show_login(self):
            """Show first-run staff setup or the normal login form (with a book logo)."""
            self.clear()

            outer = tk.Frame(self.root, bg=BACKGROUND)
            outer.pack(expand=True)

            card = tk.Frame(outer, bg=WHITE, highlightbackground=BORDER,
                                highlightthickness=1, padx=35, pady=22)
            card.pack()

            # Book icon setting
            icon = tk.Label(
                card,
                text="📖",
                font=("Arial", 40),
                bg=WHITE,
                fg=NAVY
            )
            icon.pack(pady=(0, 4))

            self.label(card, "DIGITAL LIBRARY", 19, True).pack(pady=3)
            self.label(card, "LIBRARY STAFF LOGIN", 10).pack(pady=(0, 15))

            try:
                staff_exists = STAFF_FILE.exists()
                if staff_exists:
                    accounts = read_json(STAFF_FILE, {})
                    if not isinstance(accounts, dict):
                        raise ValueError("Invalid staff file")
                else:
                    accounts = {}
            
            except (OSError, json.JSONDecodeError, ValueError) as exc:
                messagebox.showerror("Staff File Error", f"Cannot read staff accounts: {exc}")
                return
            
            self.setup_mode = not staff_exists
            
            if self.setup_mode:
                self.label(card, "First run: create a staff account", 10, True).pack(pady=(0, 8))

            self.label(card, "Staff ID").pack(anchor="w")
            self.staff_entry = tk.Entry(card, font=("Arial", 11), width=33)
            self.staff_entry.pack(fill="x", pady=(3, 10))
            self.label(card, "Password").pack(anchor="w")
            self.pass_entry = tk.Entry(card, font=("Arial", 11), show="*", width=33)
            self.pass_entry.pack(fill="x", pady=(3, 4))

            self.password_visible = tk.BooleanVar(value=False)
            tk.Checkbutton(
                card,
                text="Show Password",
                variable=self.password_visible,
                command=self.toggle_password,
                bg=WHITE,
                fg=TEXT,
                activebackground=WHITE,
                activeforeground=NAVY,
                selectcolor=WHITE,
                font=("Arial", 10),
                cursor="hand2"
            ).pack(anchor="w", pady=(0, 12))

            self.pass_entry.bind("<Return>", lambda event: self.login())
            self.button(card, "CREATE STAFF ACCOUNT" if self.setup_mode else "LOGIN",
                        self.login).pack(fill="x")
            self.staff_entry.focus_set()


        def toggle_password(self):
            """Switch the login password between masked and visible text."""
            self.pass_entry.config(show="" if self.password_visible.get() else "*")


        def login(self):
            """Create a salted-hash account on first launch, or verify an existing login."""
            staff = self.staff_entry.get().strip()
            password = self.pass_entry.get()
            
            if not staff or not password:
                messagebox.showwarning("Missing Details", "Enter both Staff ID and Password.")
                return
            
            if self.setup_mode:
                if len(password) < 8:
                    messagebox.showwarning("Password", "Use at least 8 characters for the staff password.")
                    return
                
                salt = secrets.token_hex(16)
                account = {staff: {"salt": salt, "hash": password_digest(password, salt)}}
                
                try:
                    write_json(STAFF_FILE, account)
                except OSError as exc:
                    messagebox.showerror("Account Error", f"Cannot save staff account: {exc}")
                    
                    return
                messagebox.showinfo("Account Created", "Your staff account was created. You are now logged in.")
            
            else:
                try:
                    accounts = read_json(STAFF_FILE, {})
                    record = accounts.get(staff)
                    valid = bool(record and hmac.compare_digest(
                        password_digest(password, record["salt"]), record["hash"]))
                
                except (OSError, ValueError, KeyError, json.JSONDecodeError):
                    valid = False

                if not valid:
                    messagebox.showerror("Login Failed", "Incorrect Staff ID or Password.")
                    self.pass_entry.delete(0, tk.END)
                    
                    return
            self.current_staff = staff
            self.show_app()

        def show_app(self):
            """Create one fixed left sidebar and one right-side content frame."""
            self.clear()
            shell = tk.Frame(self.root, bg=BACKGROUND)
            shell.pack(fill="both", expand=True)
            sidebar = tk.Frame(shell, bg=NAVY, width=225)
            sidebar.pack(side="left", fill="y")
            sidebar.pack_propagate(False)

            tk.Label(sidebar, text="▣ DIGITAL LIBRARY", bg=NAVY, fg=WHITE,
                     font=("Arial", 12, "bold"), wraplength=200).pack(padx=10, pady=(25, 6))
            tk.Label(sidebar, text=f"Staff: {self.current_staff}", bg=NAVY,
                     fg="#DAE8F5", font=("Arial", 9)).pack(pady=(0, 18))
            
            menu = [
                ("1. Book Registration", self.show_registration),
                ("2. Search & Borrowing", self.show_borrowing),
                ("3. Book Return", self.show_return),
                ("4. Library Inventory", self.show_inventory),
                ("5. Summary & Reporting", self.show_summary),
            ]

            for text, action in menu:
                tk.Button(sidebar, text=text, command=action, bg="#365C7B", fg=WHITE,
                          activebackground=BLUE, activeforeground=NAVY, anchor="w",
                          relief="flat", padx=10, pady=12,
                          font=("Arial", 9)).pack(fill="x", padx=10, pady=4)
                
            tk.Button(sidebar, text="LOG OUT", command=self.show_login,
                      bg=BLUE, fg=NAVY, relief="flat", pady=9,
                      font=("Arial", 9, "bold")).pack(side="bottom", fill="x", padx=10, pady=16)
            
            self.content = tk.Frame(shell, bg=BACKGROUND)
            self.content.pack(side="right", fill="both", expand=True, padx=18, pady=16)
            self.show_registration()

        def new_page(self, title, subtitle):
            """Replace only the right-side page, leaving the sidebar unchanged."""
            for child in self.content.winfo_children():
                child.destroy()

            top = tk.Frame(self.content, bg=BLUE_LIGHT, highlightbackground=BORDER,
                           highlightthickness=1)
            top.pack(fill="x", pady=(0, 12))

            tk.Label(top, text=title, bg=BLUE_LIGHT, fg=NAVY,
                     font=("Arial", 15, "bold")).pack(pady=(12, 3))
            tk.Label(top, text=subtitle, bg=BLUE_LIGHT, fg=NAVY,
                     font=("Arial", 9)).pack(pady=(0, 10))
            
        def section(self, title, expand=False):
            """Make a white labelled frame to group controls or table data."""
            frame = tk.LabelFrame(self.content, text=title, bg=WHITE, fg=NAVY,
                                  font=("Arial", 9, "bold"), padx=9, pady=9)
            frame.pack(fill="both" if expand else "x", expand=expand, pady=(0, 10))
            return frame
        
        def table(self, parent, headers, widths=None):
            """Create a table with a vertical scrollbar; return the Treeview widget."""
            holder = tk.Frame(parent, bg=WHITE)
            holder.pack(fill="both", expand=True)
            tree = ttk.Treeview(holder, columns=headers, show="headings",
                                style="Library.Treeview", selectmode="browse")
            
            for i, header in enumerate(headers):
                tree.heading(header, text=header)
                tree.column(header, width=(widths[i] if widths else 110),
                            minwidth=70, anchor="center", stretch=True)
                
            scroll = ttk.Scrollbar(holder, orient="vertical", command=tree.yview)
            tree.configure(yscrollcommand=scroll.set)
            tree.pack(side="left", fill="both", expand=True)
            scroll.pack(side="right", fill="y")

            return tree
        
        def fill(self, tree, rows):
            """Replace table rows so the UI reflects the latest shared data."""
            for item in tree.get_children():
                tree.delete(item)
            for row in rows:
                tree.insert("", "end", values=row)

        def book_rows(self, books):
            """Convert book dictionaries into rows for a Treeview display."""
            return [(b["id"], b["title"], b["author"], b["category"],
                     b["status"], b.get("borrower", "")) for b in books]
        
        def book_by_id(self, book_id):
            """Find the registered book that has the requested unique Book ID."""
            return next((book for book in self.data["books"] if book["id"] == book_id), None)
