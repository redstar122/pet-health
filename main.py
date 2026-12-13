"""
PawHealth - Pet Vaccination Tracker
Final Improved Version
"""

import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
import hashlib
import datetime
import sys
from PIL import Image, ImageTk

# ================= COLORS =================
COLOR_PRIMARY = "#457B9D"
COLOR_SECONDARY = "#1D3557"
COLOR_BACKGROUND = "#F1FAEE"
COLOR_SUCCESS = "#2A9D8F"
COLOR_DANGER = "#E63946"
COLOR_WARNING = "#F4A261"
COLOR_LIGHT = "#FFFFFF"
COLOR_DARK = "#1D3557"
COLOR_TEXT = "#111111"
COLOR_BUTTON_TEXT = "#FFFFFF"

# ================= FILES =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

USERS_FILE = os.path.join(BASE_DIR, "users.txt")
PETS_FILE = os.path.join(BASE_DIR, "pets.csv")
PET_ACCOUNTS_FILE = os.path.join(BASE_DIR, "pet_accounts.csv")
VACCINATIONS_FILE = os.path.join(BASE_DIR, "vaccinations.csv")
APPOINTMENTS_FILE = os.path.join(BASE_DIR, "appointments.csv")

# ================= IMAGE PATH =================
LOGO_PATH = os.path.join(BASE_DIR, "images", "Logo.png")

ADMIN_ROLE = "Admin"
USER_ROLE = "Regular"


