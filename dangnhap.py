import tkinter as tk
from tkinter import messagebox
import sqlite3

# =========================
# KHỞI TẠO DATABASE
# =========================
def init_db():
    conn = sqlite3.connect("nhatro.db")
    c = conn.cursor()

    # --- BẢNG NGƯỜI DÙNG ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS User (
            User_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Username TEXT UNIQUE,
            Password TEXT,
            VaiTro INTEGER,
            HoTen TEXT,
            NgaySinh TEXT,
            Email TEXT,
            SDT TEXT,
            TrangThai INTEGER DEFAULT 1,
            CCCD TEXT,
            NgayTao TEXT DEFAULT (datetime('now'))
        )
    """)

    # --- BẢNG PHÒNG TRỌ ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS Room (
            Room_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Owner_ID INTEGER,
            SoPhong TEXT,
            DienTich REAL,
            GiaThue REAL,
            TinhTrang TEXT DEFAULT 'Trống',
            FOREIGN KEY (Owner_ID) REFERENCES User(User_ID)
        )
    """)


    # --- BẢNG NGƯỜI THUÊ ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS Tenant (
            Tenant_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Owner_ID INTEGER,
            HoTen TEXT,
            NgaySinh TEXT,
            SDT TEXT,
            CCCD TEXT,
            DiaChi TEXT,
            FOREIGN KEY (Owner_ID) REFERENCES User(User_ID)
        )
    """)


    # --- BẢNG HỢP ĐỒNG ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS Contract (
            Contract_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Owner_ID INTEGER,
            Room_ID INTEGER,
            Tenant_ID INTEGER,
            NgayBatDau TEXT,
            NgayKetThuc TEXT,
            GiaThue REAL,
            TrangThai TEXT DEFAULT 'Đang hiệu lực',
            FOREIGN KEY (Owner_ID) REFERENCES User(User_ID),
            FOREIGN KEY (Room_ID) REFERENCES Room(Room_ID),
            FOREIGN KEY (Tenant_ID) REFERENCES Tenant(Tenant_ID)
        )
    """)

    conn.commit()
    conn.close()


init_db()

# =========================
# HÀM ĐĂNG NHẬP CHỦ TRỌ
# =========================
def open_owner_login():
    login_window = tk.Toplevel(root)
    login_window.title("Đăng nhập - Chủ trọ")
    login_window.geometry("350x320")
    login_window.config(bg="#f9f9f9")

    tk.Label(login_window, text="Đăng nhập dành cho Chủ trọ", 
             font=("Arial", 14, "bold"), bg="#f9f9f9").pack(pady=20)

    tk.Label(login_window, text="Tên đăng nhập:", bg="#f9f9f9").pack()
    username_entry = tk.Entry(login_window, width=30)
    username_entry.pack(pady=5)

    tk.Label(login_window, text="Mật khẩu:", bg="#f9f9f9").pack()
    password_entry = tk.Entry(login_window, width=30, show="*")
    password_entry.pack(pady=5)

    def login():
        username = username_entry.get().strip()
        password = password_entry.get().strip()
        conn = sqlite3.connect("nhatro.db")
        c = conn.cursor()
        c.execute("SELECT * FROM User WHERE Username=? AND Password=? AND VaiTro=1", (username, password))
        user = c.fetchone()
        conn.close()
        if user:
            messagebox.showinfo("Đăng nhập thành công", f"Chào mừng, Chủ trọ {user[4]}!")
            login_window.destroy()
            open_owner_dashboard(user[0], user[4])

        else:
            messagebox.showerror("Lỗi", "Tên đăng nhập hoặc mật khẩu sai!")

    def forgot_password():
        forgot_window = tk.Toplevel(login_window)
        forgot_window.title("Quên mật khẩu - Chủ trọ")
        forgot_window.geometry("350x250")
        forgot_window.config(bg="#f9f9f9")

        tk.Label(forgot_window, text="Nhập thông tin để lấy lại mật khẩu", 
                 font=("Arial", 12, "bold"), bg="#f9f9f9").pack(pady=15)

        tk.Label(forgot_window, text="Tên đăng nhập:", bg="#f9f9f9").pack()
        f_username = tk.Entry(forgot_window, width=30)
        f_username.pack(pady=5)

        tk.Label(forgot_window, text="Số điện thoại đã đăng ký:", bg="#f9f9f9").pack()
        f_phone = tk.Entry(forgot_window, width=30)
        f_phone.pack(pady=5)

        def recover_password():
            u = f_username.get().strip()
            phone = f_phone.get().strip()
            conn = sqlite3.connect("nhatro.db")
            c = conn.cursor()
            c.execute("SELECT Password FROM User WHERE Username=? AND SDT=? AND VaiTro=1", (u, phone))
            user = c.fetchone()
            conn.close()
            if user:
                messagebox.showinfo("Mật khẩu của bạn", f"Mật khẩu là: {user[0]}")
                forgot_window.destroy()
            else:
                messagebox.showerror("Lỗi", "Tên đăng nhập hoặc số điện thoại không đúng!")

        tk.Button(forgot_window, text="Xác nhận", bg="#4CAF50", fg="white",
                  font=("Arial", 11, "bold"), width=15, command=recover_password).pack(pady=20)

    # ---- ĐĂNG KÝ CHỦ TRỌ ----
    def register_owner():
        register_user(vaitro=1, title="Đăng ký Chủ trọ")

    # ---- NÚT CHÍNH ----
    tk.Button(login_window, text="Đăng nhập", font=("Arial", 11, "bold"),
              bg="#4CAF50", fg="white", width=15, command=login).pack(pady=10)
    tk.Button(login_window, text="Chưa có tài khoản? Đăng ký ngay", font=("Arial", 10, "underline"),
              bg="#f9f9f9", fg="blue", bd=0, cursor="hand2", command=register_owner).pack(pady=5)
    tk.Button(login_window, text="Quên mật khẩu?", font=("Arial", 10, "underline"),
              bg="#f9f9f9", fg="red", bd=0, cursor="hand2", command=forgot_password).pack(pady=5)


