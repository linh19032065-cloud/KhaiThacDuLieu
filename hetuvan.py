import pandas as pd
from pymongo import MongoClient
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ==========================================
# 1. KẾT NỐI VÀ LẤY DỮ LIỆU TỪ MONGODB
# ==========================================
print("Đang kết nối MongoDB và tải dữ liệu...")

HOST_URI = "mongodb://ac-5owe21i-shard-00-00.a0qovwl.mongodb.net:27017,ac-5owe21i-shard-00-01.a0qovwl.mongodb.net:27017,ac-5owe21i-shard-00-02.a0qovwl.mongodb.net:27017/?ssl=true&replicaSet=atlas-ej92n4-shard-0&authSource=admin&appName=Cluster0"

try:
    client = MongoClient(
        HOST_URI,
        username="nguyenthanhdanh305206_db_user",
        password="Danh305206Sol"
    )
    
    db = client["TrungTamGiaSu"]
    collection = db["DanhSachGiaSu"]
    
    # Tải dữ liệu xuống Pandas DataFrame
    data = list(collection.find())
    if not data:
        print("❌ CSDL đang trống. Vui lòng thêm dữ liệu trước.")
        exit()
        
    df = pd.DataFrame(data)
    
    # Tiền xử lý dữ liệu
    if '_id' in df.columns:
        df = df.drop(columns=['_id'])
    df = df.fillna("")
    
    print(f"✅ Đã tải thành công {len(df)} hồ sơ gia sư!\n")
    
except Exception as e:
    print("❌ Lỗi kết nối cơ sở dữ liệu:", e)
    exit()

# ==========================================
# 2. XÂY DỰNG MÔ HÌNH HỌC MÁY (TF-IDF)
# ==========================================
# Nâng cấp: Gộp cả cột Course_Name (Kaggle) và mon_hoc (Nhập tay) thành 1 khối text để AI tìm kiếm bao quát hơn
cot_mon_hoc = df.get('Course_Name', pd.Series([""] * len(df))).astype(str)
cot_nhap_tay = df.get('mon_hoc', pd.Series([""] * len(df))).astype(str)
df['dac_trung_so_sanh'] = cot_mon_hoc + " " + cot_nhap_tay

# Dạy cho máy học biến đổi chữ viết thành ma trận vector số học
tfidf = TfidfVectorizer()
tfidf_matrix = tfidf.fit_transform(df['dac_trung_so_sanh'])

# ==========================================
# 3. HÀM GỢI Ý GIA SƯ (COSINE SIMILARITY)
# ==========================================
def goi_y_gia_su(yeu_cau_tu_phu_huynh, top_k=3):
    print(f"--- KẾT QUẢ TÌM KIẾM CHO YÊU CẦU: '{yeu_cau_tu_phu_huynh}' ---")
    
    # Biến đổi yêu cầu của phụ huynh thành vector số
    yeu_cau_vector = tfidf.transform([yeu_cau_tu_phu_huynh])
    
    # Tính toán độ tương đồng
    diem_tuong_dong = cosine_similarity(yeu_cau_vector, tfidf_matrix).flatten()
    
    # Lấy ra index của top_k người có điểm cao nhất
    top_indices = diem_tuong_dong.argsort()[-top_k:][::-1]
    
    co_ket_qua = False
    for idx in top_indices:
        diem = diem_tuong_dong[idx]
        if diem > 0:  
            co_ket_qua = True
            
            # Linh hoạt lấy dữ liệu: Ưu tiên cột Kaggle, nếu không có thì lấy cột nhập thủ công
            ten = df.get('User_ID', df.get('ho_ten', pd.Series([""] * len(df)))).iloc[idx]
            mon = df.get('Course_Name', df.get('mon_hoc', pd.Series([""] * len(df)))).iloc[idx]
            phi = df.get('Subscription_Cost', df.get('hoc_phi_du_kien', pd.Series([""] * len(df)))).iloc[idx]
            
            print(f"✅ Gia sư (ID): {ten} | Môn: {mon} | Học phí: {phi} | (Độ khớp: {diem:.2f})")
            
    if not co_ket_qua:
        print("❌ Không tìm thấy gia sư nào phù hợp với yêu cầu này.")
    print("-" * 65 + "\n")

# ==========================================
# 4. CHẠY THỬ NGHIỆM THUẬT TOÁN
# ==========================================
# Gọi hàm với các môn học có trong dữ liệu Kaggle
goi_y_gia_su("Math", top_k=5)
goi_y_gia_su("Chemistry", top_k=3)