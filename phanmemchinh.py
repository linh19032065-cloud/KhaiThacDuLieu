import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
from pymongo import MongoClient
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re

try:
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

# ==========================================
# 1. KẾT NỐI MONGODB & BIẾN TOÀN CỤC
# ==========================================
MONGO_URI = "mongodb://nguyenthanhdanh305206_db_user:Danh305206Sol@ac-5owe21i-shard-00-00.a0qovwl.mongodb.net:27017,ac-5owe21i-shard-00-01.a0qovwl.mongodb.net:27017,ac-5owe21i-shard-00-02.a0qovwl.mongodb.net:27017/?ssl=true&replicaSet=atlas-ej92n4-shard-0&authSource=admin&appName=Cluster0"

# Tỷ giá USD -> VNĐ
TY_GIA = 25000 

try:
    client = MongoClient(MONGO_URI)
    db = client["TrungTamGiaSu"]
    collection = db["DanhSachGiaSu"]
    print("✅ Kết nối MongoDB thành công!")
except Exception as e:
    messagebox.showerror("Lỗi Mạng", f"Không thể kết nối MongoDB:\n{e}")
    exit()

df = pd.DataFrame()
tfidf = TfidfVectorizer()
tfidf_matrix = None

# ==========================================
# 2. HÀM CỐT LÕI (DỮ LIỆU & AI)
# ==========================================
def cap_nhat_mo_hinh_ai():
    global df, tfidf, tfidf_matrix
    try:
        data = list(collection.find())
        if not data: return
        df = pd.DataFrame(data).fillna("")
        
        cot_mon_hoc = df.get('Course_Name', pd.Series([""] * len(df))).astype(str)
        cot_nhap_tay = df.get('mon_hoc', pd.Series([""] * len(df))).astype(str)
        df['dac_trung_so_sanh'] = cot_mon_hoc + " " + cot_nhap_tay
        
        tfidf_matrix = tfidf.fit_transform(df['dac_trung_so_sanh'])
        print("🤖 AI đã học xong dữ liệu mới nhất!")
    except Exception as e:
        print("Lỗi AI:", e)

def tai_du_lieu_len_bang():
    """Tải dữ liệu lên Tab 1 và tự động chuyển đổi USD sang VNĐ"""
    for row in tree_quan_ly.get_children(): tree_quan_ly.delete(row)
    try:
        danh_sach = collection.find().sort("_id", -1).limit(100)
        for gs in danh_sach:
            ten = gs.get("User_ID", gs.get("ho_ten", "N/A"))
            mon = gs.get("Course_Name", gs.get("mon_hoc", "N/A")) 
            phi_goc = str(gs.get("Subscription_Cost", gs.get("hoc_phi_du_kien", "0")))
            
            # Lọc lấy số
            so_tien_str = re.sub(r'[^\d.]', '', phi_goc)
            phi_num = float(so_tien_str) if so_tien_str else 0.0
            
            # XỬ LÝ CHUYỂN ĐỔI TIỀN TỆ
            if 0 < phi_num < 10000: 
                phi_num = phi_num * TY_GIA
                
            phi_hien_thi = f"{phi_num:,.0f} đ" if phi_num > 0 else "Thỏa thuận"
            
            tree_quan_ly.insert("", tk.END, values=(ten, mon, phi_hien_thi))
    except Exception as e:
        print("Lỗi tải bảng:", e)

# --- Các hàm Tab 1 ---
def luu_du_lieu():
    if not entry_ten.get() or not entry_mon.get():
        messagebox.showwarning("Cảnh báo", "Vui lòng nhập Tên và Môn dạy!")
        return
    try:
        collection.insert_one({"ho_ten": entry_ten.get(), "mon_hoc": entry_mon.get(), "hoc_phi_du_kien": entry_hocphi.get()})
        messagebox.showinfo("Thành công", "Đã lưu Gia sư!")
        entry_ten.delete(0, tk.END); entry_mon.delete(0, tk.END); entry_hocphi.delete(0, tk.END)
        tai_du_lieu_len_bang(); cap_nhat_mo_hinh_ai()
    except Exception as e: messagebox.showerror("Lỗi", str(e))

