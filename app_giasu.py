import tkinter as tk
from tkinter import messagebox, filedialog, ttk
from pymongo import MongoClient
import pandas as pd

# 1. KẾT NỐI MONGODB ATLAS
# (Lưu ý bảo mật: Trong dự án thực tế, bạn nên giấu mật khẩu này vào file .env nhé)
MONGO_URI = "mongodb://nguyenthanhdanh305206_db_user:Danh305206Sol@ac-5owe21i-shard-00-00.a0qovwl.mongodb.net:27017,ac-5owe21i-shard-00-01.a0qovwl.mongodb.net:27017,ac-5owe21i-shard-00-02.a0qovwl.mongodb.net:27017/?ssl=true&replicaSet=atlas-ej92n4-shard-0&authSource=admin&appName=Cluster0"

try:
    # Khởi tạo kết nối
    client = MongoClient(MONGO_URI)
    db = client["TrungTamGiaSu"]
    collection = db["DanhSachGiaSu"]
    print("Kết nối MongoDB thành công!")
except Exception as e:
    print("Lỗi kết nối cơ sở dữ liệu:", e)
    messagebox.showerror("Lỗi Mạng", f"Không thể kết nối MongoDB:\n{e}")

# 2. HÀM TẢI VÀ HIỂN THỊ DỮ LIỆU TỪ MONGODB LÊN BẢNG
def tai_du_lieu():
    # Xóa trắng dữ liệu cũ trên bảng trước khi tải mới
    for row in tree.get_children():
        tree.delete(row)
        
    try:
        # Lấy tối đa 100 bản ghi mới nhất để tránh đơ app
        danh_sach = collection.find().sort("_id", -1).limit(100)
        
        for gs in danh_sach:
            # Lấy dữ liệu, dùng .get() để tránh lỗi nếu thiếu trường
            ten = gs.get("ho_ten", "N/A")
            mon = gs.get("mon_hoc", gs.get("subject", "N/A")) # Hỗ trợ cả file CSV có cột tiếng Anh
            phi = gs.get("hoc_phi_du_kien", gs.get("price", "N/A"))
            
            # Thêm dòng vào bảng
            tree.insert("", tk.END, values=(ten, mon, phi))
    except Exception as e:
        print("Lỗi khi tải dữ liệu:", e)

# 3. HÀM XỬ LÝ NHẬP LIỆU THỦ CÔNG (1 BẢN GHI)
def luu_du_lieu():
    ten_gia_su = entry_ten.get()
    mon_day = entry_mon.get()
    hoc_phi = entry_hocphi.get()

    if ten_gia_su == "" or mon_day == "":
        messagebox.showwarning("Cảnh báo", "Vui lòng nhập Tên và Môn dạy!")
        return

    du_lieu_moi = {
        "ho_ten": ten_gia_su,
        "mon_hoc": mon_day,
        "hoc_phi_du_kien": hoc_phi
    }

    try:
        collection.insert_one(du_lieu_moi)
        messagebox.showinfo("Thành công", "Đã lưu thông tin Gia sư lên MongoDB!")
        
        # Xóa trắng form sau khi lưu
        entry_ten.delete(0, tk.END)
        entry_mon.delete(0, tk.END)
        entry_hocphi.delete(0, tk.END)
        
        # Làm mới lại bảng dữ liệu
        tai_du_lieu()
        
    except Exception as e:
        messagebox.showerror("Lỗi", f"Không thể lưu dữ liệu: {e}")

# 4. HÀM XỬ LÝ LẤY DỮ LIỆU TỪ FILE CSV VÀ ĐẨY LÊN
def nhap_tu_csv():
    file_path = filedialog.askopenfilename(
        title="Chọn file CSV",
        filetypes=(("CSV files", "*.csv"), ("All files", "*.*"))
    )
    
    if not file_path: 
        return
        
    try:
        df = pd.read_csv(file_path)
        df = df.fillna("")
        data_json = df.to_dict(orient='records')
        
        if len(data_json) > 0:
            collection.insert_many(data_json)
            messagebox.showinfo("Thành công", f"Đã import {len(data_json)} dòng từ CSV lên MongoDB!")
            # Làm mới lại bảng dữ liệu
            tai_du_lieu()
        else:
            messagebox.showwarning("Cảnh báo", "File CSV của bạn trống!")
            
    except Exception as e:
        messagebox.showerror("Lỗi", f"Đã xảy ra lỗi khi đọc/lưu file CSV:\n{e}")

