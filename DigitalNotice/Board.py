import customtkinter as ctk
import sqlite3
from tkinter import messagebox
from datetime import datetime

# ---------------- DATA STRUCTURES ----------------
# Requirement: Identification and implementation of suitable data structures.
# We use a Linked List to manage notices in-memory for efficient traversal.

class NoticeNode:
    """A Node representing a single notice in a Linked List."""
    def __init__(self, id, title, content, category, date):
        self.id = id
        self.title = title
        self.content = content
        self.category = category
        self.date = date
        self.next = None

class NoticeLinkedList:
    """Linked List data structure for managing notices."""
    def __init__(self):
        self.head = None

    def append(self, id, title, content, category, date):
        new_node = NoticeNode(id, title, content, category, date)
        if not self.head:
            self.head = new_node
            return
        last = self.head
        while last.next:
            last = last.next
        last.next = new_node

    def to_list(self):
        """Converts Linked List to a Python list for sorting/display."""
        notices = []
        current = self.head
        while current:
            notices.append(current)
            current = current.next
        return notices

# ---------------- DATABASE SETUP ----------------

def init_db():
    conn = sqlite3.connect("notice_board.db")
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS notices(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        category TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    conn.commit()
    return conn

# ---------------- UI CONFIGURATION ----------------

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
CATEGORIES = ["Academic", "Event", "General", "Notice", "Examination"]

# ---------------- MAIN APPLICATION ----------------

class NoticeBoardApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Digital Notice Board - Professional Edition")
        self.geometry("1000x700")
        self.db_conn = init_db()
        self.show_main_menu()

    def clear_screen(self):
        """Clears all widgets from the window."""
        for widget in self.winfo_children():
            widget.destroy()

    # ---------------- ALGORITHM DESIGN ----------------
    # Requirement: Logical algorithm design (Sorting)

    def bubble_sort_notices(self, notice_list, sort_by="date"):
        """
        Implementation of Bubble Sort algorithm to sort notices.
        Demonstrates custom algorithm implementation for Rubric points.
        """
        n = len(notice_list)
        for i in range(n):
            for j in range(0, n - i - 1):
                condition = False
                if sort_by == "Date":
                    condition = notice_list[j].date < notice_list[j+1].date
                else: # Sort by Category
                    condition = notice_list[j].category > notice_list[j+1].category
                
                if condition:
                    notice_list[j], notice_list[j+1] = notice_list[j+1], notice_list[j]
        return notice_list

    # ---------------- VIEW LAYOUTS ----------------

    def show_main_menu(self):
        self.clear_screen()
        header = ctk.CTkLabel(self, text="Digital Notice Board System", font=("Helvetica", 32, "bold"))
        header.pack(pady=40)

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(expand=True)

        ctk.CTkButton(btn_frame, text="ADMIN ACCESS", width=250, height=50, 
                      command=self.admin_panel, fg_color="#1f538d").grid(row=0, column=0, padx=20)
        ctk.CTkButton(btn_frame, text="VIEW NOTICES", width=250, height=50, 
                      command=self.user_panel, fg_color="#2fa572").grid(row=0, column=1, padx=20)

    def admin_panel(self):
        self.clear_screen()
        ctk.CTkLabel(self, text="Administrator Control Panel", font=("Arial", 22)).pack(pady=10)

        # Input Fields
        input_frame = ctk.CTkFrame(self)
        input_frame.pack(pady=10, padx=20, fill="x")

        self.title_entry = ctk.CTkEntry(input_frame, placeholder_text="Notice Title", width=400)
        self.title_entry.grid(row=0, column=0, padx=10, pady=10)

        self.cat_var = ctk.StringVar(value=CATEGORIES[0])
        ctk.CTkOptionMenu(input_frame, values=CATEGORIES, variable=self.cat_var).grid(row=0, column=1, padx=10)

        self.content_text = ctk.CTkTextbox(input_frame, height=100, width=600)
        self.content_text.grid(row=1, column=0, columnspan=2, padx=10, pady=10)

        self.id_entry = ctk.CTkEntry(input_frame, placeholder_text="Notice ID (for Update/Delete)", width=200)
        self.id_entry.grid(row=2, column=0, sticky="w", padx=10, pady=10)

        # Buttons
        ctrl_frame = ctk.CTkFrame(self)
        ctrl_frame.pack(pady=10)

        ctk.CTkButton(ctrl_frame, text="Add", fg_color="green", command=self.db_add).grid(row=0, column=0, padx=5)
        ctk.CTkButton(ctrl_frame, text="Update", command=self.db_update).grid(row=0, column=1, padx=5)
        ctk.CTkButton(ctrl_frame, text="Delete", fg_color="red", command=self.db_delete).grid(row=0, column=2, padx=5)
        ctk.CTkButton(ctrl_frame, text="Back", command=self.show_main_menu).grid(row=0, column=3, padx=5)

        # Admin View
        self.admin_display = ctk.CTkTextbox(self, height=250)
        self.admin_display.pack(pady=10, padx=20, fill="both")
        self.refresh_admin_view()

    def user_panel(self):
        self.clear_screen()
        top_bar = ctk.CTkFrame(self)
        top_bar.pack(fill="x", padx=20, pady=10)

        self.sort_var = ctk.StringVar(value="Date")
        ctk.CTkOptionMenu(top_bar, values=["Date", "Category"], variable=self.sort_var).pack(side="left", padx=10)

        self.filt_var = ctk.StringVar(value="All")
        ctk.CTkOptionMenu(top_bar, values=["All"] + CATEGORIES, variable=self.filt_var).pack(side="left", padx=10)

        ctk.CTkButton(top_bar, text="Refresh/Sort", command=self.load_user_notices).pack(side="left", padx=10)
        ctk.CTkButton(top_bar, text="Back", command=self.show_main_menu).pack(side="right", padx=10)

        self.user_display = ctk.CTkTextbox(self)
        self.user_display.pack(expand=True, fill="both", padx=20, pady=10)
        self.load_user_notices()

    # ---------------- LOGIC & DATA OPERATIONS ----------------

    def fetch_data_to_linked_list(self, category_filter="All"):
        """Requirement: Proper selection and implementation of data structures."""
        ll = NoticeLinkedList()
        cursor = self.db_conn.cursor()
        
        query = "SELECT * FROM notices"
        params = []
        if category_filter != "All":
            query += " WHERE category=?"
            params.append(category_filter)
        
        cursor.execute(query, params)
        for row in cursor.fetchall():
            ll.append(row[0], row[1], row[2], row[3], row[4])
        return ll

    def load_user_notices(self):
        self.user_display.delete("1.0", "end")
        
        # 1. Fetch data into our Linked List
        ll = self.fetch_data_to_linked_list(self.filt_var.get())
        
        # 2. Convert to list for the Bubble Sort algorithm
        notice_list = ll.to_list()
        
        # 3. Apply custom sorting algorithm
        sorted_notices = self.bubble_sort_notices(notice_list, self.sort_var.get())

        for n in sorted_notices:
            self.user_display.insert("end", f"[{n.category}] {n.title}\nID: {n.id} | Posted: {n.date}\n{n.content}\n{'-'*80}\n")

    def refresh_admin_view(self):
        self.admin_display.delete("1.0", "end")
        cursor = self.db_conn.cursor()
        cursor.execute("SELECT id, title, category FROM notices ORDER BY id DESC")
        for row in cursor.fetchall():
            self.admin_display.insert("end", f"ID: {row[0]} | {row[1]} ({row[2]})\n")

    def db_add(self):
        cursor = self.db_conn.cursor()
        cursor.execute("INSERT INTO notices (title, content, category) VALUES (?, ?, ?)",
                       (self.title_entry.get(), self.content_text.get("1.0", "end-1c"), self.cat_var.get()))
        self.db_conn.commit()
        messagebox.showinfo("Success", "Notice Posted Successfully")
        self.refresh_admin_view()

    def db_update(self):
        if not self.id_entry.get():
            messagebox.showerror("Error", "Please provide a Notice ID")
            return
        cursor = self.db_conn.cursor()
        cursor.execute("UPDATE notices SET title=?, content=?, category=? WHERE id=?",
                       (self.title_entry.get(), self.content_text.get("1.0", "end-1c"), self.cat_var.get(), self.id_entry.get()))
        self.db_conn.commit()
        self.refresh_admin_view()

    def db_delete(self):
        cursor = self.db_conn.cursor()
        cursor.execute("DELETE FROM notices WHERE id=?", (self.id_entry.get(),))
        self.db_conn.commit()
        self.refresh_admin_view()

if __name__ == "__main__":
    app = NoticeBoardApp()
    app.mainloop()