def nhap_tu_csv():
    file_path = filedialog.askopenfilename(title="Chọn file CSV", filetypes=[("CSV files", "*.csv")])
    if not file_path: return
    try:
        data_json = pd.read_csv(file_path).fillna("").to_dict(orient='records')
        if data_json:
            collection.insert_many(data_json)
            messagebox.showinfo("Thành công", f"Import {len(data_json)} dòng thành công!")
            tai_du_lieu_len_bang(); cap_nhat_mo_hinh_ai()
    except Exception as e: messagebox.showerror("Lỗi", str(e))

# --- Hàm Tab 2 (Tích hợp AI & Lọc Giá Bằng VNĐ) ---
def thuc_hien_goi_y_ai():
    yeu_cau = txt_tim_kiem.get().strip()
    ngan_sach_str = txt_ngan_sach.get().strip()
    
    if not yeu_cau:
        messagebox.showwarning("Cảnh báo", "Vui lòng nhập môn học cần tìm!")
        return
    if tfidf_matrix is None: return

    try:
        ngan_sach_toi_da = float(ngan_sach_str) if ngan_sach_str else float('inf')
    except ValueError:
        messagebox.showerror("Lỗi", "Ngân sách phải là số (VD: 500000)!")
        return

    for row in tree_ai.get_children(): tree_ai.delete(row)
        
    yeu_cau_vector = tfidf.transform([yeu_cau])
    diem_tuong_dong = cosine_similarity(yeu_cau_vector, tfidf_matrix).flatten()
    top_indices = diem_tuong_dong.argsort()[::-1] 
    
    so_luong_tim_thay = 0
    for idx in top_indices:
        diem = diem_tuong_dong[idx]
        if diem > 0:
            phi_goc = str(df.get('Subscription_Cost', df.get('hoc_phi_du_kien', pd.Series([""] * len(df)))).iloc[idx])
            
            so_tien_str = re.sub(r'[^\d.]', '', phi_goc)
            phi_num = float(so_tien_str) if so_tien_str else 0.0
            
            # XỬ LÝ CHUYỂN ĐỔI TIỀN TỆ ĐỂ SO SÁNH
            if 0 < phi_num < 10000:
                phi_num = phi_num * TY_GIA
                
            # Chỉ hiển thị nếu học phí (sau khi đã đổi ra VNĐ) <= ngân sách (VNĐ)
            if phi_num <= ngan_sach_toi_da:
                ten = df.get('User_ID', df.get('ho_ten', pd.Series([""] * len(df)))).iloc[idx]
                mon = df.get('Course_Name', df.get('mon_hoc', pd.Series([""] * len(df)))).iloc[idx]
                
                # Format hiển thị (vd: 500,000 đ)
                phi_hien_thi = f"{phi_num:,.0f} đ" if phi_num > 0 else "Thỏa thuận"
                
                tree_ai.insert("", "end", values=(ten, mon, phi_hien_thi, f"{diem:.2f}"))
                so_luong_tim_thay += 1
                
                if so_luong_tim_thay >= 5: break 
                
    if so_luong_tim_thay == 0:
        messagebox.showinfo("Thông báo", "Không tìm thấy gia sư nào phù hợp với môn học và ngân sách này!")

# --- Hàm Tab 3 (Trực quan hóa) ---
def ve_bieu_do_mon_hoc():
    if not HAS_MATPLOTLIB:
        messagebox.showerror("Thiếu thư viện", "Vui lòng chạy lệnh: python -m pip install matplotlib")
        return
    if df.empty: return
    
    cot_mon = 'Course_Name' if 'Course_Name' in df.columns else 'mon_hoc'
    top_mon = df[cot_mon].value_counts().head(7)
    
    plt.figure(figsize=(9, 5))
    top_mon.plot(kind='bar', color='skyblue', edgecolor='black')
    plt.title('Top 7 Môn Học Được Phân Bổ Nhiều Nhất', fontsize=14, fontweight='bold')
    plt.xlabel('Môn Học', fontsize=12)
    plt.ylabel('Số Lượng Gia Sư', fontsize=12)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show() 

# ==========================================
# 3. GIAO DIỆN NGƯỜI DÙNG (UI)
# ==========================================
root = tk.Tk()
root.title("Hệ Thống Khai Thác Dữ Liệu Gia Sư (AI & Dashboard)")
root.geometry("850x700")

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=10, pady=10)

# --- TAB 1: QUẢN LÝ ---
tab1 = tk.Frame(notebook, bg="#f9f9f9")
notebook.add(tab1, text="1. Quản Lý Dữ Liệu")

