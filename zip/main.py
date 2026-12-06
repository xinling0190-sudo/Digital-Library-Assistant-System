"""Entry point for the Digital Library Assistant System."""
import importlib.util
from pathlib import Path
import tkinter as tk
from library_common import LibraryBase

HERE = Path(__file__).resolve().parent

def load_module(filename, class_name):
    spec = importlib.util.spec_from_file_location(class_name, HERE / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, class_name)

BookRegistrationModule = load_module("book_registration.py", "BookRegistrationModule")
BookBorrowingModule = load_module("book_search&borrowing.py", "BookBorrowingModule")
BookReturnModule = load_module("book_return.py", "BookReturnModule")
BookInventoryModule = load_module("library_inventory.py", "LibraryInventoryModule")
BookReportingModule = load_module("library_summary&reporting.py", "LibraryReportingModule")

class LibraryApp(LibraryBase, BookRegistrationModule, BookBorrowingModule,
                 BookReturnModule, BookInventoryModule, BookReportingModule):
    """Combine shared services and the five independently organized modules."""
    pass

if __name__ == "__main__":
    root = tk.Tk()
    # Set window title
    root.title("Digital Library Assistant System")

    # Set window size (Width x Height)
    root.geometry("1200x800")

    # Set minimum window size
    root.minsize(1000, 700)
    
    app = LibraryApp(root)
    root.mainloop()
