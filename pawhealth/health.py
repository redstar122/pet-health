import tkinter as tk
from tkinter import messagebox, ttk
import csv
import os

class PawHealthApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PawHealth Tracker")
        self.geometry("900x700")
        self.configure(bg="#F4F6F9")
        
        # Application state trackers
        self.current_user = None
        self.current_role = None
        self.selected_record_idx = None  # Tracks item picked for Editing/Deletion
        
        self.bootstrap_databases()
        
        self.main_container = tk.Frame(self, bg="#F4F6F9")
        self.main_container.pack(fill="both", expand=True)
        
        # Start at the Secure Access Control gate
        self.load_login_view()

    def bootstrap_databases(self):
        """Creates physical files if they are missing from local directory."""
        if not os.path.exists("users.txt"):
            with open("users.txt", "w") as f:
                f.write("admin,admin123,Admin\nowner1,owner123,User\n")
        if not os.path.exists("pets.csv"):
            with open("pets.csv", "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["PetName", "Breed", "Age", "Vaccine", "Appointment"])

    def read_csv_records(self):
        """Helper to extract current files dataset into list rows."""
        records = []
        if os.path.exists("pets.csv"):
            with open("pets.csv", "r") as f:
                reader = csv.reader(f)
                next(reader, None)  # Skip header row safely
                for row in reader:
                    if row:
                        records.append(row)
        return records

    def write_csv_records(self, records):
        """Helper to fully rewrite database during update/deletion cycles."""
        with open("pets.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["PetName", "Breed", "Age", "Vaccine", "Appointment"])
            for row in records:
                writer.writerow(row)

    def clear_container(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()

    def load_login_view(self):
        self.clear_container()
        
        login_bg = tk.Frame(self.main_container, bg="#F4F6F9")
        login_bg.place(relx=0.5, rely=0.5, anchor="center")
        
        frame = tk.Frame(login_bg, bg="white", highlightbackground="#E2E8F0", highlightthickness=1, padx=40, pady=40)
        frame.pack()
        
        tk.Label(frame, text="PawHealth System Gateway", font=("Arial", 16, "bold"), bg="white", fg="#1E293B").grid(row=0, column=0, columnspan=2, pady=(0, 25))
        
        tk.Label(frame, text="Username:", bg="white", fg="#475569", font=("Arial", 11)).grid(row=1, column=0, sticky="w", pady=6)
        u_entry = tk.Entry(frame, width=22, bg="#FFFFFF", fg="#000000", insertbackground="black", highlightbackground="#CBD5E1", highlightthickness=1)
        u_entry.grid(row=1, column=1, pady=6, padx=5)
        
        tk.Label(frame, text="Password:", bg="white", fg="#475569", font=("Arial", 11)).grid(row=2, column=0, sticky="w", pady=6)
        p_entry = tk.Entry(frame, show="*", width=22, bg="#FFFFFF", fg="#000000", insertbackground="black", highlightbackground="#CBD5E1", highlightthickness=1)
        p_entry.grid(row=2, column=1, pady=6, padx=5)
        
        def login_action():
            user = u_entry.get().strip()
            pwd = p_entry.get().strip()
            
            with open("users.txt", "r") as f:
                for line in f:
                    parts = line.strip().split(",")
                    if len(parts) == 3:
                        u, p, r = parts
                        if u == user and p == pwd:
                            self.current_user = user
                            self.current_role = r
                            messagebox.showinfo("Access Granted", f"System role '{r}' verified.")
                            self.load_dashboard_view()
                            return
            messagebox.showerror("Auth Error", "Bad matching credentials.")

        tk.Button(frame, text="Authenticate", command=login_action, highlightbackground="white", font=("Arial", 11, "bold"), fg="#4F46E5").grid(row=3, column=0, columnspan=2, pady=(20, 0))

    def load_dashboard_view(self):
        self.clear_container()
        self.selected_record_idx = None  # Reset tracking on view load
        
        # Top Global Navigation Banner
        header = tk.Frame(self.main_container, bg="#4F46E5", height=60)
        header.pack(fill="x")
        tk.Label(header, text=f"🐾 PawHealth Panel — User: {self.current_user} ({self.current_role})", fg="white", bg="#4F46E5", font=("Arial", 14, "bold")).pack(side="left", padx=20, pady=15)
        tk.Button(header, text="Log Out", command=self.load_login_view, highlightbackground="#4F46E5", fg="#EF4444", font=("Arial", 10, "bold")).pack(side="right", padx=20, pady=15)
        
        body = tk.Frame(self.main_container, bg="#F4F6F9")
        body.pack(fill="both", expand=True, padx=20, pady=20)
        
        # LEFT INTERFACE PANEL (Form inputs or Read-Only messaging depending on role)
        left_panel = tk.Frame(body, bg="white", highlightbackground="#E2E8F0", highlightthickness=1, padx=20, pady=20)
        left_panel.pack(side="left", fill="both", expand=True, padx=10)
        
        # RIGHT INTERFACE PANEL (Always houses the data monitoring table view)
        right_panel = tk.Frame(body, bg="white", highlightbackground="#E2E8F0", highlightthickness=1, padx=15, pady=15)
        right_panel.pack(side="right", fill="both", expand=True, padx=10)
        
        tk.Label(right_panel, text="Live Health & Vaccine Records", font=("Arial", 13, "bold"), bg="white", fg="#1E293B").pack(anchor="w", pady=(0, 10))
        
        # Listbox for records display
        listbox = tk.Listbox(right_panel, bg="#F8FAFC", fg="#000000", highlightbackground="#E2E8F0", font=("Courier New", 11), bd=0)
        listbox.pack(fill="both", expand=True, pady=5)
        
        def reload_listbox():
            listbox.delete(0, tk.END)
            records = self.read_csv_records()
            for i, r in enumerate(records):
                listbox.insert("end", f"[{i}] Pet: {r[0]} ({r[1]}) | Age: {r[2]}")
                listbox.insert("end", f"    🛡️ Vac: {r[3]}")
                listbox.insert("end", f"    📅 Next Visit: {r[4]}")
                listbox.insert("end", " ──────────────────────────────────────────")
        
        reload_listbox()

        # --- ADMIN VIEW LOGIC ---
        if self.current_role == "Admin":
            tk.Label(left_panel, text="🛠️ Record Operations Panel", font=("Arial", 13, "bold"), bg="white", fg="#1E293B").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 15))

            labels = ["Pet Name:", "Breed:", "Age:", "Vaccine Record:", "Next Appt Date:"]
            entries = {}
            
            for idx, text in enumerate(labels):
                tk.Label(left_panel, text=text, bg="white", fg="#475569", font=("Arial", 10)).grid(row=idx+1, column=0, sticky="w", pady=6)
                ent = tk.Entry(left_panel, width=22, bg="#FFFFFF", fg="#000000", insertbackground="black", highlightbackground="#CBD5E1", highlightthickness=1)
                ent.grid(row=idx+1, column=1, pady=6, padx=5)
                entries[text] = ent
            
            # Action: Target item selection sync logic
            def on_item_select(event):
                try:
                    selected_str = listbox.get(listbox.curselection()[0])
                    if "[" in selected_str and "]" in selected_str:
                        idx_str = selected_str.split("]")[0].replace("[", "")
                        self.selected_record_idx = int(idx_str)
                        
                        # Populate entry fields with selected record data
                        current_data = self.read_csv_records()[self.selected_record_idx]
                        entries["Pet Name:"].delete(0, tk.END)
                        entries["Pet Name:"].insert(0, current_data[0])
                        entries["Breed:"].delete(0, tk.END)
                        entries["Breed:"].insert(0, current_data[1])
                        entries["Age:"].delete(0, tk.END)
                        entries["Age:"].insert(0, current_data[2])
                        entries["Vaccine Record:"].delete(0, tk.END)
                        entries["Vaccine Record:"].insert(0, current_data[3])
                        entries["Next Appt Date:"].delete(0, tk.END)
                        entries["Next Appt Date:"].insert(0, current_data[4])
                except IndexError:
                    pass

            listbox.bind("<<ListboxSelect>>", on_item_select)

            # Action: Create/Add
            def add_record():
                n, b, a, v, ap = entries["Pet Name:"].get().strip(), entries["Breed:"].get().strip(), entries["Age:"].get().strip(), entries["Vaccine Record:"].get().strip(), entries["Next Appt Date:"].get().strip()
                if not n or not b or not a:
                    messagebox.showwarning("Validation Error", "Name, Breed, and Age fields are required.")
                    return
                records = self.read_csv_records()
                records.append([n, b, a, v, ap])
                self.write_csv_records(records)
                messagebox.showinfo("Success", f"Successfully recorded new log for {n}.")
                self.load_dashboard_view()

            # Action: Edit/Modify
            def edit_record():
                if self.selected_record_idx is None:
                    messagebox.showwarning("Selection Required", "Click a row header from the list tracking space on the right first to edit.")
                    return
                n, b, a, v, ap = entries["Pet Name:"].get().strip(), entries["Breed:"].get().strip(), entries["Age:"].get().strip(), entries["Vaccine Record:"].get().strip(), entries["Next Appt Date:"].get().strip()
                
                records = self.read_csv_records()
                records[self.selected_record_idx] = [n, b, a, v, ap]
                self.write_csv_records(records)
                messagebox.showinfo("Updated", "Record change successfully written back to CSV.")
                self.load_dashboard_view()

            # Action: Delete/Remove
            def delete_record():
                if self.selected_record_idx is None:
                    messagebox.showwarning("Selection Required", "Select the record entry block from listbox to drop.")
                    return
                records = self.read_csv_records()
                deleted_item = records.pop(self.selected_record_idx)
                self.write_csv_records(records)
                messagebox.showinfo("Removed", f"Dropped historical logs for {deleted_item[0]}.")
                self.load_dashboard_view()

            # Control Layout grid placements
            btn_frame = tk.Frame(left_panel, bg="white")
            btn_frame.grid(row=6, column=0, columnspan=2, pady=20)
            
            tk.Button(btn_frame, text="➕ Add Pet", command=add_record, highlightbackground="white", fg="#10B981", font=("Arial", 10, "bold"), width=10).pack(side="left", padx=4)
            tk.Button(btn_frame, text="✏️ Edit/Update", command=edit_record, highlightbackground="white", fg="#F59E0B", font=("Arial", 10, "bold"), width=11).pack(side="left", padx=4)
            tk.Button(btn_frame, text="🗑️ Delete", command=delete_record, highlightbackground="white", fg="#EF4444", font=("Arial", 10, "bold"), width=10).pack(side="left", padx=4)
            
            tk.Label(left_panel, text="💡 Tip: Select any entry card on the right list\nto automatically populate fields for updating or deleting.", bg="#F8FAFC", fg="#64748B", font=("Arial", 9, "italic"), wraplength=260, justify="center").grid(row=7, column=0, columnspan=2, pady=10)

        # --- REGULAR USER VIEW LOGIC ---
        else:
            tk.Label(left_panel, text="📋 Pet Owner Dashboard", font=("Arial", 13, "bold"), bg="white", fg="#1E293B").pack(anchor="w", pady=(0, 15))
            
            info_box = tk.Frame(left_panel, bg="#EFF6FF", highlightbackground="#BFDBFE", highlightthickness=1, padx=15, pady=15)
            info_box.pack(fill="x", pady=10)
            tk.Label(info_box, text="💡 Client Information View", font=("Arial", 11, "bold"), bg="#EFF6FF", fg="#1E40AF").pack(anchor="w", pady=2)
            tk.Label(info_box, text="Welcome to your medical record access space. You can view vaccine listings and upcoming clinician visit queues directly from the live registry logs.", font=("Arial", 10), bg="#EFF6FF", fg="#1E40AF", justify="left", wraplength=240).pack(anchor="w", pady=5)
            
            notice_box = tk.Frame(left_panel, bg="#FEF3C7", highlightbackground="#FDE68A", highlightthickness=1, padx=15, pady=15)
            notice_box.pack(fill="x", pady=10)
            tk.Label(notice_box, text="🔒 Read-Only Credentials", font=("Arial", 11, "bold"), bg="#FEF3C7", fg="#92400E").pack(anchor="w", pady=2)
            tk.Label(notice_box, text="Regular client user accounts are locked out of operational editing databases. To file new vaccine updates or clear records, contact your supervising desk administrator.", font=("Arial", 10, "italic"), bg="#FEF3C7", fg="#92400E", justify="left", wraplength=240).pack(anchor="w", pady=5)

if __name__ == "__main__":
    app = PawHealthApp()
    app.mainloop()