# =========================
# HÀM ĐĂNG NHẬP NGƯỜI THUÊ
# =========================
def open_tenant_page():
    login_window = tk.Toplevel(root)
    login_window.title("Đăng nhập - Người thuê")
    login_window.geometry("350x320")
    login_window.config(bg="#f9f9f9")

    tk.Label(login_window, text="Đăng nhập dành cho Người thuê", 
             font=("Arial", 14, "bold"), bg="#f9f9f9").pack(pady=20)

    tk.Label(login_window, text="Tên đăng nhập:", bg="#f9f9f9").pack()
    username_entry = tk.Entry(login_window, width=30)
    username_entry.pack(pady=5)

    tk.Label(login_window, text="Mật khẩu:", bg="#f9f9f9").pack()
    password_entry = tk.Entry(login_window, width=30, show="*")
    password_entry.pack(pady=5)

    def login():
        username = username_entry.get().strip()
        password = password_entry.get().strip()
        conn = sqlite3.connect("nhatro.db")
        c = conn.cursor()
        c.execute("SELECT * FROM User WHERE Username=? AND Password=? AND VaiTro=0", (username, password))
        user = c.fetchone()
        conn.close()
        if user:
            messagebox.showinfo("Đăng nhập thành công", f"Chào mừng, {user[4]}!")
            login_window.destroy()
        else:
            messagebox.showerror("Lỗi", "Tên đăng nhập hoặc mật khẩu sai!")

    def forgot_password():
        forgot_window = tk.Toplevel(login_window)
        forgot_window.title("Quên mật khẩu - Người thuê")
        forgot_window.geometry("350x250")
        forgot_window.config(bg="#f9f9f9")

        tk.Label(forgot_window, text="Nhập thông tin để lấy lại mật khẩu", 
                 font=("Arial", 12, "bold"), bg="#f9f9f9").pack(pady=15)

        tk.Label(forgot_window, text="Tên đăng nhập:", bg="#f9f9f9").pack()
        f_username = tk.Entry(forgot_window, width=30)
        f_username.pack(pady=5)

        tk.Label(forgot_window, text="Số điện thoại đã đăng ký:", bg="#f9f9f9").pack()
        f_phone = tk.Entry(forgot_window, width=30)
        f_phone.pack(pady=5)

        def recover_password():
            u = f_username.get().strip()
            phone = f_phone.get().strip()
            conn = sqlite3.connect("nhatro.db")
            c = conn.cursor()
            c.execute("SELECT Password FROM User WHERE Username=? AND SDT=? AND VaiTro=0", (u, phone))
            user = c.fetchone()
            conn.close()
            if user:
                messagebox.showinfo("Mật khẩu của bạn", f"Mật khẩu là: {user[0]}")
                forgot_window.destroy()
            else:
                messagebox.showerror("Lỗi", "Tên đăng nhập hoặc số điện thoại không đúng!")

        tk.Button(forgot_window, text="Xác nhận", bg="#4CAF50", fg="white",
                  font=("Arial", 11, "bold"), width=15, command=recover_password).pack(pady=20)

    def register_tenant():
        register_user(vaitro=0, title="Đăng ký Người thuê")

    tk.Button(login_window, text="Đăng nhập", font=("Arial", 11, "bold"),
              bg="#2196F3", fg="white", width=15, command=login).pack(pady=10)
    tk.Button(login_window, text="Chưa có tài khoản? Đăng ký ngay", font=("Arial", 10, "underline"),
              bg="#f9f9f9", fg="blue", bd=0, cursor="hand2", command=register_tenant).pack(pady=5)
    tk.Button(login_window, text="Quên mật khẩu?", font=("Arial", 10, "underline"),
              bg="#f9f9f9", fg="red", bd=0, cursor="hand2", command=forgot_password).pack(pady=5)


