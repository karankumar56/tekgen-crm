import tkinter as tk 
from tkinter import ttk, messagebox, filedialog
import pymysql
import csv
import os
import sys
from PIL import Image, ImageTk  

#configurations of database
DB_NAME = "certificate_database" 
DB_USER = "avnadmin"  
DB_PASS = "AVNS_Y7_vnHuKLOTcbv47Hki"  
DB_HOST = "certificate-records-tkgendb.j.aivencloud.com"  
DB_PORT = 22502  
TABLE_NAME = "certificates" 
SSL_CA_PATH = "ca.pem" 

# Resource Path Helper
def get_resource_path(filename):
    """Returns the correct path to resources, whether running as a script or bundled .exe."""
    if getattr(sys, 'frozen', False):  
        base_path = sys._MEIPASS
    else:  
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, filename)

#Main App code
class CertificateApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Tekgen's Database")
        self.root.geometry("1100x700")
        self.root.configure(bg="#f5f5f5")

        #icon/logo
        try:
            logo_path = get_resource_path("logo.png")
            logo_img = Image.open(logo_path)
            logo_photo = ImageTk.PhotoImage(logo_img)
            self.root.iconphoto(False, logo_photo)
        except Exception:
            pass

        # Background image
        try:
            logo_path = get_resource_path("logo.png")
            self.background = Image.open(logo_path).resize((1100, 700))
            self.bg_image = ImageTk.PhotoImage(self.background)
            self.bg_label = tk.Label(self.root, image=self.bg_image)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except Exception as e:
            messagebox.showerror("Error", f"Error setting background image: {e}")

        # Title
        title = tk.Label(self.root, text="Tekgen's Certificate Record Manager",
                         font=("Helvetica", 20, "bold"), bg="#4CAF50", fg="white")
        title.pack(pady=10)

        # footer
        footer = tk.Label(self.root, text="Designed by Karan Kumar", font=("Helvetica", 10), bg="#4CAF50", fg="#fff")
        footer.pack(side=tk.BOTTOM, pady=5)

       
        self.input_frame = tk.Frame(self.root, bg="#ffffff", bd=2, relief="ridge")
        self.input_frame.place(x=20, y=60, width=350, height=620)

        self.create_input_fields()

       
        self.filter_frame = tk.Frame(self.root, bg="#ffffff", bd=2, relief="ridge")
        self.filter_frame.place(x=390, y=650, width=560, height=40)
        self.create_filter()

        
        self.table_frame = tk.Frame(self.root, bg="#ffffff", bd=2, relief="ridge")
        self.table_frame.place(x=390, y=60, width=680, height=580)
        self.create_table()

        self.fetch_records()

    
        export_btn = tk.Button(self.root, text="Export as CSV", command=self.export_csv,
                               bg="#4CAF50", fg="white", font=("Helvetica", 10, "bold"), relief="flat")
        export_btn.place(x=960, y=660)

    #Connect to Aiven MySQL
    def connect_db(self):
        try:
            ssl_ca_path = get_resource_path(SSL_CA_PATH)
            conn = pymysql.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASS,
                database=DB_NAME,
                port=DB_PORT,
                ssl={"ca": ssl_ca_path},
                cursorclass=pymysql.cursors.Cursor,
            )
            return conn
        except Exception as err:
            messagebox.showerror("Error", f"Error connecting to the database: {err}")
            return None

    #Input Fields
    def create_input_fields(self):
        labels = ["Student Name", "Certificate No.", "Availability", "Date", "Collected By", "Remarks"]
        self.entries = []
        for i, label in enumerate(labels):
            l = tk.Label(self.input_frame, text=label, font=("Helvetica", 10), bg="#ffffff")
            l.grid(row=i, column=0, padx=10, pady=8, sticky="w")
            e = tk.Entry(self.input_frame, font=("Helvetica", 10), bd=2, relief="solid")
            e.grid(row=i, column=1, padx=10, pady=8)
            self.entries.append(e)

        btn_frame = tk.Frame(self.input_frame, bg="#ffffff")
        btn_frame.grid(row=7, columnspan=2, pady=20)

        tk.Button(btn_frame, text="Add", command=self.add_record, bg="#4CAF50", fg="white", font=("Helvetica", 10, "bold")).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="Update", command=self.update_record, bg="#2196F3", fg="white", font=("Helvetica", 10, "bold")).grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="Delete", command=self.delete_record, bg="#f44336", fg="white", font=("Helvetica", 10, "bold")).grid(row=0, column=2, padx=5)
        tk.Button(btn_frame, text="Clear", command=self.clear_inputs, bg="#9E9E9E", fg="white", font=("Helvetica", 10, "bold")).grid(row=0, column=3, padx=5)

   
    def create_filter(self):
        tk.Label(self.filter_frame, text="Filter by Student Name:", bg="#ffffff").pack(side=tk.LEFT, padx=5)
        self.filter_entry = tk.Entry(self.filter_frame, width=30, bd=2, relief="solid")
        self.filter_entry.pack(side=tk.LEFT, padx=5)
        tk.Button(self.filter_frame, text="Apply", command=self.filter_records, bg="#FF9800", fg="white", font=("Helvetica", 10, "bold")).pack(side=tk.LEFT, padx=5)
        tk.Button(self.filter_frame, text="Reset", command=self.fetch_records, bg="#9E9E9E", fg="white", font=("Helvetica", 10, "bold")).pack(side=tk.LEFT, padx=5)

    # Table
    def create_table(self):
        columns = ("id", "student", "number", "availability", "date", "by", "remarks")
        self.tree = ttk.Treeview(self.table_frame, columns=columns, show="headings")

        vsb = ttk.Scrollbar(self.table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(self.table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        self.table_frame.grid_rowconfigure(0, weight=1)
        self.table_frame.grid_columnconfigure(0, weight=1)

        headings = ["ID", "Student", "Cert No.", "Availability", "Date", "Collected By", "Remarks"]
        for i in range(len(columns)):
            self.tree.heading(columns[i], text=headings[i])
            self.tree.column(columns[i], width=100, anchor="center")

        self.tree.bind("<ButtonRelease-1>", self.get_selected_row)

    
    def fetch_records(self):
        conn = self.connect_db()
        if conn is not None:
            cur = conn.cursor()
            cur.execute(f"SELECT * FROM {TABLE_NAME}")
            rows = cur.fetchall()
            self.tree.delete(*self.tree.get_children())
            for row in rows:
                row = [col if col is not None else "" for col in row]
                self.tree.insert("", tk.END, values=row)
            conn.close()

    
    def filter_records(self):
        name_filter = self.filter_entry.get()
        conn = self.connect_db()
        if conn is not None:
            cur = conn.cursor()
            cur.execute(f"SELECT * FROM {TABLE_NAME} WHERE STUDENT_NAME LIKE %s", (f"%{name_filter}%",))
            rows = cur.fetchall()
            self.tree.delete(*self.tree.get_children())
            for row in rows:
                row = [col if col is not None else "" for col in row]
                self.tree.insert("", tk.END, values=row)
            conn.close()

   
    def add_record(self):
        data = [e.get() for e in self.entries]
        conn = self.connect_db()
        if conn is not None:
            cur = conn.cursor()
            try:
                cur.execute(
                    f"""INSERT INTO {TABLE_NAME}
                        (STUDENT_NAME, CERTIFICATE_NUMBER, AVAILABLITY_OFFICE_COLLECTED,
                         DATE_OF_CERTIFICATE_COLLECTION, CERTIFICATE_COLLECTED_BY, REMARKS)
                        VALUES (%s, %s, %s, %s, %s, %s)""",
                    data
                )
                conn.commit()
                messagebox.showinfo("Success", "Record added successfully!")
                conn.close()
                self.fetch_records()
                self.clear_inputs()
            except Exception as e:
                messagebox.showerror("Error", f"Error adding record: {e}")

    
    def update_record(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showerror("Error", "No record selected")
            return
        row_id = self.tree.item(selected)['values'][0]
        data = [e.get() for e in self.entries]
        conn = self.connect_db()
        if conn is not None:
            cur = conn.cursor()
            try:
                cur.execute(
                    f"""UPDATE {TABLE_NAME}
                        SET STUDENT_NAME=%s, CERTIFICATE_NUMBER=%s, AVAILABLITY_OFFICE_COLLECTED=%s,
                            DATE_OF_CERTIFICATE_COLLECTION=%s, CERTIFICATE_COLLECTED_BY=%s, REMARKS=%s
                        WHERE SERIAL_NO=%s""",
                    (*data, row_id)
                )
                conn.commit()
                messagebox.showinfo("Success", "Record updated successfully!")
                conn.close()
                self.fetch_records()
                self.clear_inputs()
            except Exception as e:
                messagebox.showerror("Error", f"Error updating record: {e}")

   
    def delete_record(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showerror("Error", "No record selected")
            return
        row_id = self.tree.item(selected)['values'][0]
        conn = self.connect_db()
        if conn is not None:
            cur = conn.cursor()
            try:
                cur.execute(f"DELETE FROM {TABLE_NAME} WHERE SERIAL_NO=%s", (row_id,))
                conn.commit()
                messagebox.showinfo("Success", "Record deleted successfully!")
                conn.close()
                self.fetch_records()
                self.clear_inputs()
            except Exception as e:
                messagebox.showerror("Error", f"Error deleting record: {e}")

    
    def get_selected_row(self, event):
        selected = self.tree.focus()
        if not selected:
            return
        values = self.tree.item(selected)['values']
        for i in range(len(self.entries)):
            self.entries[i].delete(0, tk.END)
            self.entries[i].insert(0, values[i+1])

   
    def clear_inputs(self):
        for entry in self.entries:
            entry.delete(0, tk.END)

    #Export to CSV
    def export_csv(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[["CSV files", "*.csv"]])
        if not file_path:
            return
        conn = self.connect_db()
        if conn is not None:
            cur = conn.cursor()
            cur.execute(f"SELECT * FROM {TABLE_NAME}")
            rows = cur.fetchall()
            conn.close()
            with open(file_path, mode="w", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["ID", "Student Name", "Certificate No.", "Availability", "Date", "Collected By", "Remarks"])
                for row in rows:
                    row = [col if col is not None else "" for col in row]
                    writer.writerow(row)
            messagebox.showinfo("Success", "Data exported successfully")

# Login
def show_login():
    def login():
        if username.get() == "admin" and password.get() == "admin":
            login_win.destroy()
            main()
        else:
            messagebox.showerror("Error", "Invalid Credentials")

    login_win = tk.Tk()
    login_win.title("Tekgen Login")
    login_win.geometry("300x200")
    login_win.configure(bg="#f0f0f0")

    try:
        login_logo_path = get_resource_path("logo.png")
        login_logo = Image.open(login_logo_path).resize((100, 100))
        login_logo_photo = ImageTk.PhotoImage(login_logo)
        login_logo_label = tk.Label(login_win, image=login_logo_photo, bg="#f0f0f0")
        login_logo_label.image = login_logo_photo
        login_logo_label.pack(pady=15)
    except Exception:
        pass

    tk.Label(login_win, text="Username:", bg="#f0f0f0").pack(pady=5)
    username = tk.Entry(login_win)
    username.pack(pady=5)
    tk.Label(login_win, text="Password:", bg="#f0f0f0").pack(pady=5)
    password = tk.Entry(login_win, show="*")
    password.pack(pady=5)

    tk.Button(login_win, text="Login", command=login, bg="#2196F3", fg="white").pack(pady=15)
    login_win.mainloop()

# app launch
def main():
    root = tk.Tk()
    app = CertificateApp(root)
    root.mainloop()

if __name__ == "__main__":
    show_login()
