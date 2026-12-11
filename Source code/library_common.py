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
LOAN_DAYS = 14  # New loans must be returned within 14 days.
DAILY_FINE = Decimal("0.50")

# ==================================================
# COLOUR SETTINGS
# ==================================================
# Define the colours used throughout the system.
NAVY = "#144274"
BLUE = "#3789C7"
BLUE_LIGHT = "#E8F2FB"
ROYALBLUE = "#3572AF"
ICEBLUE = "#DDEEFD"
PURESOFTWHITE = "#FDFDFE"

BACKGROUND = "#F3F6FA"
WHITE = "#FFFFFF"
BORDER = "#DCE5EF"

TEXT = "#162638"
TEXT_LIGHT = "#718096"

SIDEBAR = "#124072"
SIDEBAR_HOVER = "#315A96"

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
    """Export library records with formatted Excel worksheets."""

    # Define the background and font colour of each style.
    colours = [
        ("FFFFFF", "042B5B"),  # 0: Normal
        ("124072", "FFFFFF"),  # 1: Header
        ("F1F6FC", "042B5B"),  # 2: Alternate row
        ("CFE3F8", "042B5B"),  # 3: Total
        ("D5EEDC", "24643A"),  # 4: Available / Paid
        ("FFF0BF", "946200"),  # 5: Borrowed
        ("FADADA", "B42318"),  # 6: Overdue / Unpaid
    ]

    xml_header = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    sheet_ns = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
    rel_ns = 'http://schemas.openxmlformats.org/package/2006/relationships'
    office_ns = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'

    # Build Excel fonts, background fills and cell styles.
    fonts = []
    fills = [
        '<fill><patternFill patternType="none"/></fill>',
        '<fill><patternFill patternType="gray125"/></fill>'
    ]
    styles = []

    for index, (background, foreground) in enumerate(colours):
        bold = '<b/>' if index not in (0, 2) else ''

        fonts.append(
            f'<font>{bold}<sz val="11"/>'
            f'<color rgb="FF{foreground}"/>'
            '<name val="Calibri"/></font>'
        )

        fills.append(
            '<fill><patternFill patternType="solid">'
            f'<fgColor rgb="FF{background}"/>'
            '<bgColor indexed="64"/>'
            '</patternFill></fill>'
        )

        styles.append(
            f'<xf numFmtId="0" fontId="{index}" '
            f'fillId="{index + 2}" borderId="0" xfId="0" '
            'applyFont="1" applyFill="1"/>'
        )

    # Combine the formatting rules into styles.xml.
    styles_xml = (
        xml_header
        + f'<styleSheet xmlns="{sheet_ns}">'
        + f'<fonts count="{len(fonts)}">'
        + ''.join(fonts) + '</fonts>'
        + f'<fills count="{len(fills)}">'
        + ''.join(fills) + '</fills>'
        + '<borders count="1"><border><left/><right/>'
          '<top/><bottom/><diagonal/></border></borders>'
        + '<cellStyleXfs count="1"><xf numFmtId="0" '
          'fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        + f'<cellXfs count="{len(styles)}">'
        + ''.join(styles) + '</cellXfs>'
        + '<cellStyles count="1"><cellStyle name="Normal" '
          'xfId="0" builtinId="0"/></cellStyles>'
        + '</styleSheet>'
    )

    def xml_cell(value, style):
        """Write a cell with its selected Excel style."""

        text = "" if value is None else str(value)

        # Prevent Excel formula injection.
        if text.lstrip().startswith(("=", "+", "-", "@")):
            text = "'" + text

        return (
            f'<c s="{style}" t="inlineStr"><is>'
            f'<t xml:space="preserve">{escape(text)}</t>'
            '</is></c>'
        )

    def cell_style(name, number, row, column):
        """Choose a colour based on worksheet and cell data."""

        # Use dark blue for the header row.
        if number == 1:
            return 1

        # Alternate between white and light blue rows.
        normal = 2 if number % 2 == 0 else 0
        value = row[column - 1]

        # SHEET 1: Book Inventory
        if name == "Book Inventory":
            status = row[4]

            # Highlight currently overdue books and their due dates.
            if column in (5, 8) and status == "Borrowed":
                try:
                    due_date = datetime.fromisoformat(row[7]).date()

                    if due_date < datetime.now().astimezone().date():
                        return 6

                except (ValueError, TypeError):
                    pass

            # Apply colours according to book status.
            if column == 5:
                return {
                    "Available": 4,
                    "Borrowed": 5,
                    "Overdue": 6
                }.get(status, normal)

        # SHEET 2: Borrowing and Fines
        elif name == "Borrowing and Fines":

            # Highlight payment status.
            if column == 11:
                return {
                    "Paid": 4,
                    "Unpaid": 6
                }.get(value, normal)

            # Highlight overdue days and positive fine amounts.
            if column in (7, 8, 12):
                try:
                    if Decimal(str(value)) > 0:
                        return 6

                except (InvalidOperation, ValueError):
                    pass

        # SHEET 3: Library Summary
        elif name == "Library Summary":

            # Apply the header style to the category table.
            if row[0] == "Category":
                return 1

            # Keep empty separator rows white.
            if not row[0]:
                return 0

            return {
                "Total Registered Books": 3,
                "Available Books": 4,
                "Borrowed Books": 5,
                "Currently Overdue Books": 6
            }.get(row[0], normal)

        return normal

    # Create each worksheet with its selected cell styles.
    sheet_xml = []

    for name, rows in sheets.items():
        row_xml = []

        for number, row in enumerate(rows, 1):
            cells = ''.join(
                xml_cell(
                    value,
                    cell_style(name, number, row, column)
                )
                for column, value in enumerate(row, 1)
            )

            row_xml.append(f'<row r="{number}">{cells}</row>')

        # Adjust column widths according to cell content.
        widths = []

        for column, values in enumerate(zip(*rows), 1):
            width = min(
                45,
                max(12, max(len(str(v)) for v in values) + 3)
            )

            widths.append(
                f'<col min="{column}" max="{column}" '
                f'width="{width}" customWidth="1"/>'
            )

        # Freeze the first row so the header remains visible.
        sheet_xml.append(
            xml_header
            + f'<worksheet xmlns="{sheet_ns}">'
            + '<sheetViews><sheetView workbookViewId="0">'
              '<pane ySplit="1" topLeftCell="A2" '
              'activePane="bottomLeft" state="frozen"/>'
              '</sheetView></sheetViews>'
            + '<cols>' + ''.join(widths) + '</cols>'
            + '<sheetData>' + ''.join(row_xml)
            + '</sheetData></worksheet>'
        )

    # Register workbook, worksheets and styles.xml.
    content_types = [
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '<Default Extension="xml" ContentType="application/xml"/>',
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
    ]

    workbook = [
        xml_header
        + f'<workbook xmlns="{sheet_ns}" '
          f'xmlns:r="{office_ns}"><sheets>'
    ]

    relations = [
        xml_header + f'<Relationships xmlns="{rel_ns}">'
    ]

    for i, name in enumerate(sheets, 1):
        content_types.append(
            f'<Override PartName="/xl/worksheets/sheet{i}.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        )

        workbook.append(
            f'<sheet name="{escape(name)}" '
            f'sheetId="{i}" r:id="rId{i}"/>'
        )

        relations.append(
            f'<Relationship Id="rId{i}" '
            f'Type="{office_ns}/worksheet" '
            f'Target="worksheets/sheet{i}.xml"/>'
        )

    # Connect the workbook to the formatting file.
    relations.append(
        f'<Relationship Id="rId{len(sheets) + 1}" '
        f'Type="{office_ns}/styles" Target="styles.xml"/>'
    )

    workbook.append('</sheets></workbook>')
    relations.append('</Relationships>')

    # Save the complete Excel workbook.
    with ZipFile(file_path, "w", ZIP_DEFLATED) as archive:

        archive.writestr(
            '[Content_Types].xml',
            xml_header
            + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            + ''.join(content_types)
            + '</Types>'
        )

        archive.writestr(
            '_rels/.rels',
            xml_header
            + f'<Relationships xmlns="{rel_ns}">'
            + f'<Relationship Id="rId1" '
              f'Type="{office_ns}/officeDocument" '
              'Target="xl/workbook.xml"/>'
            + '</Relationships>'
        )

        archive.writestr(
            'xl/workbook.xml',
            ''.join(workbook)
        )

        archive.writestr(
            'xl/_rels/workbook.xml.rels',
            ''.join(relations)
        )

        archive.writestr('xl/styles.xml', styles_xml)

        for i, content in enumerate(sheet_xml, 1):
            archive.writestr(
                f'xl/worksheets/sheet{i}.xml',
                content
            )


class LibraryBase:
        def __init__(self, root):
            self.root = root
            self.root.title("Digital Library Assistant System")

            # Set the Windows title-bar / taskbar icon to a blue book.
            # The image is embedded as PNG data so no separate icon file is needed.
            # Keep a reference on self to prevent Tkinter from losing the image.
            self.book_window_icon = tk.PhotoImage(data=BOOK_WINDOW_ICON_PNG)
            self.root.iconphoto(True, self.book_window_icon)
            WINDOW_WIDTH = 1100
            WINDOW_HEIGHT = 720

            self.root.geometry(
                f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}"
            )

            self.root.minsize(950, 650)
            self.root.configure(bg=BACKGROUND)

            self.root.update_idletasks()

            x = max(
                0,
                (root.winfo_screenwidth() - WINDOW_WIDTH) // 2
            )

            y = max(
                0,
                (root.winfo_screenheight() - WINDOW_HEIGHT) // 2
            )

            self.root.geometry(
                f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{x}+{y}"
            )
            self.data = self.load_data()
            self.content = None
            self.current_staff = ""

            # ==================================================
            # MODERN TTK STYLING
            # ==================================================

            self.style = ttk.Style()
            self.style.theme_use("clam")

            # Treeview
            self.style.configure(
                "Library.Treeview",
                rowheight=36,
                font=("Segoe UI", 10),
                background=WHITE,
                foreground=TEXT,
                fieldbackground=WHITE,
                borderwidth=0
            )

            self.style.configure(
                "Library.Treeview.Heading",
                background="#E8F2FB",
                foreground=NAVY,
                font=("Segoe UI", 10, "bold"),
                padding=(10, 12),
                relief="flat"
            )

            self.style.map(
                "Library.Treeview",
                background=[("selected", "#D5E9FA")],
                foreground=[("selected", NAVY)]
            )

            self.style.map(
                "Library.Treeview.Heading",
                background=[("active", "#D5E9FA")]
            )

            # Scrollbar
            self.style.configure(
                "Vertical.TScrollbar",
                background="#DCE5EF",
                troughcolor=BACKGROUND,
                borderwidth=0,
                arrowsize=14
            )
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
        
        def label(self, parent, text, size=13, bold=False, bg=WHITE):
            """Create a consistent navy label for a form or content section."""
            return tk.Label(parent, text=text, bg=bg, fg=NAVY,
                            font=("Georgia", size, "bold" if bold else "normal"))
        
        
        def button(self, parent, text, command, bg=BLUE, width=None):
            """Create a modern application button."""

            options = {
                "text": text,
                "command": command,
                "bg": bg,
                "fg": WHITE if bg == BLUE else NAVY,
                "activebackground": SIDEBAR_HOVER if bg == BLUE else BLUE_LIGHT,
                "activeforeground": WHITE if bg == BLUE else NAVY,
                "font": ("Georgia", 10, "bold"),
                "relief": "flat",
                "bd": 0,
                "padx": 16,
                "pady": 10,
                "cursor": "hand2"
            }

            if width:
                options["width"] = width

            btn = tk.Button(parent, **options)

            return btn
        
        
        def show_login(self):
            """Modern staff login interface."""
            self.clear()

            # Main background
            outer = tk.Frame(self.root, bg=BACKGROUND)
            outer.pack(fill="both", expand=True)

            # Center login card
            card = tk.Frame(
                outer,
                bg=WHITE,
                padx=60,
                pady=45,
                highlightbackground=BORDER,
                highlightthickness=1
            )
            card.place(relx=0.5, rely=0.5, anchor="center")

            # Book logo
            tk.Label(
                card,
                text="📖",
                font=("Segoe UI Emoji", 50),
                bg=WHITE,
                fg=NAVY
            ).pack(pady=(0, 8))

            # Application title
            tk.Label(
                card,
                text="DIGITAL LIBRARY",
                font=("Georgia", 22, "bold"),
                bg=WHITE,
                fg=NAVY
            ).pack(pady=3)

            tk.Label(
                card,
                text="LIBRARY MANAGEMENT SYSTEM",
                font=("Georgia", 13),
                bg=WHITE,
                fg=TEXT_LIGHT
            ).pack(pady=(0, 25))

            # Check staff accounts
            try:
                staff_exists = STAFF_FILE.exists()

                if staff_exists:
                    accounts = read_json(STAFF_FILE, {})
                    if not isinstance(accounts, dict):
                        raise ValueError("Invalid staff file")
                else:
                    accounts = {}

            except (OSError, json.JSONDecodeError, ValueError) as exc:
                messagebox.showerror(
                    "Staff File Error",
                    f"Cannot read staff accounts: {exc}"
                )
                return

            self.setup_mode = not staff_exists

            if self.setup_mode:
                tk.Label(
                    card,
                    text="First run: Create your staff account",
                    font=("Georgia", 13, "bold"),
                    bg=WHITE,
                    fg=BLUE
                ).pack(pady=(0, 12))

            # Staff ID
            tk.Label(
                card,
                text="Staff Name",
                font=("Georgia", 13, "bold"),
                bg=WHITE,
                fg=TEXT,
                anchor="w"
            ).pack(fill="x")

            self.staff_entry = tk.Entry(
                card,
                font=("Arial", 11),
                width=34,
                relief="solid",
                bd=1,
                highlightthickness=1,
                highlightcolor=BLUE,
                highlightbackground=BORDER
            )
            self.staff_entry.pack(fill="x", ipady=8, pady=(6, 16))

            # Password
            tk.Label(
                card,
                text="Password",
                font=("Georgia", 13, "bold"),
                bg=WHITE,
                fg=TEXT,
                anchor="w"
            ).pack(fill="x")

            # Password entry with masked text
            self.pass_entry = tk.Entry(
                card,
                font=("Arial", 11),
                width=34,
                show="*",
                relief="solid",
                bd=1,
                highlightthickness=1,
                highlightcolor=BLUE,
                highlightbackground=BORDER
            )
            self.pass_entry.pack(fill="x", ipady=8, pady=(6, 4))

            # Show/hide password checkbox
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
                font=("Georgia", 10),
                cursor="hand2"
            ).pack(anchor="w", pady=(0, 18))

            self.pass_entry.bind(
                "<Return>",
                lambda event: self.login()
            )

            # Login button
            self.button(
                card,
                "CREATE STAFF ACCOUNT" if self.setup_mode else "LOGIN",
                self.login,
                bg=BLUE
            ).pack(fill="x", ipady=7)

            # Footer
            tk.Label(
                card,
                text="Digital Library Assistant System",
                font=("Georgia", 9),
                bg=WHITE,
                fg=TEXT_LIGHT
            ).pack(pady=(20, 0))

            self.staff_entry.focus_set()


        def toggle_password(self):
            """Switch the login password between masked and visible text."""
            self.pass_entry.config(show="" if self.password_visible.get() else "*")


        def login(self):
            """Create a salted-hash account on first launch, or verify an existing login."""
            staff = self.staff_entry.get().strip()
            password = self.pass_entry.get()
            
            if not staff or not password:
                messagebox.showwarning("Missing Details", "Enter both Staff Name and Password.")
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
                    messagebox.showerror("Login Failed", "Incorrect Staff Name or Password.")
                    self.pass_entry.delete(0, tk.END)
                    
                    return

                else:
                    messagebox.showinfo(
                                "Login Successful",
                                "Welcome to Digital Library Assistant System."
                            )

            self.current_staff = staff
            self.show_app()

        # Log out the current staff member.
        def logout(self):

            # Ask the staff member to confirm before logging out.
            answer = messagebox.askyesno(
                "Log Out",
                "Are you sure you want to log out?"
            )

            # Check whether the staff member confirms the action.
            if answer:
                self.show_login()

        
        def show_app(self):
            """Create modern sidebar and main content layout."""
            self.clear()

            shell = tk.Frame(self.root, bg=BACKGROUND)
            shell.pack(fill="both", expand=True)

            # ==============================================
            # SIDEBAR
            # ==============================================

            sidebar = tk.Frame(
                shell,
                bg=SIDEBAR,
                width=275
            )
            sidebar.pack(side="left", fill="y")
            sidebar.pack_propagate(False)

            # Logo
            tk.Label(
                sidebar,
                text="📖",
                font=("Segoe UI Emoji", 50),
                bg=SIDEBAR,
                fg=WHITE
                ).pack(pady=(20, 8))
            
            tk.Label(
                sidebar,
                text="DIGITAL LIBRARY",
                bg=SIDEBAR,
                fg=WHITE,
                font=("Georgia", 19, "bold")
            ).pack(pady=(28, 20))

            # Staff profile
            profile = tk.Frame(
                sidebar,
                bg=SIDEBAR_HOVER,
                padx=12,
                pady=14
            )
            profile.pack(fill="x", padx=12, pady=(0, 25))

            tk.Label(
                profile,
                text="👤",
                bg=SIDEBAR_HOVER,
                fg=WHITE,
                font=("Georgia", 25)
            ).pack(side="left", padx=(0, 8))

            staff_info = tk.Frame(profile, bg=SIDEBAR_HOVER)
            staff_info.pack(side="left")

            tk.Label(
                staff_info,
                text=self.current_staff,
                bg=SIDEBAR_HOVER,
                fg=WHITE,
                font=("Georgia", 12, "bold")
            ).pack(anchor="w")

            tk.Label(
                staff_info,
                text="Library Staff",
                bg=SIDEBAR_HOVER,
                fg="#C6D7E6",
                font=("Georgia", 10)
            ).pack(anchor="w")

            # Menu title
            tk.Label(
                sidebar,
                text="MAIN MENU",
                bg=SIDEBAR,
                fg="#F4FAFF",
                font=("Georgia", 13, "bold")
            ).pack(anchor="w", padx=20, pady=(0, 10))

            # Menu
            menu = [
                ("📖  Book Registration", self.show_registration),
                ("🔍  Search & Borrowing", self.show_borrowing),
                ("↩  Book Return", self.show_return),
                ("📚  Library Inventory", self.show_inventory),
                ("📊  Summary & Reporting", self.show_summary),
            ]

            self.menu_buttons = []

            def set_active(button):
                for item in self.menu_buttons:
                    item.configure(
                        bg=SIDEBAR,
                        fg="#E4EDF5"
                    )

                button.configure(
                    bg=BORDER,
                    fg=NAVY
                )

            for text, action in menu:

                btn = tk.Button(
                    sidebar,
                    text=text,
                    command=lambda a=action: a(),
                    bg=SIDEBAR_HOVER,
                    fg="#E4EDF5",
                    activebackground=BLUE,
                    activeforeground=WHITE,
                    anchor="w",
                    relief="flat",
                    bd=0,
                    padx=15,
                    pady=14,
                    font=("Georgia", 12),
                    cursor="hand2"
                )

                btn.pack(fill="x", padx=12, pady=4)
                self.menu_buttons.append(btn)

                # Store menu action
                btn.configure(
                    command=lambda a=action, b=btn: (
                        set_active(b),
                        a()
                    )
                )

            # Logout button
            tk.Button(
                sidebar,
                text="➡️LOG OUT",
                command=self.logout,
                bg="#196EAF",
                fg=WHITE,
                activebackground="#3E81B5",
                activeforeground=WHITE,
                relief="flat",
                bd=0,
                font=("Georgia", 11, "bold"),
                cursor="hand2",
                pady=12
            ).pack(side="bottom", fill="x", padx=12, pady=18)

            # ==============================================
            # MAIN CONTENT
            # ==============================================

            self.content = tk.Frame(
                shell,
                bg=BACKGROUND
            )

            self.content.pack(
                side="right",
                fill="both",
                expand=True,
                padx=25,
                pady=22
            )

            # Initial page
            set_active(self.menu_buttons[0])
            self.show_registration()
            
        
        def new_page(self, title, subtitle):
            """Create a modern page header."""

            self.root.unbind_all("<MouseWheel>")

            for child in self.content.winfo_children():
                child.destroy()

            top = tk.Frame(
                self.content,
                bg=WHITE,
                highlightbackground=BORDER,
                highlightthickness=1
            )

            top.pack(fill="x", pady=(0, 18))

            tk.Label(
                top,
                text=title,
                bg=WHITE,
                fg=NAVY,
                font=("Georgia", 20, "bold")
            ).pack(anchor="w", padx=22, pady=(18, 4))

            tk.Label(
                top,
                text=subtitle,
                bg=WHITE,
                fg=TEXT_LIGHT,
                font=("Georgia", 15)
            ).pack(anchor="w", padx=22, pady=(0, 18))
     
        def section(self, title, expand=False):
            """Create a modern white card with a section title."""

            card = tk.Frame(
                self.content,
                bg=WHITE,
                highlightbackground=BORDER,
                highlightthickness=1
            )

            card.pack(
                fill="both" if expand else "x",
                expand=expand,
                pady=(0, 14)
            )

            tk.Label(
                card,
                text=title,
                bg=WHITE,
                fg=NAVY,
                font=("Georgia", 15, "bold"),
                anchor="w"
            ).pack(
                fill="x",
                padx=16,
                pady=(13, 8)
            )

            body = tk.Frame(card, bg=WHITE)
            body.pack(
                fill="both",
                expand=True,
                padx=14,
                pady=(0, 14)
            )

            return body

        def table(self, parent, headers, widths=None, horizontal_scroll=False):
            """Create a modern table with scrollbar."""

            holder = tk.Frame(parent, bg=WHITE)
            holder.pack(fill="both", expand=True)

            tree = ttk.Treeview(
                holder,
                columns=headers,
                show="headings",
                style="Library.Treeview",
                selectmode="browse"
            )

            for i, header in enumerate(headers):

                tree.heading(
                    header,
                    text=header,
                    anchor="center"
                )

                tree.column(
                    header,
                    width=(widths[i] if widths else 110),
                    minwidth=70,
                    anchor="center",
                    stretch=True
                )

            # Alternating row colours
            tree.tag_configure(
                "odd",
                background="#F5F9FD"
            )

            tree.tag_configure(
                "even",
                background=WHITE
            )

            scroll = ttk.Scrollbar(
                holder,
                orient="vertical",
                command=tree.yview,
                style="Vertical.TScrollbar"
            )

            tree.configure(yscrollcommand=scroll.set)

            if horizontal_scroll:
                horizontal = ttk.Scrollbar(
                    holder, orient="horizontal", command=tree.xview
                )
                tree.configure(xscrollcommand=horizontal.set)
                holder.grid_rowconfigure(0, weight=1)
                holder.grid_columnconfigure(0, weight=1)
                tree.grid(row=0, column=0, sticky="nsew")
                scroll.grid(row=0, column=1, sticky="ns")
                horizontal.grid(row=1, column=0, sticky="ew")
            else:
                tree.pack(side="left", fill="both", expand=True)
                scroll.pack(side="right", fill="y")

            return tree

        
        def fill(self, tree, rows):
            """Refresh table with alternating row colours."""

            for item in tree.get_children():
                tree.delete(item)

            for index, row in enumerate(rows):

                tag = "even" if index % 2 == 0 else "odd"

                tree.insert(
                    "",
                    "end",
                    values=row,
                    tags=(tag,)
                )

        def book_rows(self, books):
            """Convert book dictionaries into rows for a Treeview display."""
            return [(b["id"], b["title"], b["author"], b["category"],
                     b["status"], b.get("borrower", "")) for b in books]
        
        def book_by_id(self, book_id):
            """Find the registered book that has the requested unique Book ID."""
            return next((book for book in self.data["books"] if book["id"] == book_id), None)