# =========================
# HÀM ĐĂNG KÝ DÙNG CHUNG
# =========================
def register_user(vaitro, title):
    reg_window = tk.Toplevel(root)
    reg_window.title(title)
    reg_window.geometry("400x550")
    reg_window.config(bg="#f9f9f9")

    tk.Label(reg_window, text=title, font=("Arial", 14, "bold"), bg="#f9f9f9").pack(pady=15)

    # Các trường dữ liệu
    fields = {}
    labels = [
        ("Họ và tên:", "HoTen"),
        ("Ngày sinh:", "NgaySinh"),
        ("Email:", "Email"),
        ("Số điện thoại:", "SDT"),
        ("CCCD/CMND:", "CCCD"),
        ("Tên đăng nhập:", "Username"),
        ("Mật khẩu:", "Password"),
        ("Nhập lại mật khẩu:", "Confirm")
    ]

    for label, key in labels:
        tk.Label(reg_window, text=label, bg="#f9f9f9").pack()
        entry = tk.Entry(reg_window, width=35, show="*" if "Mật khẩu" in label else "")
        entry.pack(pady=4)
        fields[key] = entry

    def do_register():
        data = {k: v.get().strip() for k, v in fields.items()}
        if not all([data["HoTen"], data["SDT"], data["Username"], data["Password"], data["Confirm"]]):
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập đủ các trường bắt buộc.")
            return
        if data["Password"] != data["Confirm"]:
            messagebox.showerror("Lỗi", "Mật khẩu nhập lại không khớp.")
            return
        conn = sqlite3.connect("nhatro.db")
        c = conn.cursor()
        try:
            c.execute("""
                INSERT INTO User (Username, Password, VaiTro, HoTen, NgaySinh, Email, SDT, CCCD)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (data["Username"], data["Password"], vaitro, data["HoTen"], data["NgaySinh"], data["Email"], data["SDT"], data["CCCD"]))
            conn.commit()
            role_text = "Chủ trọ" if vaitro == 1 else "Người thuê"
            messagebox.showinfo("Thành công", f"Đăng ký {role_text} thành công!")
            reg_window.destroy()
        except sqlite3.IntegrityError:
            messagebox.showerror("Lỗi", "Tên đăng nhập đã tồn tại.")
        finally:
            conn.close()

    tk.Button(reg_window, text="Đăng ký", bg="#4CAF50", fg="white", font=("Arial", 11, "bold"),
              width=15, command=do_register).pack(pady=15)
# =========================
# GIAO DIỆN CHỦ TRỌ SAU KHI ĐĂNG NHẬP
# =========================
def open_owner_dashboard(owner_id, owner_name):
    dashboard = tk.Toplevel(root)
    dashboard.title(f"Bảng điều khiển - Chủ trọ {owner_name}")
    dashboard.geometry("600x400")
    dashboard.config(bg="#f4f4f4")

    tk.Label(dashboard, text=f"Xin chào, Chủ trọ {owner_name}", 
             font=("Arial", 14, "bold"), bg="#f4f4f4").pack(pady=15)

    # --- Các nút chức năng ---
    btn_frame = tk.Frame(dashboard, bg="#f4f4f4")
    btn_frame.pack(pady=20)

    tk.Button(btn_frame, text="🏠 Quản lý phòng trọ", width=25, height=2, bg="#4CAF50", fg="white",
              font=("Arial", 11, "bold"), command=lambda: manage_rooms(owner_id)).grid(row=0, column=0, padx=10, pady=10)

    tk.Button(btn_frame, text="👥 Quản lý người thuê", width=25, height=2, bg="#2196F3", fg="white",
              font=("Arial", 11, "bold"), command=lambda: manage_tenants(owner_id)).grid(row=1, column=0, padx=10, pady=10)

    tk.Button(btn_frame, text="📜 Quản lý hợp đồng", width=25, height=2, bg="#FF9800", fg="white",
              font=("Arial", 11, "bold"), command=lambda: manage_contracts(owner_id)).grid(row=2, column=0, padx=10, pady=10)

    tk.Button(dashboard, text="Đăng xuất", width=15, bg="red", fg="white",
              font=("Arial", 11, "bold"), command=dashboard.destroy).pack(pady=20)


# =========================
# CÁC HÀM QUẢN LÝ CHỨC NĂNG CON
# =========================
import tkinter.ttk as ttk

def manage_rooms(owner_id):
    win = tk.Toplevel(root)
    win.title("Quản lý phòng trọ")
    win.geometry("700x500")
    win.config(bg="#f9f9f9")

    tk.Label(win, text="DANH SÁCH PHÒNG TRỌ", 
             font=("Arial", 14, "bold"), bg="#f9f9f9").pack(pady=10)

    # --- FRAME CHỨA BẢNG ---
    frame_table = tk.Frame(win)
    frame_table.pack(pady=10)

    columns = ("id", "sophong", "dientich", "giathue", "tinhtrang")
    tree = ttk.Treeview(frame_table, columns=columns, show="headings", height=12)
    tree.pack(side="left", fill="both", expand=True)

    for col, text in zip(columns, ["ID", "Số phòng", "Diện tích (m²)", "Giá thuê (VNĐ)", "Tình trạng"]):
        tree.heading(col, text=text)
        tree.column(col, width=120, anchor="center")

    scrollbar = ttk.Scrollbar(frame_table, orient="vertical", command=tree.yview)
    scrollbar.pack(side="right", fill="y")
    tree.configure(yscrollcommand=scrollbar.set)

    # --- HÀM HIỂN THỊ DỮ LIỆU ---
    def load_rooms():
        for row in tree.get_children():
            tree.delete(row)
        conn = sqlite3.connect("nhatro.db")
        c = conn.cursor()
        c.execute("SELECT Room_ID, SoPhong, DienTich, GiaThue, TinhTrang FROM Room WHERE Owner_ID=?", (owner_id,))
        for room in c.fetchall():
            tree.insert("", "end", values=room)
        conn.close()

    # --- HÀM THÊM PHÒNG ---
    def add_room():
        add_win = tk.Toplevel(win)
        add_win.title("Thêm phòng trọ")
        add_win.geometry("350x350")
        add_win.config(bg="#f9f9f9")

        tk.Label(add_win, text="Thêm phòng trọ mới", font=("Arial", 13, "bold"), bg="#f9f9f9").pack(pady=10)

        labels = ["Số phòng:", "Diện tích (m²):", "Giá thuê (VNĐ):", "Tình trạng:"]
        entries = {}
        for label in labels:
            tk.Label(add_win, text=label, bg="#f9f9f9").pack()
            entry = tk.Entry(add_win, width=30)
            entry.pack(pady=4)
            entries[label] = entry

        def save_room():
            sophong = entries["Số phòng:"].get().strip()
            dientich = entries["Diện tích (m²):"].get().strip()
            giathue = entries["Giá thuê (VNĐ):"].get().strip()
            tinhtrang = entries["Tình trạng:"].get().strip() or "Trống"

            if not sophong or not dientich or not giathue:
                messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập đầy đủ thông tin phòng.")
                return

            conn = sqlite3.connect("nhatro.db")
            c = conn.cursor()
            c.execute("INSERT INTO Room (Owner_ID, SoPhong, DienTich, GiaThue, TinhTrang) VALUES (?, ?, ?, ?, ?)",
                    (owner_id, sophong, dientich, giathue, tinhtrang))


            conn.commit()
            conn.close()
            messagebox.showinfo("Thành công", "Thêm phòng trọ thành công!")
            add_win.destroy()
            load_rooms()

        tk.Button(add_win, text="Lưu", bg="#4CAF50", fg="white", width=15, font=("Arial", 11, "bold"),
                  command=save_room).pack(pady=20)

    # --- HÀM XÓA PHÒNG ---
    def delete_room():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Chưa chọn phòng", "Vui lòng chọn phòng để xóa.")
            return
        room_id = tree.item(selected[0])["values"][0]
        if messagebox.askyesno("Xác nhận", "Bạn có chắc muốn xóa phòng này?"):
            conn = sqlite3.connect("nhatro.db")
            c = conn.cursor()
            c.execute("DELETE FROM Room WHERE Room_ID=?", (room_id,))
            conn.commit()
            conn.close()
            load_rooms()

    # --- HÀM SỬA PHÒNG ---
    def edit_room():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Chưa chọn phòng", "Vui lòng chọn phòng để sửa.")
            return
        data = tree.item(selected[0])["values"]

        edit_win = tk.Toplevel(win)
        edit_win.title("Sửa thông tin phòng")
        edit_win.geometry("350x350")
        edit_win.config(bg="#f9f9f9")

        tk.Label(edit_win, text="Cập nhật thông tin phòng", font=("Arial", 13, "bold"), bg="#f9f9f9").pack(pady=10)

        labels = ["Số phòng:", "Diện tích (m²):", "Giá thuê (VNĐ):", "Tình trạng:"]
        entries = {}
        for i, label in enumerate(labels):
            tk.Label(edit_win, text=label, bg="#f9f9f9").pack()
            entry = tk.Entry(edit_win, width=30)
            entry.pack(pady=4)
            entry.insert(0, data[i+1])
            entries[label] = entry

        def save_edit():
            sophong = entries["Số phòng:"].get().strip()
            dientich = entries["Diện tích (m²):"].get().strip()
            giathue = entries["Giá thuê (VNĐ):"].get().strip()
            tinhtrang = entries["Tình trạng:"].get().strip()

            conn = sqlite3.connect("nhatro.db")
            c = conn.cursor()
            c.execute("""
                UPDATE Room SET SoPhong=?, DienTich=?, GiaThue=?, TinhTrang=? WHERE Room_ID=?
            """, (sophong, float(dientich), float(giathue), tinhtrang, data[0]))
            conn.commit()
            conn.close()
            messagebox.showinfo("Thành công", "Cập nhật phòng thành công!")
            edit_win.destroy()
            load_rooms()

        tk.Button(edit_win, text="Lưu thay đổi", bg="#2196F3", fg="white", width=15, font=("Arial", 11, "bold"),
                  command=save_edit).pack(pady=20)

    # --- NÚT CHỨC NĂNG ---
    btn_frame = tk.Frame(win, bg="#f9f9f9")
    btn_frame.pack(pady=10)

    tk.Button(btn_frame, text="Thêm phòng", bg="#4CAF50", fg="white", width=15, font=("Arial", 11, "bold"),
              command=add_room).grid(row=0, column=0, padx=10)

    tk.Button(btn_frame, text="Sửa phòng", bg="#2196F3", fg="white", width=15, font=("Arial", 11, "bold"),
              command=edit_room).grid(row=0, column=1, padx=10)

    tk.Button(btn_frame, text="Xóa phòng", bg="red", fg="white", width=15, font=("Arial", 11, "bold"),
              command=delete_room).grid(row=0, column=2, padx=10)

    load_rooms()


import tkinter.ttk as ttk

def manage_tenants(owner_id):
    win = tk.Toplevel(root)
    win.title("Quản lý người thuê")
    win.geometry("700x500")
    win.config(bg="#f9f9f9")

    tk.Label(win, text="DANH SÁCH NGƯỜI THUÊ", 
             font=("Arial", 14, "bold"), bg="#f9f9f9").pack(pady=10)

    # --- KHUNG BẢNG DỮ LIỆU ---
    frame_table = tk.Frame(win)
    frame_table.pack(pady=10)

    columns = ("id", "hoten", "ngaysinh", "sdt", "cccd", "diachi")
    tree = ttk.Treeview(frame_table, columns=columns, show="headings", height=12)
    tree.pack(side="left", fill="both", expand=True)

    for col, text in zip(columns, ["ID", "Họ tên", "Ngày sinh", "Số điện thoại", "CCCD/CMND", "Địa chỉ"]):
        tree.heading(col, text=text)
        tree.column(col, width=110, anchor="center")

    scrollbar = ttk.Scrollbar(frame_table, orient="vertical", command=tree.yview)
    scrollbar.pack(side="right", fill="y")
    tree.configure(yscrollcommand=scrollbar.set)

    # --- HÀM TẢI DỮ LIỆU ---
    def load_tenants():
        for row in tree.get_children():
            tree.delete(row)
        conn = sqlite3.connect("nhatro.db")
        c = conn.cursor()
        c.execute("SELECT Tenant_ID, HoTen, NgaySinh, SDT, CCCD, DiaChi FROM Tenant WHERE Owner_ID=?", (owner_id,))
        for t in c.fetchall():
            tree.insert("", "end", values=t)
        conn.close()

    # --- HÀM THÊM NGƯỜI THUÊ ---
    def add_tenant():
        add_win = tk.Toplevel(win)
        add_win.title("Thêm người thuê")
        add_win.geometry("400x450")
        add_win.config(bg="#f9f9f9")

        tk.Label(add_win, text="Thêm người thuê mới", font=("Arial", 13, "bold"), bg="#f9f9f9").pack(pady=10)

        labels = ["Họ và tên:", "Ngày sinh:", "Số điện thoại:", "CCCD/CMND:", "Địa chỉ:"]
        entries = {}
        for label in labels:
            tk.Label(add_win, text=label, bg="#f9f9f9").pack()
            entry = tk.Entry(add_win, width=35)
            entry.pack(pady=4)
            entries[label] = entry

        def save_tenant():
            hoten = entries["Họ và tên:"].get().strip()
            ngaysinh = entries["Ngày sinh:"].get().strip()
            sdt = entries["Số điện thoại:"].get().strip()
            cccd = entries["CCCD/CMND:"].get().strip()
            diachi = entries["Địa chỉ:"].get().strip()

            if not hoten or not sdt or not cccd:
                messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập đủ họ tên, SĐT và CCCD.")
                return

            conn = sqlite3.connect("nhatro.db")
            c = conn.cursor()
            c.execute("""
                INSERT INTO Tenant (Owner_ID, HoTen, NgaySinh, SDT, CCCD, DiaChi)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (owner_id, hoten, ngaysinh, sdt, cccd, diachi))
            conn.commit()
            conn.close()
            messagebox.showinfo("Thành công", "Thêm người thuê thành công!")
            add_win.destroy()
            load_tenants()

        tk.Button(add_win, text="Lưu", bg="#4CAF50", fg="white", font=("Arial", 11, "bold"),
                  width=15, command=save_tenant).pack(pady=20)

    # --- HÀM SỬA NGƯỜI THUÊ ---
    def edit_tenant():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn người thuê để sửa.")
            return
        data = tree.item(selected[0])["values"]

        edit_win = tk.Toplevel(win)
        edit_win.title("Sửa thông tin người thuê")
        edit_win.geometry("400x450")
        edit_win.config(bg="#f9f9f9")

        tk.Label(edit_win, text="Cập nhật thông tin người thuê", font=("Arial", 13, "bold"), bg="#f9f9f9").pack(pady=10)

        labels = ["Họ và tên:", "Ngày sinh:", "Số điện thoại:", "CCCD/CMND:", "Địa chỉ:"]
        entries = {}
        for i, label in enumerate(labels):
            tk.Label(edit_win, text=label, bg="#f9f9f9").pack()
            entry = tk.Entry(edit_win, width=35)
            entry.pack(pady=4)
            entry.insert(0, data[i+1])
            entries[label] = entry

        def save_edit():
            hoten = entries["Họ và tên:"].get().strip()
            ngaysinh = entries["Ngày sinh:"].get().strip()
            sdt = entries["Số điện thoại:"].get().strip()
            cccd = entries["CCCD/CMND:"].get().strip()
            diachi = entries["Địa chỉ:"].get().strip()

            conn = sqlite3.connect("nhatro.db")
            c = conn.cursor()
            c.execute("""
                UPDATE Tenant SET HoTen=?, NgaySinh=?, SDT=?, CCCD=?, DiaChi=? WHERE Tenant_ID=?
            """, (hoten, ngaysinh, sdt, cccd, diachi, data[0]))
            conn.commit()
            conn.close()
            messagebox.showinfo("Thành công", "Cập nhật thông tin người thuê thành công!")
            edit_win.destroy()
            load_tenants()

        tk.Button(edit_win, text="Lưu thay đổi", bg="#2196F3", fg="white", font=("Arial", 11, "bold"),
                  width=15, command=save_edit).pack(pady=20)

    # --- HÀM XÓA NGƯỜI THUÊ ---
    def delete_tenant():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn người thuê để xóa.")
            return
        tenant_id = tree.item(selected[0])["values"][0]
        if messagebox.askyesno("Xác nhận", "Bạn có chắc muốn xóa người thuê này?"):
            conn = sqlite3.connect("nhatro.db")
            c = conn.cursor()
            c.execute("DELETE FROM Tenant WHERE Tenant_ID=?", (tenant_id,))
            conn.commit()
            conn.close()
            load_tenants()

    # --- KHUNG NÚT ---
    btn_frame = tk.Frame(win, bg="#f9f9f9")
    btn_frame.pack(pady=10)

    tk.Button(btn_frame, text="Thêm người thuê", bg="#4CAF50", fg="white", width=15, font=("Arial", 11, "bold"),
              command=add_tenant).grid(row=0, column=0, padx=10)

    tk.Button(btn_frame, text="Sửa thông tin", bg="#2196F3", fg="white", width=15, font=("Arial", 11, "bold"),
              command=edit_tenant).grid(row=0, column=1, padx=10)

    tk.Button(btn_frame, text="Xóa", bg="red", fg="white", width=15, font=("Arial", 11, "bold"),
              command=delete_tenant).grid(row=0, column=2, padx=10)

    load_tenants()

