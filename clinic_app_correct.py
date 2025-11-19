# ---------------------------------------------------------------
# clinic_app_pro_v4.py — Final Version with Analytics & Fixes
# ---------------------------------------------------------------
#  - Sidebar dashboard (Admin/Doctor/Patient)
#  - Analytics tab (Functions: Age & Total Payment)
#  - Smart booking, triggers, procedures, CRUD
#  - Larger fonts + scrollbars + refresh buttons
# ---------------------------------------------------------------

import customtkinter as ctk
from tkinter import ttk, messagebox
import mysql.connector
import bcrypt
from datetime import datetime

# ---------------------- THEME ----------------------
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# ---------------------- DATABASE ----------------------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Btsjkmforever#1",
    "database": "ClinicappointmentBookingSystem"
}

# ---------------------- HELPERS ----------------------
def connect_db():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", str(err))
        return None

def fetch_all(query, params=None):
    conn = connect_db()
    if not conn: return []
    cur = conn.cursor()
    cur.execute(query, params or ())
    rows = cur.fetchall()
    cur.close(); conn.close()
    return rows

def execute(query, params=None):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(query, params or ())
    conn.commit()
    cur.close(); conn.close()

# ---------------------- TABLE POPULATOR ----------------------
def populate_tree(frame, query, params=None):
    """Scrollable, readable table with large font."""
    for w in frame.winfo_children(): w.destroy()
    conn = connect_db(); cur = conn.cursor()
    cur.execute(query, params or ())
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    style = ttk.Style()
    style.configure("Clinic.Treeview",
                    rowheight=36,
                    font=('Segoe UI', 20))
    style.configure("Clinic.Treeview.Heading",
                    font=('Segoe UI', 20, 'bold'))
    tree = ttk.Treeview(frame, columns=cols, show="headings",
                        style="Clinic.Treeview", height=15)
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=180, anchor="center")
    for i, r in enumerate(rows):
        tag = "odd" if i % 2 else "even"
        tree.insert("", "end", values=r, tags=(tag,))
    tree.tag_configure("even", background="#f8f9fa")
    tree.tag_configure("odd", background="#e9ecef")
    vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    hsb = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
    tree.configure(yscroll=vsb.set, xscroll=hsb.set)
    vsb.pack(side="right", fill="y")
    hsb.pack(side="bottom", fill="x")
    tree.pack(fill="both", expand=True)
    cur.close(); conn.close()
    return tree

# =============================================================
# LOGIN WINDOW
# =============================================================
class LoginWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Clinic Login")
        self.geometry("430x340")
        self.resizable(False, False)

        f = ctk.CTkFrame(self, corner_radius=15)
        f.pack(padx=20, pady=20, fill="both", expand=True)

        ctk.CTkLabel(f, text="Clinic Appointment Booking System",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(10,8))
        self.role = ctk.StringVar(value="Patient")
        role_menu = ctk.CTkOptionMenu(f, values=["Patient","Doctor","Admin"],
                                      variable=self.role, command=self.toggle_register)
        role_menu.pack(pady=8)

        self.id_entry = ctk.CTkEntry(f, placeholder_text="User ID / Username")
        self.pass_entry = ctk.CTkEntry(f, placeholder_text="Password", show="*")
        self.id_entry.pack(pady=6, fill="x", padx=40)
        self.pass_entry.pack(pady=6, fill="x", padx=40)

        ctk.CTkButton(f, text="Login", command=self.login_user).pack(pady=10)

        self.reg_btn = ctk.CTkButton(f, text="Register as Patient",
            fg_color="#8ecae6", text_color="black",
            hover_color="#219ebc", command=self.open_register)
        self.reg_btn.pack(pady=(4,10))

    def toggle_register(self, *_):
        if self.role.get()=="Patient": self.reg_btn.pack(pady=(4,10))
        else: self.reg_btn.pack_forget()

    def open_register(self):
        RegisterWindow(self)

    def login_user(self):
        role = self.role.get()
        uid = self.id_entry.get().strip()
        pwd = self.pass_entry.get().strip()
        if not uid or not pwd:
            messagebox.showwarning("Input","Enter all fields")
            return
        if role=="Admin":
            if uid=="admin" and pwd=="admin123":
                self.destroy(); Dashboard(role,"Admin").mainloop()
            else:
                messagebox.showerror("Login","Invalid admin credentials")
            return

        conn=connect_db(); cur=conn.cursor()
        cur.execute(f"SELECT {('pat_id' if role=='Patient' else 'doc_id')}, password "
                    f"FROM {role} WHERE {('pat_id' if role=='Patient' else 'doc_id')}=%s",(uid,))
        row=cur.fetchone(); cur.close(); conn.close()
        if not row: messagebox.showerror("Login",f"{role} not found"); return
        if bcrypt.checkpw(pwd.encode(), row[1].encode()):
            self.destroy(); Dashboard(role,int(row[0])).mainloop()
        else:
            messagebox.showerror("Login","Incorrect password")