tk.Label(tab1, text="Tên gia sư:", bg="#f9f9f9").pack(pady=(15,0))
entry_ten = tk.Entry(tab1, width=45); entry_ten.pack()
tk.Label(tab1, text="Môn dạy:", bg="#f9f9f9").pack()
entry_mon = tk.Entry(tab1, width=45); entry_mon.pack()
tk.Label(tab1, text="Học phí (VNĐ):", bg="#f9f9f9").pack()
entry_hocphi = tk.Entry(tab1, width=45); entry_hocphi.pack()
tk.Button(tab1, text="Lưu Nhập Tay", bg="green", fg="white", command=luu_du_lieu).pack(pady=10)
tk.Button(tab1, text="Import CSV Kaggle", bg="#0052cc", fg="white", command=nhap_tu_csv, width=30).pack()

frame_tree1 = tk.Frame(tab1); frame_tree1.pack(pady=15, fill=tk.BOTH, expand=True, padx=20)
tree_quan_ly = ttk.Treeview(frame_tree1, columns=("c1", "c2", "c3"), show="headings", height=8)
tree_quan_ly.heading("c1", text="Mã/Tên"); tree_quan_ly.heading("c2", text="Môn Dạy"); tree_quan_ly.heading("c3", text="Học Phí (Đã Quy Đổi)")
tree_quan_ly.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

# --- TAB 2: TÌM KIẾM AI ---
tab2 = tk.Frame(notebook, bg="#f0f8ff")
notebook.add(tab2, text="2. Gợi Ý Bằng AI")

tk.Label(tab2, text="MÔN HỌC (vd: Math):", font=("Arial", 10, "bold"), bg="#f0f8ff").pack(pady=(20, 0))
txt_tim_kiem = tk.Entry(tab2, font=("Arial", 14), width=35); txt_tim_kiem.pack(pady=5)

tk.Label(tab2, text="NGÂN SÁCH TỐI ĐA (VNĐ - vd: 500000):", font=("Arial", 10, "bold"), bg="#f0f8ff").pack(pady=(10, 0))
txt_ngan_sach = tk.Entry(tab2, font=("Arial", 14), width=35); txt_ngan_sach.pack(pady=5)
tk.Label(tab2, text="(Hệ thống tự động loại bỏ các gia sư có học phí vượt ngân sách)", bg="#f0f8ff", fg="gray").pack()

tk.Button(tab2, text="🔍 Phân Tích & Gợi Ý", font=("Arial", 11, "bold"), bg="#ff8c00", fg="white", command=thuc_hien_goi_y_ai, width=25).pack(pady=15)

frame_tree2 = tk.Frame(tab2); frame_tree2.pack(pady=5, fill=tk.BOTH, expand=True, padx=20)
tree_ai = ttk.Treeview(frame_tree2, columns=("c1", "c2", "c3", "c4"), show="headings", height=10)
tree_ai.heading("c1", text="Gia Sư"); tree_ai.column("c1", width=200)
tree_ai.heading("c2", text="Môn Học"); tree_ai.column("c2", width=150)
tree_ai.heading("c3", text="Học Phí"); tree_ai.column("c3", width=120)
tree_ai.heading("c4", text="Độ Khớp (AI)"); tree_ai.column("c4", width=100)
tree_ai.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

# --- TAB 3: DASHBOARD BÁO CÁO ---
tab3 = tk.Frame(notebook, bg="#e6e6fa")
notebook.add(tab3, text="3. Dashboard Thống Kê")

tk.Label(tab3, text="TRỰC QUAN HÓA DỮ LIỆU", font=("Arial", 16, "bold"), bg="#e6e6fa", fg="#333").pack(pady=30)
tk.Label(tab3, text="Sử dụng thư viện Matplotlib để khai phá kho dữ liệu 30.000+ bản ghi", bg="#e6e6fa").pack(pady=10)

tk.Button(tab3, text="📊 Xem Biểu Đồ Top Môn Học", font=("Arial", 12, "bold"), bg="#8a2be2", fg="white", 
          command=ve_bieu_do_mon_hoc, width=30, height=2).pack(pady=20)

# ==========================================
# KHỞI CHẠY
# ==========================================
tai_du_lieu_len_bang()
cap_nhat_mo_hinh_ai()
root.mainloop()