def manage_contracts(owner_id):
    win = tk.Toplevel(root)
    win.title("Quản lý hợp đồng thuê")
    win.geometry("800x500")
    win.config(bg="#f9f9f9")

    tk.Label(win, text="DANH SÁCH HỢP ĐỒNG THUÊ", 
             font=("Arial", 14, "bold"), bg="#f9f9f9").pack(pady=10)

    import tkinter.ttk as ttk

    frame_table = tk.Frame(win)
    frame_table.pack(pady=10)

    columns = ("id", "phong", "nguoi_thue", "ngaybd", "ngaykt", "giathue", "trangthai")
    tree = ttk.Treeview(frame_table, columns=columns, show="headings", height=12)
    tree.pack(side="left", fill="both", expand=True)

    for col, text in zip(columns, ["ID", "Phòng", "Người thuê", "Ngày bắt đầu", "Ngày kết thúc", "Giá thuê", "Trạng thái"]):
        tree.heading(col, text=text)
        tree.column(col, width=110, anchor="center")

    scrollbar = ttk.Scrollbar(frame_table, orient="vertical", command=tree.yview)
    scrollbar.pack(side="right", fill="y")
    tree.configure(yscrollcommand=scrollbar.set)

    # --- HÀM LOAD DỮ LIỆU ---
    def load_contracts():
        for row in tree.get_children():
            tree.delete(row)
        conn = sqlite3.connect("nhatro.db")
        c = conn.cursor()
        c.execute("""
            SELECT Contract.Contract_ID, Room.SoPhong, Tenant.HoTen, 
                   Contract.NgayBatDau, Contract.NgayKetThuc, Contract.GiaThue, Contract.TrangThai
            FROM Contract
            JOIN Room ON Contract.Room_ID = Room.Room_ID
            JOIN Tenant ON Contract.Tenant_ID = Tenant.Tenant_ID
            WHERE Contract.Owner_ID=?
        """, (owner_id,))
        for t in c.fetchall():
            tree.insert("", "end", values=t)
        conn.close()

    # --- HÀM THÊM HỢP ĐỒNG ---
    def add_contract(self):
        try:
        # 🔹 1. Lấy danh sách phòng TRỐNG của chủ trọ hiện tại
            self.cursor.execute("""
                SELECT id, SoPhong 
                FROM Room 
                WHERE ChuTroID=? AND TinhTrang='Trống'
            """, (self.user_id,))
            rooms = self.cursor.fetchall()

            if not rooms:
                messagebox.showinfo("Thông báo", "Không có phòng trống để tạo hợp đồng!")
                return

        # 🔹 2. Lấy danh sách người thuê thuộc chủ trọ
            self.cursor.execute("SELECT id, HoTen FROM Tenant WHERE ChuTroID=?", (self.user_id,))
            tenants = self.cursor.fetchall()

            if not tenants:
                messagebox.showinfo("Thông báo", "Chưa có người thuê nào! Hãy thêm trong 'Quản lý người thuê'.")
                return

        # 🔹 3. Tạo cửa sổ nhỏ để chọn phòng và người thuê
            room_options = [f"{r[0]} - Phòng {r[1]}" for r in rooms]
            tenant_options = [f"{t[0]} - {t[1]}" for t in tenants]

            room_str = simpledialog.askstring("Chọn phòng", "Nhập ID phòng trống:\n" + "\n".join(room_options))
            if not room_str:
                return
            room_id = int(room_str.split(" - ")[0])

            tenant_str = simpledialog.askstring("Chọn người thuê", "Nhập ID người thuê:\n" + "\n".join(tenant_options))
            if not tenant_str:
                return
            tenant_id = int(tenant_str.split(" - ")[0])

            ngay_bat_dau = simpledialog.askstring("Ngày bắt đầu", "Nhập ngày bắt đầu (YYYY-MM-DD):")
            ngay_ket_thuc = simpledialog.askstring("Ngày kết thúc", "Nhập ngày kết thúc (YYYY-MM-DD):")
            gia_thue = simpledialog.askfloat("Giá thuê", "Nhập giá thuê:")

        # 🔹 4. Thêm hợp đồng vào DB
            self.cursor.execute("""
                INSERT INTO Contract (ChuTroID, RoomID, TenantID, NgayBatDau, NgayKetThuc, GiaThue, TrangThai)
                VALUES (?, ?, ?, ?, ?, ?, 'Đang hiệu lực')
            """, (self.user_id, room_id, tenant_id, ngay_bat_dau, ngay_ket_thuc, gia_thue))

        # 🔹 5. Cập nhật tình trạng phòng
            self.cursor.execute("UPDATE Room SET TinhTrang='Đã thuê' WHERE id=?", (room_id,))
            self.conn.commit()

            messagebox.showinfo("Thành công", "Tạo hợp đồng mới thành công!")
            self.load_contracts()

        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi khi tạo hợp đồng: {e}")

    # --- HÀM XÓA HỢP ĐỒNG ---
    def delete_contract():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn hợp đồng để xóa.")
            return
        data = tree.item(selected[0])["values"]
        contract_id = data[0]
        phong = data[1]
        if messagebox.askyesno("Xác nhận", f"Bạn có chắc muốn xóa hợp đồng phòng {phong}?"):
            conn = sqlite3.connect("nhatro.db")
            c = conn.cursor()
            # cập nhật lại phòng về trạng thái trống
            c.execute("""
                UPDATE Room SET TinhTrang='Trống' 
                WHERE Room_ID=(SELECT Room_ID FROM Contract WHERE Contract_ID=?)
            """, (contract_id,))
            c.execute("DELETE FROM Contract WHERE Contract_ID=?", (contract_id,))
            conn.commit()
            conn.close()
            load_contracts()
            messagebox.showinfo("Thành công", "Đã xóa hợp đồng!")

    # --- KHUNG NÚT CHỨC NĂNG ---
    frame_btn = tk.Frame(win, bg="#f9f9f9")
    frame_btn.pack(pady=15)

    tk.Button(frame_btn, text="➕ Thêm hợp đồng", bg="#4CAF50", fg="white",
              font=("Arial", 11, "bold"), width=18, command=add_contract).pack(side="left", padx=10)

    tk.Button(frame_btn, text="✅ Kết thúc hợp đồng", bg="#FF9800", fg="white",
              font=("Arial", 11, "bold"), width=18, command=end_contract).pack(side="left", padx=10)

    tk.Button(frame_btn, text="🗑️ Xóa hợp đồng", bg="#f44336", fg="white",
              font=("Arial", 11, "bold"), width=18, command=delete_contract).pack(side="left", padx=10)

    load_contracts()



# =========================
# GIAO DIỆN CHÍNH
# =========================
root = tk.Tk()
root.title("Ứng dụng Quản lý Nhà trọ")
root.geometry("400x300")
root.config(bg="#f2f2f2")

tk.Label(root, text="Chào mừng đến với Ứng dụng Quản lý Nhà trọ", 
         font=("Arial", 14, "bold"), bg="#f2f2f2", wraplength=350, justify="center").pack(pady=30)

tk.Button(root, text="👑 Chủ trọ", font=("Arial", 12, "bold"),
          bg="#4CAF50", fg="white", width=15, height=2, command=open_owner_login).pack(pady=10)

tk.Button(root, text="🏠 Người thuê", font=("Arial", 12, "bold"),
          bg="#2196F3", fg="white", width=15, height=2, command=open_tenant_page).pack(pady=10)

tk.Label(root, text="© 2025 - Ứng dụng Quản lý Nhà trọ", 
         font=("Arial", 9), bg="#f2f2f2", fg="gray").pack(side="bottom", pady=10)

root.mainloop()
