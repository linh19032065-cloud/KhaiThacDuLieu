import tkinter as tk
from tkinter import messagebox
from pymongo import MongoClient

# 1. KẾT NỐI MONGODB ATLAS (Lấy từ hình ảnh của bạn)
# LƯU Ý QUAN TRỌNG: Hãy thay chữ <db_password> bằng mật khẩu thật của user nguyenthanhdanh305206_db_user
MONGO_URI = "mongodb://nguyenthanhdanh305206_db_user:Danh305206Sol-5owe21i-shard-00-00.a0qovwl.mongodb.net:27017,ac-5owe21i-shard-00-01.a0qovwl.mongodb.net:27017,ac-5owe21i-shard-00-02.a0qovwl.mongodb.net:27017/?ssl=true&replicaSet=atlas-ej92n4-shard-0&authSource=admin&appName=Cluster0"

try:
    # Khởi tạo kết nối
    client = MongoClient(MONGO_URI)
    
    # Tạo/Chọn Database tên là "TrungTamGiaSu"
    db = client["TrungTamGiaSu"]
    
    # Tạo/Chọn Collection tên là "DanhSachGiaSu"
    collection = db["DanhSachGiaSu"]
    
except Exception as e:
    print("Lỗi kết nối cơ sở dữ liệu:", e)

# 2. HÀM XỬ LÝ KHI BẤM NÚT LƯU
def luu_du_lieu():
    # Lấy dữ liệu từ các ô nhập liệu trên giao diện
    ten_gia_su = entry_ten.get()
    mon_day = entry_mon.get()
    hoc_phi = entry_hocphi.get()

    # Kiểm tra xem người dùng đã nhập đủ chưa
    if ten_gia_su == "" or mon_day == "":
        messagebox.showwarning("Cảnh báo", "Vui lòng nhập Tên và Môn dạy!")
        return

    # Cấu trúc dữ liệu JSON (Document) để đẩy lên MongoDB
    du_lieu_moi = {
        "ho_ten": ten_gia_su,
        "mon_hoc": mon_day,
        "hoc_phi_du_kien": hoc_phi
    }

    try:
        # Lệnh insert_one giúp thêm 1 bản ghi vào MongoDB Atlas
        collection.insert_one(du_lieu_moi)
        messagebox.showinfo("Thành công", "Đã lưu thông tin Gia sư lên MongoDB Web!")
        
        # Xóa trắng form sau khi lưu thành công
        entry_ten.delete(0, tk.END)
        entry_mon.delete(0, tk.END)
        entry_hocphi.delete(0, tk.END)
    except Exception as e:
        messagebox.showerror("Lỗi", f"Không thể lưu dữ liệu: {e}")

# 3. TẠO GIAO DIỆN NGƯỜI DÙNG (UI) BẰNG TKINTER
root = tk.Tk()
root.title("Quản Lý Gia Sư - Nhập Liệu")
root.geometry("350x250") # Kích thước cửa sổ

# Nhãn và Ô nhập liệu cho Tên gia sư
tk.Label(root, text="Tên gia sư:").pack(pady=5)
entry_ten = tk.Entry(root, width=30)
entry_ten.pack()

# Nhãn và Ô nhập liệu cho Môn dạy
tk.Label(root, text="Môn dạy (VD: Toán, Lý):").pack(pady=5)
entry_mon = tk.Entry(root, width=30)
entry_mon.pack()

# Nhãn và Ô nhập liệu cho Học phí
tk.Label(root, text="Học phí/buổi (VNĐ):").pack(pady=5)
entry_hocphi = tk.Entry(root, width=30)
entry_hocphi.pack()

# Nút Bấm Lưu Dữ Liệu
btn_luu = tk.Button(root, text="Lưu vào MongoDB", bg="green", fg="white", command=luu_du_lieu)
btn_luu.pack(pady=20)

# Chạy vòng lặp để hiển thị cửa sổ ứng dụng
root.mainloop()