# =============================================================
# REGISTRATION WINDOW
# =============================================================
class RegisterWindow(ctk.CTkToplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Patient Registration")
        self.geometry("500x520"); self.resizable(False, False)
        f = ctk.CTkFrame(self, corner_radius=15)
        f.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(f, text="Register New Patient",
                     font=ctk.CTkFont(size=15, weight="bold")).grid(
                     row=0,column=0,columnspan=2,pady=10)

        labels = ["First Name","Last Name","DOB (YYYY-MM-DD)","Gender",
                  "City","Street","Pincode","Phone","Email","Password"]
        self.entries={}
        for i,l in enumerate(labels):
            ctk.CTkLabel(f,text=l).grid(row=i+1,column=0,sticky="e",padx=8,pady=3)
            e=ctk.CTkEntry(f,show="*" if l=="Password" else None)
            e.grid(row=i+1,column=1,padx=6,pady=3); self.entries[l]=e
        self.entries["Gender"]=ctk.CTkOptionMenu(f,values=["M","F","O"])
        self.entries["Gender"].grid(row=4,column=1,padx=6,pady=3)
        ctk.CTkButton(f,text="Register",command=self.register_patient).grid(
            row=12,column=0,columnspan=2,pady=12)

    def register_patient(self):
        vals={k:e.get().strip() for k,e in self.entries.items()}
        if not all(vals.values()):
            messagebox.showwarning("Input","All fields required"); return
        try: datetime.strptime(vals["DOB (YYYY-MM-DD)"],"%Y-%m-%d")
        except: messagebox.showerror("Input","Invalid DOB"); return
        hashed=bcrypt.hashpw(vals["Password"].encode(),bcrypt.gensalt()).decode()
        conn=connect_db(); cur=conn.cursor()
        cur.execute("""INSERT INTO Patient(f_name,l_name,dob,gender,city,street,
                     pincode,password) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (vals["First Name"],vals["Last Name"],vals["DOB (YYYY-MM-DD)"],
                     vals["Gender"],vals["City"],vals["Street"],vals["Pincode"],hashed))
        conn.commit(); pid=cur.lastrowid
        cur.execute("INSERT INTO Patient_phone(pat_id,phone) VALUES(%s,%s)",
                    (pid,vals["Phone"]))
        cur.execute("INSERT INTO Patient_email(pat_id,email) VALUES(%s,%s)",
                    (pid,vals["Email"]))
        conn.commit(); cur.close(); conn.close()
        messagebox.showinfo("Registered",f"Success! Your Patient ID: {pid}")
        self.destroy()

# =============================================================
# DASHBOARD (with Analytics for Admin)
# =============================================================
class Dashboard(ctk.CTk):
    def __init__(self, role, uid):
        super().__init__()
        self.role, self.uid = role, uid
        self.title(f"{role} Dashboard")
        self.geometry("1280x720")

        main = ctk.CTkFrame(self)
        main.pack(fill="both", expand=True)

        # Sidebar
        self.sidebar = ctk.CTkFrame(main, width=200, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")

        self.content = ctk.CTkFrame(main, corner_radius=12)
        self.content.pack(side="right", fill="both", expand=True)

        ctk.CTkLabel(self.sidebar, text=f"{role} Panel",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(20,10))

        # Sidebar items
        if role == "Admin":
            items = [("Doctors", self.show_admin_doctors),
                     ("Patients", self.show_admin_patients),
                     ("Appointments", lambda: self.show_admin_table("Appointment","app_id")),
                     ("Payments", lambda: self.show_admin_table("Payment","pay_id")),
                     ("Prescriptions", lambda: self.show_admin_table("Prescription","pp_id")),
                     ("Analytics", self.show_admin_analytics),
                     ("Logout", self.logout)]
        elif role == "Doctor":
            items = [("Appointments", self.show_doc_appts),
                     ("Prescriptions", self.show_doc_pres),
                     ("Logout", self.logout)]
        else:
            items = [("Appointments", self.show_pat_appts),
                     ("Payments", self.show_pat_pays),
                     ("Prescriptions", self.show_pat_pres),
                     ("Logout", self.logout)]

        for name, cmd in items:
            ctk.CTkButton(self.sidebar, text=name, width=180, height=40,
                          font=ctk.CTkFont(size=15, weight="bold"),
                          corner_radius=8, command=cmd).pack(pady=8, padx=10)

        items[0][1]()  # load first section

    def clear_content(self):
        for w in self.content.winfo_children(): w.destroy()

    # =========================================================
    # ADMIN SECTIONS
    # =========================================================
    def show_admin_patients(self):
        self.clear_content()
        ctk.CTkLabel(self.content, text="Patients",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=8)
        frame = ctk.CTkFrame(self.content)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        tree = populate_tree(frame, "SELECT * FROM Patient")
        ctk.CTkButton(self.content, text="Delete Selected", fg_color="#e63946",
                      command=lambda: self.confirm_delete(tree,"Patient","pat_id")).pack(pady=5)

    def show_admin_doctors(self):
        self.clear_content()
        ctk.CTkLabel(self.content, text="Doctors",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=8)
        form = ctk.CTkFrame(self.content); form.pack(fill="x", pady=5)
        self.dfn=ctk.CTkEntry(form, placeholder_text="First Name", width=120)
        self.dln=ctk.CTkEntry(form, placeholder_text="Last Name", width=120)
        self.dage=ctk.CTkEntry(form, placeholder_text="Age", width=60)
        self.dspec=ctk.CTkEntry(form, placeholder_text="Specialization", width=150)
        self.dpass=ctk.CTkEntry(form, placeholder_text="Password", show="*", width=120)
        for w in [self.dfn,self.dln,self.dage,self.dspec,self.dpass]: w.pack(side="left", padx=4)
        ctk.CTkButton(form,text="Add Doctor",command=self.add_doc).pack(side="left", padx=6)
        self.doc_frame = ctk.CTkFrame(self.content)
        self.doc_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.doc_tree = populate_tree(self.doc_frame,"SELECT doc_id,f_name,l_name,age,specialization FROM Doctor")
        ctk.CTkButton(self.content, text="Delete Selected", fg_color="#e63946",
                      command=lambda: self.confirm_delete(self.doc_tree,"Doctor","doc_id")).pack(pady=5)
        ctk.CTkButton(self.content, text="Refresh", command=self.show_admin_doctors).pack(pady=5)

    def show_admin_table(self, tbl, idc):
        self.clear_content()
        ctk.CTkLabel(self.content, text=tbl,
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=8)
        frame = ctk.CTkFrame(self.content)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        tree = populate_tree(frame, f"SELECT * FROM {tbl}")
        ctk.CTkButton(self.content, text="Delete Selected", fg_color="#e63946",
                      command=lambda: self.confirm_delete(tree,tbl,idc)).pack(pady=5)
        ctk.CTkButton(self.content, text="Refresh",
                      command=lambda t=tbl,i=idc: self.show_admin_table(t,i)).pack(pady=4)

    def show_admin_analytics(self):
        """GUI for running stored functions."""
        self.clear_content()
        ctk.CTkLabel(self.content, text="Analytics (Stored Functions)",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=8)
        form = ctk.CTkFrame(self.content)
        form.pack(fill="x", pady=10)
        ctk.CTkLabel(form, text="Enter Patient ID:",
                     font=ctk.CTkFont(size=14)).pack(side="left", padx=6)
        self.ana_pid = ctk.CTkEntry(form, width=100)
        self.ana_pid.pack(side="left", padx=6)
        ctk.CTkButton(form, text="Get Age", command=self.calc_age).pack(side="left", padx=6)
        ctk.CTkButton(form, text="Get Total Payment", command=self.calc_total).pack(side="left", padx=6)
        ctk.CTkButton(form, text="Refresh", command=self.show_admin_analytics).pack(side="left", padx=6)
        frame = ctk.CTkFrame(self.content)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        populate_tree(frame,
            "SELECT p.pat_id,p.f_name,p.l_name,calculate_patient_age(p.pat_id) AS Age,get_total_payment(p.pat_id) AS Total_Paid FROM Patient p")

    def calc_age(self):
        pid=self.ana_pid.get().strip()
        if not pid: return
        r=fetch_all("SELECT calculate_patient_age(%s)",(pid,))
        messagebox.showinfo("Result", f"Patient Age: {r[0][0]} years")

    def calc_total(self):
        pid=self.ana_pid.get().strip()
        if not pid: return
        r=fetch_all("SELECT get_total_payment(%s)",(pid,))
        messagebox.showinfo("Result", f"Total Payment: ₹{r[0][0]}")

    def add_doc(self):
        vals=[self.dfn.get(),self.dln.get(),self.dage.get(),self.dspec.get(),self.dpass.get()]
        if not all(vals): messagebox.showwarning("Input","All fields required"); return
        hashed=bcrypt.hashpw(vals[4].encode(),bcrypt.gensalt()).decode()
        execute("INSERT INTO Doctor(f_name,l_name,age,specialization,password) VALUES(%s,%s,%s,%s,%s)",
                (vals[0],vals[1],vals[2],vals[3],hashed))
        messagebox.showinfo("Added","Doctor added successfully.")
        self.show_admin_doctors()

    def confirm_delete(self, tree, table, idcol):
        sel=tree.selection()
        if not sel: messagebox.showwarning("Select","Select a row first"); return
        val=tree.item(sel[0])["values"][0]
        if not messagebox.askyesno("Confirm", f"Delete record ({val}) from {table}?"): return
        execute(f"DELETE FROM {table} WHERE {idcol}=%s",(val,))
        messagebox.showinfo("Deleted","Record deleted successfully.")
        self.show_admin_table(table,idcol)

    # =========================================================
    # DOCTOR & PATIENT SECTIONS (same as before)
    # =========================================================
    def show_doc_appts(self):
        self.clear_content()
        ctk.CTkLabel(self.content, text="My Appointments",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=8)
        bar = ctk.CTkFrame(self.content); bar.pack(fill="x", pady=4)
        self.filter = ctk.StringVar(value="All")
        ctk.CTkOptionMenu(bar, values=["All","Today","This Week","This Month"],
                          variable=self.filter, command=lambda _: self.load_doc_appts()).pack(side="left", padx=6)
        ctk.CTkButton(bar, text="Refresh", command=self.load_doc_appts).pack(side="left", padx=6)
        self.doc_app_frame = ctk.CTkFrame(self.content)
        self.doc_app_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.load_doc_appts()

    def load_doc_appts(self):
        f=self.filter.get()
        base=("SELECT a.app_id,a.app_date,a.app_time,a.status,p.pat_id,"
              "CONCAT(p.f_name,' ',p.l_name) AS Patient FROM Appointment a "
              "JOIN Patient p ON a.pat_id=p.pat_id WHERE a.doc_id=%s")
        extra=""
        if f=="Today": extra=" AND a.app_date=CURDATE()"
        elif f=="This Week": extra=" AND YEARWEEK(a.app_date)=YEARWEEK(CURDATE())"
        elif f=="This Month": extra=" AND MONTH(a.app_date)=MONTH(CURDATE()) AND YEAR(a.app_date)=YEAR(CURDATE())"
        populate_tree(self.doc_app_frame, base+extra, (self.uid,))

    def show_doc_pres(self):
        self.clear_content()
        ctk.CTkLabel(self.content, text="Prescriptions",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=8)
        form=ctk.CTkFrame(self.content); form.pack(fill="x", pady=4)
        self.p_app=ctk.CTkEntry(form, placeholder_text="Appointment ID", width=100)
        self.p_med=ctk.CTkEntry(form, placeholder_text="Medicine", width=140)
        self.p_dos=ctk.CTkEntry(form, placeholder_text="Dosage", width=120)
        self.p_dur=ctk.CTkEntry(form, placeholder_text="Duration", width=100)
        for w in [self.p_app,self.p_med,self.p_dos,self.p_dur]: w.pack(side="left", padx=4)
        ctk.CTkButton(form,text="Add",command=self.add_pres).pack(side="left", padx=6)
        ctk.CTkButton(form,text="Refresh",command=self.show_doc_pres).pack(side="left", padx=6)
        self.pres_frame=ctk.CTkFrame(self.content)
        self.pres_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.load_doc_pres()

    def load_doc_pres(self):
        q=("SELECT pr.pp_id,pr.medicine_name,pr.dosage,pr.duration,a.app_id,"
           "p.pat_id,CONCAT(p.f_name,' ',p.l_name) AS Patient "
           "FROM Prescription pr JOIN Appointment a ON pr.app_id=a.app_id "
           "JOIN Patient p ON a.pat_id=p.pat_id WHERE a.doc_id=%s")
        populate_tree(self.pres_frame,q,(self.uid,))

    def add_pres(self):
        v=[self.p_app.get(),self.p_med.get(),self.p_dos.get(),self.p_dur.get()]
        if not all(v): messagebox.showwarning("Input","All fields required"); return
        execute("INSERT INTO Prescription(medicine_name,dosage,duration,app_id) VALUES(%s,%s,%s,%s)",
                (v[1],v[2],v[3],v[0]))
        messagebox.showinfo("Added","Prescription added successfully.")
        self.show_doc_pres()

    # =========================================================
    # PATIENT SECTIONS
    # =========================================================
    def show_pat_appts(self):
        self.clear_content()
        ctk.CTkLabel(self.content, text="Book / View Appointments",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=8)
        form=ctk.CTkFrame(self.content); form.pack(fill="x", pady=4)
        specs=[d[0] for d in fetch_all("SELECT DISTINCT specialization FROM Doctor")]
        self.ap_spec=ctk.CTkOptionMenu(form,values=specs); self.ap_spec.pack(side="left", padx=4)
        self.ap_date=ctk.CTkEntry(form,placeholder_text="Date YYYY-MM-DD",width=130)
        self.ap_date.pack(side="left", padx=4)
        self.ap_time=ctk.CTkEntry(form,placeholder_text="Time HH:MM:SS",width=110)
        self.ap_time.pack(side="left", padx=4)
        ctk.CTkButton(form,text="Book",command=self.smart_book).pack(side="left", padx=6)
        ctk.CTkButton(form,text="Cancel Selected",command=self.cancel_selected).pack(side="left", padx=6)
        ctk.CTkButton(form,text="Refresh",command=self.show_pat_appts).pack(side="left", padx=6)
        self.ap_frame=ctk.CTkFrame(self.content)
        self.ap_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.load_p_appts()

    def load_p_appts(self):
        populate_tree(self.ap_frame,
            "SELECT a.app_id,a.app_date,a.app_time,a.status,d.doc_id,"
            "CONCAT(d.f_name,' ',d.l_name) AS Doctor "
            "FROM Appointment a JOIN Doctor d ON a.doc_id=d.doc_id WHERE a.pat_id=%s",(self.uid,))

    def show_pat_pays(self):
        self.clear_content()
        ctk.CTkLabel(self.content, text="Payments",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=8)
        form=ctk.CTkFrame(self.content); form.pack(fill="x", pady=4)
        self.pay_app=ctk.CTkEntry(form,placeholder_text="Appointment ID",width=100)
        self.pay_amt=ctk.CTkEntry(form,placeholder_text="Amount",width=100)
        self.pay_mode=ctk.CTkOptionMenu(form,values=["Cash","Card","UPI","Insurance"])
        for w in [self.pay_app,self.pay_amt,self.pay_mode]: w.pack(side="left", padx=4)
        ctk.CTkButton(form,text="Pay",command=self.make_payment).pack(side="left", padx=6)
        ctk.CTkButton(form,text="Refresh",command=self.show_pat_pays).pack(side="left", padx=6)
        self.pay_frame=ctk.CTkFrame(self.content)
        self.pay_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.load_p_pays()

    def load_p_pays(self):
        populate_tree(self.pay_frame,"SELECT * FROM Payment WHERE pat_id=%s",(self.uid,))

    def show_pat_pres(self):
        self.clear_content()
        ctk.CTkLabel(self.content, text="Prescriptions",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=8)
        self.pres_frame=ctk.CTkFrame(self.content)
        self.pres_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.load_p_pres()

    def load_p_pres(self):
        populate_tree(self.pres_frame,
            "SELECT p.pp_id,p.medicine_name,p.dosage,p.duration,a.app_id,"
            "d.doc_id,CONCAT(d.f_name,' ',d.l_name) AS Doctor "
            "FROM Prescription p JOIN Appointment a ON p.app_id=a.app_id "
            "JOIN Doctor d ON a.doc_id=d.doc_id WHERE a.pat_id=%s",(self.uid,))

    def smart_book(self):
        spec=self.ap_spec.get(); date=self.ap_date.get().strip(); time=self.ap_time.get().strip()
        if not (spec and date and time): messagebox.showwarning("Input","All fields required"); return
        conn=connect_db(); cur=conn.cursor()
        cur.execute("""
            SELECT doc_id FROM Doctor WHERE specialization=%s
            AND doc_id NOT IN (
              SELECT doc_id FROM Appointment WHERE app_date=%s
              GROUP BY doc_id HAVING COUNT(*)>=10
            ) LIMIT 1
        """,(spec,date))
        d=cur.fetchone()
        if not d:
            messagebox.showinfo("Full","No doctors available for this specialization on that date.")
        else:
            cur.callproc("book_appointment",(0,date,time,self.uid,int(d[0])))
            conn.commit()
            messagebox.showinfo("Booked",f"Appointment booked with Doctor ID {d[0]}")
        cur.close(); conn.close()
        self.load_p_appts()

    def cancel_selected(self):
        try:
            tree=self.ap_frame.winfo_children()[0]; sel=tree.selection()
            if not sel: messagebox.showwarning("Select","Select a row first"); return
            aid=tree.item(sel[0])["values"][0]
            if not messagebox.askyesno("Confirm","Cancel this appointment?"): return
            execute("UPDATE Appointment SET status='Cancelled' WHERE app_id=%s",(aid,))
            messagebox.showinfo("Cancelled","Appointment cancelled.")
            self.load_p_appts()
        except Exception as e:
            messagebox.showerror("Error",str(e))

    def make_payment(self):
        a=self.pay_app.get().strip(); amt=self.pay_amt.get().strip(); mode=self.pay_mode.get().strip()
        if not (a and amt and mode): messagebox.showwarning("Input","All fields required"); return
        execute("INSERT INTO Payment(amount,pay_date,pat_id,app_id) VALUES(%s,%s,%s,%s)",
                (amt,datetime.today().strftime("%Y-%m-%d"),self.uid,a))
        messagebox.showinfo("Paid","Payment recorded successfully.")
        self.load_p_pays(); self.load_p_appts()

    def logout(self):
        self.destroy(); LoginWindow().mainloop()

# =============================================================
# RUN
# =============================================================
if __name__ == "__main__":
    LoginWindow().mainloop()