# ==========================================
# 5. TẠO GIAO DIỆN NGƯỜI DÙNG (UI) BẰNG TKINTER
# ==========================================
root = tk.Tk()
root.title("Quản Lý Gia Sư - Cập Nhật & Truy Vấn")
root.geometry("550x650") # Tăng kích thước để chứa bảng hiển thị

# --- KHU VỰC 1: NHẬP THỦ CÔNG ---
tk.Label(root, text="--- NHẬP THỦ CÔNG ---", font=("Arial", 10, "bold"), fg="#333").pack(pady=(15, 5))

tk.Label(root, text="Tên gia sư:").pack()
entry_ten = tk.Entry(root, width=45)
entry_ten.pack()

tk.Label(root, text="Môn dạy (VD: Toán, Lý):").pack()
entry_mon = tk.Entry(root, width=45)
entry_mon.pack()

tk.Label(root, text="Học phí/buổi (VNĐ):").pack()
entry_hocphi = tk.Entry(root, width=45)
entry_hocphi.pack()

btn_luu = tk.Button(root, text="Lưu 1 Gia Sư", bg="green", fg="white", command=luu_du_lieu, width=20)
btn_luu.pack(pady=10)

# --- KHU VỰC 2: TẢI FILE CSV ---
tk.Label(root, text="--- HOẶC IMPORT TỪ FILE ---", font=("Arial", 10, "bold"), fg="#333").pack(pady=(10, 5))

btn_csv = tk.Button(root, text="Chọn file CSV & Upload hàng loạt", bg="#0052cc", fg="white", command=nhap_tu_csv, width=30)
btn_csv.pack(pady=5)

tk.Label(root, text="(Hỗ trợ import dữ liệu Kaggle định dạng .csv)", fg="gray", font=("Arial", 8, "italic")).pack()

# --- KHU VỰC 3: BẢNG HIỂN THỊ DỮ LIỆU ---
tk.Label(root, text="--- DANH SÁCH GIA SƯ (TRÊN MONGODB) ---", font=("Arial", 10, "bold"), fg="#333").pack(pady=(20, 5))

# Khung chứa bảng và thanh cuộn
frame_tree = tk.Frame(root)
frame_tree.pack(pady=5, fill=tk.BOTH, expand=True, padx=20)

# Định nghĩa các cột
columns = ("ho_ten", "mon_hoc", "hoc_phi")
tree = ttk.Treeview(frame_tree, columns=columns, show="headings", height=10)

# Thiết lập tiêu đề và độ rộng cột
tree.heading("ho_ten", text="Họ Tên Gia Sư")
tree.column("ho_ten", width=180)

tree.heading("mon_hoc", text="Môn Dạy")
tree.column("mon_hoc", width=150)

tree.heading("hoc_phi", text="Học Phí")
tree.column("hoc_phi", width=120)

# Thêm thanh cuộn (Scrollbar)
scrollbar = ttk.Scrollbar(frame_tree, orient=tk.VERTICAL, command=tree.yview)
tree.configure(yscroll=scrollbar.set)

scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

# Nút Làm mới dữ liệu thủ công
btn_refresh = tk.Button(root, text="Làm mới bảng", bg="#f0ad4e", fg="white", command=tai_du_lieu, width=15)
btn_refresh.pack(pady=10)

# Tự động lấy dữ liệu từ MongoDB đắp vào bảng ngay khi vừa mở App
tai_du_lieu()

# Chạy vòng lặp để hiển thị cửa sổ
root.mainloop()