class PawHealthApp:

    def __init__(self, root):

        self.root = root
        self.root.title("🐾 PawHealth - Pet Vaccination Tracker")
        self.root.geometry("1250x780")
        self.root.configure(bg=COLOR_BACKGROUND)

        self.current_user = ""
        self.user_role = ""

        self.initialize_files()
        self.show_login()

    # =====================================================
    # INITIALIZE FILES
    # =====================================================

    def initialize_files(self):

        if not os.path.exists(USERS_FILE):

            with open(USERS_FILE, "w") as f:

                admin_pass = hashlib.sha256("admin123".encode()).hexdigest()
                user_pass = hashlib.sha256("user123".encode()).hexdigest()

                f.write(f"admin:{admin_pass}:Admin\n")
                f.write(f"user:{user_pass}:Regular\n")

        files = [
            (
                PETS_FILE,
                ["ID","Name","Type of Pet", "Breed", "Age", "Owner", "Notes"]
            ),

            (
                PET_ACCOUNTS_FILE,
                ["PetID", "Account"]
            ),

            (
                VACCINATIONS_FILE,
                ["RecordID", "PetID", "Vaccine", "Date", "Veterinarian", "Completed"]
            ),

            (
                APPOINTMENTS_FILE,
                ["AppointmentID", "PetID", "Date", "Type", "Notes", "Completed"]
            )
        ]

        for file, headers in files:

            if not os.path.exists(file):

                with open(file, "w", newline="") as f:

                    writer = csv.writer(f)
                    writer.writerow(headers)

    # =====================================================
    # CSV FUNCTIONS
    # =====================================================

    def read_csv(self, filename):

        rows = []

        if os.path.exists(filename):

            with open(filename, "r", newline="", encoding="utf-8") as f:

                reader = csv.reader(f)

                next(reader, None)

                for row in reader:

                    if row:
                        rows.append(row)

        return rows

    def write_csv(self, filename, headers, data):

        with open(filename, "w", newline="", encoding="utf-8") as f:

            writer = csv.writer(f)

            writer.writerow(headers)
            writer.writerows(data)

    def read_pet_accounts(self):

        accounts = {}

        for row in self.read_csv(PET_ACCOUNTS_FILE):
            if len(row) >= 2:
                accounts[str(row[0])] = str(row[1]).strip().lower()

        return accounts

    def write_pet_account(self, pet_id, account_name):

        accounts = self.read_pet_accounts()
        accounts[str(pet_id)] = str(account_name).strip().lower()

        data = [[pet_id, account] for pet_id, account in accounts.items()]

        self.write_csv(PET_ACCOUNTS_FILE, ["PetID", "Account"], data)

    def get_user_pet_ids(self):

        if self.user_role == ADMIN_ROLE:
            return {str(pet[0]) for pet in self.read_csv(PETS_FILE)}

        current_account = self.current_user.strip().lower()
        accounts = self.read_pet_accounts()
        pet_ids = set()

        for pet in self.read_csv(PETS_FILE):
            pet_id = str(pet[0])
            owner_value = str(pet[5]).strip().lower() if len(pet) > 5 else ""
            mapped_account = accounts.get(pet_id, "")

            if mapped_account == current_account or owner_value == current_account:
                pet_ids.add(pet_id)

        return pet_ids

    # =====================================================
    # CLEAR SCREEN
    # =====================================================

    def clear_screen(self):

        for widget in self.root.winfo_children():
            widget.destroy()

    # =====================================================
    # BUTTON STYLE
    # =====================================================

    def create_button(self, parent, text, command, color):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg="white",
            activebackground=color,
            activeforeground="white",
            font=("Segoe UI", 11, "bold"),
            width=18,
            height=2,
            relief="raised",
            bd=3,
            cursor="hand2"
        )

    # =====================================================
    # LOGIN SCREEN
    # =====================================================

    def show_login(self):

        self.clear_screen()

        frame = tk.Frame(
            self.root,
            bg=COLOR_BACKGROUND
        )

        frame.place(relx=0.5, rely=0.5, anchor="center")

        # ================= LOGO =================

        try:
            # 1. Open the image using Pillow
            img = Image.open(LOGO_PATH)
            
            # 2. SHRINK IT down so it fits! (Width: 400, Height: 200)
            img = img.resize((200, 200), Image.Resampling.LANCZOS)
            
            # 3. Convert it for Tkinter
            self.logo_image = ImageTk.PhotoImage(img)

            logo_label = tk.Label(
                frame,
                image=self.logo_image,
                bg=COLOR_BACKGROUND 
            )

            logo_label.pack(pady=(10, 5))

        except Exception as e:

            print("Logo could not be loaded:", e)

            tk.Label(
                frame,
                text="🐾 PawHealth",
                font=("Segoe UI", 30, "bold"),
                bg=COLOR_BACKGROUND,
                fg=COLOR_PRIMARY
            ).pack(pady=10)

        # ================= TITLE =================

        tk.Label(
            frame,
            text="Pet Vaccination Tracker",
            font=("Segoe UI", 16, "bold"),
            bg=COLOR_BACKGROUND,
            fg=COLOR_SECONDARY
        ).pack(pady=(10, 20))

        # ================= USERNAME =================

        tk.Label(
            frame,
            text="Username",
            bg=COLOR_BACKGROUND,
            fg=COLOR_DARK,
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w")

        self.username_entry = tk.Entry(
            frame,
            width=35,
            font=("Segoe UI", 12)
        )

        self.username_entry.pack(pady=10, ipady=8)

        # ================= PASSWORD =================

        tk.Label(
            frame,
            text="Password",
            bg=COLOR_BACKGROUND,
            fg=COLOR_DARK,
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w")

        self.password_entry = tk.Entry(
            frame,
            width=35,
            show="*",
            font=("Segoe UI", 12)
        )

        self.password_entry.pack(pady=10, ipady=8)

        # ================= LOGIN BUTTON =================

        # ================= LOGIN BUTTON =================

        try:
            
            btn_img_path = os.path.join(BASE_DIR, "images", "login-button.png")
            btn_img = Image.open(btn_img_path)
            
            
            btn_img = btn_img.resize((80, 80), Image.Resampling.LANCZOS)
            
            
            self.login_btn_image = ImageTk.PhotoImage(btn_img)

            
            login_button = tk.Button(
                frame,
                image=self.login_btn_image,
                command=self.login,
                bg=COLOR_BACKGROUND,
                activebackground=COLOR_BACKGROUND,
                bd=0,
                cursor="hand2"
            )
            login_button.pack(pady=20)

        except Exception as e:
            print("Custom button could not load:", e)
            # Fallback to standard text button if image fails
            self.create_button(
                frame,
                "🔐 LOG IN",
                self.login,
                COLOR_PRIMARY
            ).pack(pady=20)

        info = """
Admin Login
Username: admin
Password: admin123

Regular User
Username: user
Password: user123
"""

        tk.Label(
            frame,
            text=info,
            bg=COLOR_BACKGROUND,
            fg=COLOR_DARK,
            font=("Segoe UI", 10)
        ).pack()

    # =====================================================
    # LOGIN FUNCTION
    # =====================================================

    def login(self):

        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        hashed = hashlib.sha256(password.encode()).hexdigest()

        with open(USERS_FILE, "r") as f:

            for line in f:

                parts = line.strip().split(":")

                if len(parts) == 3:

                    if username == parts[0] and hashed == parts[1]:

                        self.current_user = username
                        self.user_role = parts[2]

                        self.show_dashboard()
                        return

        messagebox.showerror("Error", "Invalid Login")

    # =====================================================
    # DASHBOARD
    # =====================================================

    def show_dashboard(self):

        self.clear_screen()

        # ================= TOP BAR =================

        top = tk.Frame(
            self.root,
            bg=COLOR_PRIMARY,
            height=80
        )

        top.pack(fill="x")

        tk.Label(
            top,
            text=f"🐾 Welcome {self.current_user}",
            bg=COLOR_PRIMARY,
            fg="white",
            font=("Segoe UI", 16, "bold")
        ).pack(side="left", padx=20, pady=20)

        self.dashboard_stat_labels = {}

        if self.user_role == ADMIN_ROLE:
            stats = self.get_dashboard_stats()

            tracker_frame = tk.Frame(top, bg=COLOR_PRIMARY)
            tracker_frame.pack(side="left", padx=30, pady=12)

            for label, value in (
                ("Pets", stats["pets"]),
                ("Vaccinations", stats["vaccinations"]),
                ("Appointments", stats["appointments"]),
            ):
                stat_box = tk.Frame(tracker_frame, bg="#2F6485", padx=12, pady=6)
                stat_box.pack(side="left", padx=6)
                value_label = tk.Label(
                    stat_box,
                    text=str(value),
                    bg="#2F6485",
                    fg="white",
                    font=("Segoe UI", 14, "bold")
                )
                value_label.pack()
                tk.Label(
                    stat_box,
                    text=label,
                    bg="#2F6485",
                    fg="white",
                    font=("Segoe UI", 9)
                ).pack()
                self.dashboard_stat_labels[label] = value_label

        self.create_button(
            top,
            "LOG OUT",
            self.show_login,
            COLOR_DANGER
        ).pack(side="right", padx=20, pady=10)

        if self.user_role != ADMIN_ROLE:
            self.show_user_dashboard()
            return

        # ================= TABLE =================

        table_frame = tk.Frame(
            self.root,
            bg=COLOR_BACKGROUND
        )

        table_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        style = ttk.Style()

        style.theme_use("default")

        style.configure(
            "Treeview",
            background="#FFFFFF",
            foreground="#000000",
            rowheight=30,
            fieldbackground="#FFFFFF",
            font=("Segoe UI", 10)
        )

        style.configure(
            "Treeview.Heading",
            background=COLOR_PRIMARY,
            foreground="black",
            font=("Segoe UI", 10, "bold")
        )

        columns = (
            "ID",
            "Name",
            "Type of Pet",
            "Breed",
            "Age",
            "Owner",
            "Notes"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        for col in columns:

            self.tree.heading(col, text=col)
            self.tree.column(col, width=180)

        self.tree.pack(fill="both", expand=True)

        self.load_pets()

        # ================= BUTTONS =================

        btn_frame = tk.Frame(
            self.root,
            bg=COLOR_BACKGROUND
        )

        btn_frame.pack(pady=15)

        self.create_button(
            btn_frame,
            "🔄 Refresh",
            self.load_pets,
            COLOR_PRIMARY
        ).pack(side="left", padx=10)

        self.create_button(
            btn_frame,
            "👁 View",
            self.view_pet,
            COLOR_SECONDARY
        ).pack(side="left", padx=10)

        self.create_button(
            btn_frame,
            "➕ Add Pet",
            self.add_pet,
            COLOR_SUCCESS
        ).pack(side="left", padx=10)

        self.create_button(
            btn_frame,
            "✏ Edit Pet",
            self.edit_pet,
            COLOR_WARNING
        ).pack(side="left", padx=10)

        if self.user_role == ADMIN_ROLE:

            self.create_button(
                btn_frame,
                "🗑 Delete",
                self.delete_pet,
                COLOR_DANGER
            ).pack(side="left", padx=10)

        # ================= UPCOMING (next X days) =================

        upcoming_frame = tk.Frame(self.root, bg=COLOR_BACKGROUND)
        upcoming_frame.pack(fill="x", padx=20, pady=(10, 20))

        left = tk.Frame(upcoming_frame, bg=COLOR_BACKGROUND)
        left.pack(side="left", fill="both", expand=True)

        tk.Label(
            left,
            text="🐶 Upcoming (next days)",
            bg=COLOR_BACKGROUND,
            fg=COLOR_DARK,
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w")

        # controls: days entry, refresh, mark done
        controls = tk.Frame(upcoming_frame, bg=COLOR_BACKGROUND)
        controls.pack(side="right", anchor="n")

        tk.Label(controls, text="Days:", bg=COLOR_BACKGROUND, fg=COLOR_DARK).pack(side="left")
        self.days_var = tk.StringVar(value="30")
        self.days_entry = tk.Entry(controls, textvariable=self.days_var, width=5)
        self.days_entry.pack(side="left", padx=(5, 10))

        self.create_button(
            controls,
            "Refresh",
            self.load_upcoming,
            COLOR_PRIMARY
        ).pack(side="left", padx=5)

        self.create_button(
            controls,
            "Mark Done",
            self.mark_done_upcoming,
            COLOR_SUCCESS
        ).pack(side="left", padx=5)

        # upcoming tree
        cols = ("Type", "Pet", "Date", "Details", "ID")
        self.upcoming_tree = ttk.Treeview(
            left,
            columns=cols,
            show="headings",
            height=6
        )

        for c in cols:
            self.upcoming_tree.heading(c, text=c)
            self.upcoming_tree.column(c, width=150)

        self.upcoming_tree.pack(fill="x", pady=(8, 0))

        # initial load
        self.load_upcoming()

    # =====================================================
    # LOAD PETS
    # =====================================================

    def load_pets(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        pets = self.read_csv(PETS_FILE)

        for pet in pets:
            self.tree.insert("", "end", values=pet)

    # =====================================================
    # USER DASHBOARD
    # =====================================================

    def show_user_dashboard(self):

        body = tk.Frame(self.root, bg=COLOR_BACKGROUND)
        body.pack(fill="both", expand=True, padx=20, pady=20)

        header = tk.Frame(body, bg=COLOR_BACKGROUND)
        header.pack(fill="x", pady=(0, 15))

        tk.Label(
            header,
            text="My Pets",
            bg=COLOR_BACKGROUND,
            fg=COLOR_DARK,
            font=("Segoe UI", 18, "bold")
        ).pack(side="left")

        controls = tk.Frame(header, bg=COLOR_BACKGROUND)
        controls.pack(side="right")

        self.create_button(
            controls,
            "Refresh",
            self.show_dashboard,
            COLOR_PRIMARY
        ).pack(side="left", padx=6)

        self.create_button(
            controls,
            "Add Pet",
            self.add_pet,
            COLOR_SUCCESS
        ).pack(side="left", padx=6)

        pets = self.get_user_pets()

        pet_area = tk.Frame(body, bg=COLOR_BACKGROUND)
        pet_area.pack(fill="both", expand=True)

        canvas = tk.Canvas(pet_area, bg=COLOR_BACKGROUND, highlightthickness=0)
        scrollbar = ttk.Scrollbar(pet_area, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=COLOR_BACKGROUND)

        scroll_frame.bind(
            "<Configure>",
            lambda event: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        window_id = canvas.create_window((0, 0), window=scroll_frame, anchor="nw")

        def resize_canvas(event):

            canvas.itemconfig(window_id, width=event.width)

        canvas.bind("<Configure>", resize_canvas)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        if not pets:
            tk.Label(
                scroll_frame,
                text="No pets found for your account yet.",
                bg=COLOR_BACKGROUND,
                fg=COLOR_DARK,
                font=("Segoe UI", 12)
            ).pack(anchor="w", pady=10)
        else:
            for index, pet in enumerate(pets):
                card = tk.Frame(scroll_frame, bg=COLOR_LIGHT, bd=1, relief="solid")
                card.grid(row=index // 2, column=index % 2, sticky="nsew", padx=10, pady=10)
                scroll_frame.grid_columnconfigure(index % 2, weight=1)

                tk.Label(
                    card,
                    text=pet[1],
                    bg=COLOR_LIGHT,
                    fg=COLOR_PRIMARY,
                    font=("Segoe UI", 16, "bold")
                ).pack(anchor="w", padx=16, pady=(14, 4))

                details = f"Type: {pet[2]}\nBreed: {pet[3]}\nAge: {pet[4]}\nOwner: {pet[5]}"
                tk.Label(
                    card,
                    text=details,
                    bg=COLOR_LIGHT,
                    fg=COLOR_DARK,
                    font=("Segoe UI", 11),
                    justify="left",
                    anchor="w"
                ).pack(fill="x", padx=16)

                notes_text = pet[6] if len(pet) > 6 and pet[6] else "No notes"
                tk.Label(
                    card,
                    text=f"Notes: {notes_text}",
                    bg=COLOR_LIGHT,
                    fg=COLOR_DARK,
                    font=("Segoe UI", 10, "italic"),
                    justify="left",
                    wraplength=280,
                    anchor="w"
                ).pack(fill="x", padx=16, pady=(6, 10))

                actions = tk.Frame(card, bg=COLOR_LIGHT)
                actions.pack(fill="x", padx=16, pady=(0, 14))

                self.create_button(
                    actions,
                    "View",
                    lambda p=pet: self.open_pet_details(p),
                    COLOR_SECONDARY
                ).pack(side="left", padx=(0, 6))

                self.create_button(
                    actions,
                    "Edit",
                    lambda p=pet: self.pet_form("Edit Pet", p),
                    COLOR_WARNING
                ).pack(side="left", padx=6)

                self.create_button(
                    actions,
                    "Vaccination",
                    lambda p=pet: self.add_vaccination(p[0]),
                    COLOR_SUCCESS
                ).pack(side="left", padx=6)

                self.create_button(
                    actions,
                    "Appointment",
                    lambda p=pet: self.add_appointment(p[0]),
                    COLOR_PRIMARY
                ).pack(side="left", padx=6)

        reminders = self.get_upcoming_items(days=30)

        reminder_header = tk.Frame(body, bg=COLOR_BACKGROUND)
        reminder_header.pack(fill="x", pady=(18, 8))

        tk.Label(
            reminder_header,
            text="Upcoming Care",
            bg=COLOR_BACKGROUND,
            fg=COLOR_DARK,
            font=("Segoe UI", 16, "bold")
        ).pack(side="left")

        tk.Label(
            reminder_header,
            text="Next 30 days",
            bg=COLOR_BACKGROUND,
            fg=COLOR_DARK,
            font=("Segoe UI", 10)
        ).pack(side="left", padx=10)

        reminder_area = tk.Frame(body, bg=COLOR_BACKGROUND)
        reminder_area.pack(fill="x")

        if not reminders:
            tk.Label(
                reminder_area,
                text="No upcoming vaccinations or appointments in the next 30 days.",
                bg=COLOR_BACKGROUND,
                fg=COLOR_DARK,
                font=("Segoe UI", 11)
            ).pack(anchor="w")
        else:
            for item in reminders:
                reminder_card = tk.Frame(reminder_area, bg=COLOR_LIGHT, bd=1, relief="solid")
                reminder_card.pack(fill="x", pady=6)

                top_row = tk.Frame(reminder_card, bg=COLOR_LIGHT)
                top_row.pack(fill="x", padx=14, pady=(12, 4))

                tk.Label(
                    top_row,
                    text=f"{item['type']} - {item['pet_name']}",
                    bg=COLOR_LIGHT,
                    fg=COLOR_PRIMARY,
                    font=("Segoe UI", 12, "bold")
                ).pack(side="left")

                tk.Label(
                    top_row,
                    text=item["date"],
                    bg=COLOR_LIGHT,
                    fg=COLOR_DARK,
                    font=("Segoe UI", 11)
                ).pack(side="right")

                tk.Label(
                    reminder_card,
                    text=item["details"],
                    bg=COLOR_LIGHT,
                    fg=COLOR_DARK,
                    font=("Segoe UI", 11),
                    wraplength=700,
                    justify="left"
                ).pack(anchor="w", padx=14, pady=(0, 10))

                self.create_button(
                    reminder_card,
                    "Mark Done",
                    lambda record_type=item["record_type"], rec_id=item["record_id"]: self.mark_record_done(record_type, rec_id),
                    COLOR_SUCCESS
                ).pack(anchor="e", padx=14, pady=(0, 12))

    # =====================================================
    # USER DATA HELPERS
    # =====================================================

    def get_user_pets(self):

        pets = self.read_csv(PETS_FILE)
        user_pet_ids = self.get_user_pet_ids()

        return [pet for pet in pets if str(pet[0]) in user_pet_ids]

    def get_upcoming_items(self, days=30):

        pets = self.read_csv(PETS_FILE)
        pet_ids = self.get_user_pet_ids()
        pet_names = {str(pet[0]): pet[1] for pet in pets if str(pet[0]) in pet_ids}

        now = datetime.date.today()
        end = now + datetime.timedelta(days=days)
        items = []

        for row in self.read_csv(VACCINATIONS_FILE):
            try:
                pet_id = str(row[1])
                if pet_id not in pet_ids:
                    continue

                date_value = datetime.datetime.strptime(row[3], "%Y-%m-%d").date()
                completed = row[5] if len(row) > 5 else "No"

                if now <= date_value <= end and str(completed).lower() != "yes":
                    items.append({
                        "type": "Vaccination",
                        "record_type": "vaccination",
                        "record_id": str(row[0]),
                        "pet_name": pet_names.get(pet_id, "Unknown"),
                        "date": row[3],
                        "details": f"Vaccine: {row[2]} | Veterinarian: {row[4] if len(row) > 4 else ''}",
                    })
            except Exception:
                continue

        for row in self.read_csv(APPOINTMENTS_FILE):
            try:
                pet_id = str(row[1])
                if pet_id not in pet_ids:
                    continue

                date_value = datetime.datetime.strptime(row[2], "%Y-%m-%d").date()
                completed = row[5] if len(row) > 5 else "No"

                if now <= date_value <= end and str(completed).lower() != "yes":
                    items.append({
                        "type": "Appointment",
                        "record_type": "appointment",
                        "record_id": str(row[0]),
                        "pet_name": pet_names.get(pet_id, "Unknown"),
                        "date": row[2],
                        "details": f"Type: {row[3] if len(row) > 3 else ''} | Notes: {row[4] if len(row) > 4 else ''}",
                    })
            except Exception:
                continue

        return items

    def mark_record_done(self, record_type, rec_id):

        if record_type == "vaccination":
            rows = self.read_csv(VACCINATIONS_FILE)
            updated = []
            changed = False

            for row in rows:
                if str(row[0]) == str(rec_id):
                    if len(row) > 5:
                        row[5] = "Yes"
                    else:
                        row = row + ["Yes"]
                    changed = True
                updated.append(row)

            if changed:
                self.write_csv(VACCINATIONS_FILE, ["RecordID", "PetID", "Vaccine", "Date", "Veterinarian", "Completed"], updated)

        elif record_type == "appointment":
            rows = self.read_csv(APPOINTMENTS_FILE)
            updated = []
            changed = False

            for row in rows:
                if str(row[0]) == str(rec_id):
                    if len(row) > 5:
                        row[5] = "Yes"
                    else:
                        row = row + ["Yes"]
                    changed = True
                updated.append(row)

            if changed:
                self.write_csv(APPOINTMENTS_FILE, ["AppointmentID", "PetID", "Date", "Type", "Notes", "Completed"], updated)

        if self.user_role == ADMIN_ROLE:
            self.refresh_dashboard_stats()
            self.load_upcoming()
        else:
            self.show_dashboard()

    # =====================================================
    # PET DETAILS (reusable)
    # =====================================================

    def open_pet_details(self, pet):

        window = tk.Toplevel(self.root)
        window.title("Pet Details")
        window.geometry("750x650")
        window.configure(bg=COLOR_BACKGROUND)

        tk.Label(
            window,
            text=f"🐾 {pet[1]}",
            bg=COLOR_BACKGROUND,
            fg=COLOR_PRIMARY,
            font=("Segoe UI", 20, "bold")
        ).pack(pady=15)

        info = f"""
Type: {pet[2]}

Breed: {pet[3]}

Age: {pet[4]}

Owner: {pet[5]}

Notes: {pet[6]}
"""

        tk.Label(
            window,
            text=info,
            bg=COLOR_BACKGROUND,
            fg=COLOR_DARK,
            font=("Segoe UI", 12)
        ).pack()

        # ================= VACCINATIONS =================
        vacc_header = tk.Frame(window, bg=COLOR_BACKGROUND)
        vacc_header.pack(fill="x", pady=10, padx=20)

        tk.Label(
            vacc_header,
            text="💉 Vaccinations",
            bg=COLOR_BACKGROUND,
            fg=COLOR_DARK,
            font=("Segoe UI", 14, "bold")
        ).pack(side="left")

        vacc_btn = self.create_button(
            vacc_header,
            "💉 Add",
            lambda: self.add_vaccination(pet[0]),
            COLOR_SUCCESS
        )
        vacc_btn.config(width=10, height=1)
        vacc_btn.pack(side="right", padx=(5, 0))

        vacc_tree = ttk.Treeview(
            window,
            columns=("Vaccine", "Date", "Veterinarian", "Completed"),
            show="headings",
            height=4
        )
        vacc_tree.heading("Vaccine", text="Vaccine")
        vacc_tree.heading("Date", text="Date")
        vacc_tree.heading("Veterinarian", text="Veterinarian")
        vacc_tree.heading("Completed", text="Completed")

        vacc_tree.column("Vaccine", width=200)
        vacc_tree.column("Date", width=120)
        vacc_tree.column("Veterinarian", width=200)
        vacc_tree.column("Completed", width=100)

        vacc_tree.pack(fill="x", padx=20)

        vaccinations = self.read_csv(VACCINATIONS_FILE)

        for row in vaccinations:
            if len(row) > 1 and row[1] == str(pet[0]):
                completed = row[5] if len(row) > 5 else "No"
                vacc_tree.insert(
                    "",
                    "end",
                    iid=f"V-{row[0]}",
                    values=(row[2], row[3], row[4] if len(row) > 4 else "", completed)
                )

        # ================= APPOINTMENTS =================
        app_header = tk.Frame(window, bg=COLOR_BACKGROUND)
        app_header.pack(fill="x", pady=10, padx=20)

        tk.Label(
            app_header,
            text="📅 Appointments",
            bg=COLOR_BACKGROUND,
            fg=COLOR_DARK,
            font=("Segoe UI", 14, "bold")
        ).pack(side="left")

        app_btn = self.create_button(
            app_header,
            "📅 Add",
            lambda: self.add_appointment(pet[0]),
            COLOR_WARNING
        )
        app_btn.config(width=10, height=1)
        app_btn.pack(side="right", padx=(5, 0))

        app_tree = ttk.Treeview(
            window,
            columns=("Date", "Type", "Notes", "Completed"),
            show="headings",
            height=4
        )
        app_tree.heading("Date", text="Date")
        app_tree.heading("Type", text="Type")
        app_tree.heading("Notes", text="Notes")
        app_tree.heading("Completed", text="Completed")

        app_tree.column("Date", width=120)
        app_tree.column("Type", width=180)
        app_tree.column("Notes", width=300)
        app_tree.column("Completed", width=100)

        app_tree.pack(fill="x", padx=20)

        appointments = self.read_csv(APPOINTMENTS_FILE)

        for row in appointments:
            if len(row) > 1 and row[1] == str(pet[0]):
                completed = row[5] if len(row) > 5 else "No"
                app_tree.insert(
                    "",
                    "end",
                    iid=f"A-{row[0]}",
                    values=(row[2], row[3] if len(row) > 3 else "", row[4] if len(row) > 4 else "", completed)
                )

    # =====================================================
    # GET SELECTED PET
    # =====================================================

    def get_selected_pet(self):

        selected = self.tree.selection()

        if not selected:

            messagebox.showwarning(
                "Warning",
                "Select a pet first"
            )

            return None

        return self.tree.item(selected[0])["values"]

    # =====================================================
    # ADD PET
    # =====================================================

    def add_pet(self):

        self.pet_form("Add Pet")

    # =====================================================
    # EDIT PET
    # =====================================================

    def edit_pet(self):

        pet = self.get_selected_pet()

        if pet:
            self.pet_form("Edit Pet", pet)

    # =====================================================
    # PET FORM
    # =====================================================

    def pet_form(self, title, pet=None):

        window = tk.Toplevel(self.root)

        window.title(title)
        window.geometry("500x600")
        window.configure(bg=COLOR_BACKGROUND)

        labels = [
            "Name",
            "Type of Pet",
            "Breed",
            "Age",
            "Owner",
            "Notes"
        ]

        entries = {}

        for label in labels:

            tk.Label(
                window,
                text=label,
                bg=COLOR_BACKGROUND,
                fg=COLOR_DARK,
                font=("Segoe UI", 11, "bold")
            ).pack(pady=(10, 0))

            entry = tk.Entry(
                window,
                width=35,
                font=("Segoe UI", 11)
            )

            entry.pack(ipady=6)

            entries[label] = entry

        # ================= AUTO FILL =================

        # ================= AUTO FILL =================

        if pet:

            entries["Name"].insert(0, pet[1])
            entries["Type of Pet"].insert(0, pet[2])
            entries["Breed"].insert(0, pet[3])
            entries["Age"].insert(0, pet[4])
            entries["Owner"].insert(0, pet[5])
            entries["Notes"].insert(0, pet[6])
        elif self.user_role != ADMIN_ROLE:

            entries["Owner"].insert(0, self.current_user)

        # ================= SAVE FUNCTION =================

        def save():

            name = entries["Name"].get().strip()
            type_of_pet = entries["Type of Pet"].get().strip()
            breed = entries["Breed"].get().strip()
            age = entries["Age"].get().strip()
            owner = entries["Owner"].get().strip()
            notes = entries["Notes"].get().strip()

            if not name or not type_of_pet or not breed or not age or not owner:

                messagebox.showerror(
                    "Error",
                    "Please complete all required fields"
                )

                return

            try:
                int(age)

            except:

                messagebox.showerror(
                    "Error",
                    "Age must be a number"
                )

                return

            pets = self.read_csv(PETS_FILE)

            # ================= EDIT =================

            if pet:

                for i in range(len(pets)):

                    if pets[i][0] == str(pet[0]):

                        pets[i] = [
                            pet[0],
                            name,
                            type_of_pet,
                            breed,
                            age,
                            owner,
                            notes
                        ]

            # ================= ADD =================

            else:

                new_id = len(pets) + 1

                pets.append([
                    new_id,
                    name,
                    type_of_pet,
                    breed,
                    age,
                    owner,
                    notes
                ])

            self.write_csv(
                PETS_FILE,
                ["ID", "Name", "Type of Pet", "Breed", "Age", "Owner", "Notes"],
                pets
            )

            if self.user_role == ADMIN_ROLE:
                mapped_account = owner.strip().lower() if owner.strip() else ""
            else:
                mapped_account = self.current_user.strip().lower()

            if mapped_account:
                target_id = pet[0] if pet else new_id
                self.write_pet_account(target_id, mapped_account)

            messagebox.showinfo(
                "Success",
                "Pet Saved Successfully"
            )

            window.destroy()

            if self.user_role == ADMIN_ROLE:
                self.load_pets()
                self.refresh_dashboard_stats()
            else:
                self.show_dashboard()

        # ================= SAVE BUTTON =================

        self.create_button(
            window,
            "💾 SAVE PET",
            save,
            COLOR_SUCCESS
        ).pack(pady=25)

    # =====================================================
    # DELETE PET
    # =====================================================

    def delete_pet(self):

        pet = self.get_selected_pet()

        if not pet:
            return

        confirm = messagebox.askyesno(
            "Confirm",
            f"Delete {pet[1]}?"
        )

        if confirm:

            pets = self.read_csv(PETS_FILE)

            updated = []

            for row in pets:

                if row[0] != str(pet[0]):
                    updated.append(row)

            self.write_csv(
                PETS_FILE,
                ["ID", "Name", "Kind", "Breed", "Age", "Owner", "Notes"],
                updated
            )

            self.load_pets()
            self.refresh_dashboard_stats()

            messagebox.showinfo(
                "Success",
                "Pet Deleted"
            )

    # =====================================================
    # VIEW PET
    # =====================================================

    def view_pet(self):

        pet = self.get_selected_pet()

        if not pet:
            return

        self.open_pet_details(pet)

    # =====================================================
    # PET DETAILS (reusable)
    # =====================================================

    def open_pet_details(self, pet):

        window = tk.Toplevel(self.root)
        window.title("Pet Details")
        window.geometry("750x650")
        window.configure(bg=COLOR_BACKGROUND)

        tk.Label(
            window,
            text=f"🐾 {pet[1]}",
            bg=COLOR_BACKGROUND,
            fg=COLOR_PRIMARY,
            font=("Segoe UI", 20, "bold")
        ).pack(pady=15)

        info = f"""
Type: {pet[2]}

Breed: {pet[3]}

Age: {pet[4]}

Owner: {pet[5]}

Notes: {pet[6]}
"""

        tk.Label(
            window,
            text=info,
            bg=COLOR_BACKGROUND,
            fg=COLOR_DARK,
            font=("Segoe UI", 12)
        ).pack()

        # ================= VACCINATIONS =================
        vacc_header = tk.Frame(window, bg=COLOR_BACKGROUND)
        vacc_header.pack(fill="x", pady=10, padx=20)

        tk.Label(
            vacc_header,
            text="💉 Vaccinations",
            bg=COLOR_BACKGROUND,
            fg=COLOR_DARK,
            font=("Segoe UI", 14, "bold")
        ).pack(side="left")

        vacc_btn = self.create_button(
            vacc_header,
            "💉 Add",
            lambda: self.add_vaccination(pet[0]),
            COLOR_SUCCESS
        )
        vacc_btn.config(width=10, height=1)
        vacc_btn.pack(side="right", padx=(5, 0))

        vacc_tree = ttk.Treeview(
            window,
            columns=("Vaccine", "Date", "Veterinarian", "Completed"),
            show="headings",
            height=4
        )
        vacc_tree.heading("Vaccine", text="Vaccine")
        vacc_tree.heading("Date", text="Date")
        vacc_tree.heading("Veterinarian", text="Veterinarian")
        vacc_tree.heading("Completed", text="Completed")

        vacc_tree.column("Vaccine", width=200)
        vacc_tree.column("Date", width=120)
        vacc_tree.column("Veterinarian", width=200)
        vacc_tree.column("Completed", width=100)

        vacc_tree.pack(fill="x", padx=20)

        vaccinations = self.read_csv(VACCINATIONS_FILE)

        for row in vaccinations:
            if len(row) > 1 and row[1] == str(pet[0]):
                completed = row[5] if len(row) > 5 else "No"
                vacc_tree.insert(
                    "",
                    "end",
                    iid=f"V-{row[0]}",
                    values=(row[2], row[3], row[4] if len(row) > 4 else "", completed)
                )

        # ================= APPOINTMENTS =================
        app_header = tk.Frame(window, bg=COLOR_BACKGROUND)
        app_header.pack(fill="x", pady=10, padx=20)

        tk.Label(
            app_header,
            text="📅 Appointments",
            bg=COLOR_BACKGROUND,
            fg=COLOR_DARK,
            font=("Segoe UI", 14, "bold")
        ).pack(side="left")

        app_btn = self.create_button(
            app_header,
            "📅 Add",
            lambda: self.add_appointment(pet[0]),
            COLOR_WARNING
        )
        app_btn.config(width=10, height=1)
        app_btn.pack(side="right", padx=(5, 0))

        app_tree = ttk.Treeview(
            window,
            columns=("Date", "Type", "Notes", "Completed"),
            show="headings",
            height=4
        )
        app_tree.heading("Date", text="Date")
        app_tree.heading("Type", text="Type")
        app_tree.heading("Notes", text="Notes")
        app_tree.heading("Completed", text="Completed")

        app_tree.column("Date", width=120)
        app_tree.column("Type", width=180)
        app_tree.column("Notes", width=300)
        app_tree.column("Completed", width=100)

        app_tree.pack(fill="x", padx=20)

        appointments = self.read_csv(APPOINTMENTS_FILE)

        for row in appointments:
            if len(row) > 1 and row[1] == str(pet[0]):
                completed = row[5] if len(row) > 5 else "No"
                app_tree.insert(
                    "",
                    "end",
                    iid=f"A-{row[0]}",
                    values=(row[2], row[3] if len(row) > 3 else "", row[4] if len(row) > 4 else "", completed)
                )

    # =====================================================
    # DELETE VACCINATION
    # =====================================================

    def delete_vaccination(self, vacc_tree):
        
        selected = vacc_tree.selection()
        
        if not selected:
            messagebox.showwarning("Warning", "Select a vaccination to delete first")
            return
            
        vacc_id = selected[0]  # Retrieves the iid (might be prefixed like 'V-1')

        # normalize id (strip prefix if present)
        if isinstance(vacc_id, str) and vacc_id.startswith("V-"):
            rec_id = vacc_id.split("-", 1)[1]
        else:
            rec_id = vacc_id
        
        confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete this vaccination?")
        
        if confirm:
            vaccinations = self.read_csv(VACCINATIONS_FILE)
            
            # Keep all rows EXCEPT the one matching the selected ID
            updated = [row for row in vaccinations if str(row[0]) != str(rec_id)]
            
            self.write_csv(
                VACCINATIONS_FILE,
                ["RecordID", "PetID", "Vaccine", "Date", "Veterinarian", "Completed"],
                updated
            )
            
            # Remove from the visible table
            vacc_tree.delete(selected[0])
            messagebox.showinfo("Success", "Vaccination Deleted Successfully")

    # =====================================================
    # DELETE APPOINTMENT
    # =====================================================

    def delete_appointment(self, app_tree):
        
        selected = app_tree.selection()
        
        if not selected:
            messagebox.showwarning("Warning", "Select an appointment to delete first")
            return
            
        app_id = selected[0]  # Retrieves the iid (might be prefixed like 'A-1')

        # normalize id (strip prefix if present)
        if isinstance(app_id, str) and app_id.startswith("A-"):
            rec_id = app_id.split("-", 1)[1]
        else:
            rec_id = app_id
        
        confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete this appointment?")
        
        if confirm:
            appointments = self.read_csv(APPOINTMENTS_FILE)
            
            # Keep all rows EXCEPT the one matching the selected ID
            updated = [row for row in appointments if str(row[0]) != str(rec_id)]
            
            self.write_csv(
                APPOINTMENTS_FILE,
                ["AppointmentID", "PetID", "Date", "Type", "Notes", "Completed"],
                updated
            )
            
            # Remove from the visible table
            app_tree.delete(selected[0])
            messagebox.showinfo("Success", "Appointment Deleted Successfully")

    # =====================================================
    # ADD VACCINATION
    # =====================================================

    def add_vaccination(self, pet_id):

        window = tk.Toplevel(self.root)
        window.title("Add Vaccination")
        window.geometry("400x350")
        window.configure(bg=COLOR_BACKGROUND)

        fields = ["Vaccine", "Date YYYY-MM-DD", "Veterinarian"]

        entries = {}

        for field in fields:

            tk.Label(
                window,
                text=field,
                bg=COLOR_BACKGROUND,
                fg=COLOR_DARK,
                font=("Segoe UI", 11, "bold")
            ).pack(pady=(10, 0))

            entry = tk.Entry(window, width=30, font=("Segoe UI", 11))
            entry.pack(ipady=5)

            entries[field] = entry

        def save():

            vaccine = entries["Vaccine"].get()
            date = entries["Date YYYY-MM-DD"].get()
            vet = entries["Veterinarian"].get()

            try:
                datetime.datetime.strptime(date, "%Y-%m-%d")
            except:
                messagebox.showerror("Error", "Invalid date format")
                return

            confirm = messagebox.askyesno("Confirm", "Add this vaccination?")

            if not confirm:
                return

            data = self.read_csv(VACCINATIONS_FILE)

            new_id = len(data) + 1

            data.append([
                new_id,
                pet_id,
                vaccine,
                date,
                vet
            ])

            self.write_csv(
                VACCINATIONS_FILE,
                ["RecordID", "PetID", "Vaccine", "Date", "Veterinarian", "Completed"],
                # ensure Completed column exists for new rows
                [r if len(r) > 5 else r + ["No"] for r in data]
            )

            messagebox.showinfo("Success", "Vaccination Added")

            window.destroy()

            if self.user_role == ADMIN_ROLE:
                self.refresh_dashboard_stats()
                self.load_upcoming()
            else:
                self.show_dashboard()

        self.create_button(
            window,
            "SAVE",
            save,
            COLOR_SUCCESS
        ).pack(pady=20)

    # =====================================================
    # ADD APPOINTMENT
    # =====================================================

    def add_appointment(self, pet_id):

        window = tk.Toplevel(self.root)
        window.title("Add Appointment")
        window.geometry("400x350")
        window.configure(bg=COLOR_BACKGROUND)

        fields = ["Date YYYY-MM-DD", "Type", "Notes"]

        entries = {}

        for field in fields:

            tk.Label(
                window,
                text=field,
                bg=COLOR_BACKGROUND,
                fg=COLOR_DARK,
                font=("Segoe UI", 11, "bold")
            ).pack(pady=(10, 0))

            entry = tk.Entry(window, width=30, font=("Segoe UI", 11))
            entry.pack(ipady=5)

            entries[field] = entry

        def save():

            date = entries["Date YYYY-MM-DD"].get()
            type_ = entries["Type"].get()
            notes = entries["Notes"].get()

            try:
                datetime.datetime.strptime(date, "%Y-%m-%d")
            except:
                messagebox.showerror("Error", "Invalid date format")
                return

            confirm = messagebox.askyesno("Confirm", "Add this appointment?")

            if not confirm:
                return

            data = self.read_csv(APPOINTMENTS_FILE)

            new_id = len(data) + 1

            data.append([
                new_id,
                pet_id,
                date,
                type_,
                notes
            ])

            self.write_csv(
                APPOINTMENTS_FILE,
                ["AppointmentID", "PetID", "Date", "Type", "Notes", "Completed"],
                [r if len(r) > 5 else r + ["No"] for r in data]
            )

            messagebox.showinfo("Success", "Appointment Added")

            window.destroy()

            if self.user_role == ADMIN_ROLE:
                self.refresh_dashboard_stats()
                self.load_upcoming()
            else:
                self.show_dashboard()

        self.create_button(
            window,
            "SAVE",
            save,
            COLOR_SUCCESS
        ).pack(pady=20)

    # =====================================================
    # HELPERS FOR UPCOMING
    # =====================================================

    def get_pet_name(self, pet_id):

        pets = self.read_csv(PETS_FILE)

        for p in pets:
            if str(p[0]) == str(pet_id):
                return p[1]

        return "Unknown"

    def get_dashboard_stats(self):

        pets = self.read_csv(PETS_FILE)
        vaccinations = self.read_csv(VACCINATIONS_FILE)
        appointments = self.read_csv(APPOINTMENTS_FILE)

        pet_ids = self.get_user_pet_ids()

        now = datetime.date.today()
        end = now + datetime.timedelta(days=30)

        def is_upcoming(row, date_index, completed_index):

            try:
                date_value = datetime.datetime.strptime(row[date_index], "%Y-%m-%d").date()
            except Exception:
                return False

            completed = row[completed_index] if len(row) > completed_index else "No"
            return str(row[1]) in pet_ids and now <= date_value <= end and str(completed).lower() != "yes"

        return {
            "pets": len(pet_ids),
            "vaccinations": sum(1 for row in vaccinations if len(row) > 1 and is_upcoming(row, 3, 5)),
            "appointments": sum(1 for row in appointments if len(row) > 1 and is_upcoming(row, 2, 5)),
        }

    def refresh_dashboard_stats(self):

        if not hasattr(self, "dashboard_stat_labels"):
            return

        stats = self.get_dashboard_stats()

        for label, key in (("Pets", "pets"), ("Vaccinations", "vaccinations"), ("Appointments", "appointments")):
            widget = self.dashboard_stat_labels.get(label)
            if widget is not None:
                widget.config(text=str(stats[key]))

    def load_upcoming(self):

        # clear existing
        try:
            for item in self.upcoming_tree.get_children():
                self.upcoming_tree.delete(item)
        except Exception:
            pass

        # determine days
        try:
            days = int(self.days_var.get())
        except Exception:
            days = 30
            self.days_var.set("30")

        now = datetime.date.today()
        end = now + datetime.timedelta(days=days)

        # load pets map
        pets = self.read_csv(PETS_FILE)

        pet_ids = self.get_user_pet_ids()

        pet_names = {str(p[0]): p[1] for p in pets if str(p[0]) in pet_ids}

        # vaccinations
        vaccinations = self.read_csv(VACCINATIONS_FILE)

        for row in vaccinations:
            try:
                r_id = row[0]
                pet_id = row[1]
                vaccine = row[2]
                date_str = row[3]
                details = row[4] if len(row) > 4 else ""
                completed = row[5] if len(row) > 5 else "No"

                d = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()

                if str(pet_id) not in pet_ids:
                    continue

                if now <= d <= end and str(completed).lower() != "yes":
                    pet_name = pet_names.get(str(pet_id), "Unknown")
                    iid = f"V-{r_id}"
                    self.upcoming_tree.insert("", "end", iid=iid, values=("Vaccination", pet_name, date_str, vaccine, iid))

            except Exception:
                continue

        # appointments
        appointments = self.read_csv(APPOINTMENTS_FILE)

        for row in appointments:
            try:
                a_id = row[0]
                pet_id = row[1]
                date_str = row[2]
                atype = row[3] if len(row) > 3 else ""
                notes = row[4] if len(row) > 4 else ""
                completed = row[5] if len(row) > 5 else "No"

                d = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()

                if str(pet_id) not in pet_ids:
                    continue

                if now <= d <= end and str(completed).lower() != "yes":
                    pet_name = pet_names.get(str(pet_id), "Unknown")
                    iid = f"A-{a_id}"
                    self.upcoming_tree.insert("", "end", iid=iid, values=("Appointment", pet_name, date_str, atype, iid))

            except Exception:
                continue

    def mark_done_upcoming(self):

        sel = self.upcoming_tree.selection()

        if not sel:
            messagebox.showwarning("Warning", "Select an upcoming item first")
            return

        iid = sel[0]

        # determine type
        if iid.startswith("V-"):
            # vaccination
            rec_id = iid.split("-", 1)[1]
            vaccinations = self.read_csv(VACCINATIONS_FILE)
            updated = []
            changed = False

            for row in vaccinations:
                if str(row[0]) == str(rec_id):
                    # ensure Completed column exists
                    if len(row) > 5:
                        row[5] = "Yes"
                    else:
                        row = row + ["Yes"]
                    changed = True

                updated.append(row)

            if changed:
                self.write_csv(VACCINATIONS_FILE, ["RecordID", "PetID", "Vaccine", "Date", "Veterinarian", "Completed"], updated)
                messagebox.showinfo("Success", "Marked vaccination done")
                self.refresh_dashboard_stats()

        elif iid.startswith("A-"):
            # appointment
            rec_id = iid.split("-", 1)[1]
            appointments = self.read_csv(APPOINTMENTS_FILE)
            updated = []
            changed = False

            for row in appointments:
                if str(row[0]) == str(rec_id):
                    if len(row) > 5:
                        row[5] = "Yes"
                    else:
                        row = row + ["Yes"]
                    changed = True

                updated.append(row)

            if changed:
                self.write_csv(APPOINTMENTS_FILE, ["AppointmentID", "PetID", "Date", "Type", "Notes", "Completed"], updated)
                messagebox.showinfo("Success", "Marked appointment done")
                self.refresh_dashboard_stats()

        else:
            messagebox.showwarning("Warning", "Unknown item selected")

        # refresh
        self.load_upcoming()

# =====================================================
# CLI / MAIN
# =====================================================


def _count_csv_rows(path):

    if not os.path.exists(path):
        return 0

    with open(path, "r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        # skip header
        next(reader, None)
        return sum(1 for _ in reader)


def print_summary():

    pets = _count_csv_rows(PETS_FILE)
    vaccs = _count_csv_rows(VACCINATIONS_FILE)
    apps = _count_csv_rows(APPOINTMENTS_FILE)

    print("PawHealth summary")
    print(f"Pets: {pets}")
    print(f"Vaccinations: {vaccs}")
    print(f"Appointments: {apps}")


if __name__ == "__main__":

    # Headless/CI friendly: `python main.py --cli` prints a summary and exits
    if "--cli" in sys.argv or os.environ.get("PAWHEALTH_CLI", "") == "1":
        print_summary()
        sys.exit(0)

    root = tk.Tk()

    app = PawHealthApp(root)

    root.mainloop()