# Nhóm 13 · Bài 10B · Phân tích dao động tắt dần và cộng hưởng

## 1. Mở dự án bằng VS Code trên Windows

1. Nhấn chuột phải vào tệp ZIP, chọn **Extract All…** rồi **Extract**.
2. Mở VS Code, chọn **File → Open Folder…**. Chọn đúng thư mục chứa trực tiếp app.py, model.py và requirements.txt. Nếu thấy thêm một thư mục Bai10B bên trong, mở tiếp thư mục đó.
3. Chọn **Terminal → New Terminal**, dùng PowerShell ở máy Windows. Terminal mới thường nằm ngay tại thư mục đang mở. Gõ từng lệnh bên dưới, nhấn Enter sau mỗi dòng.

Kiểm tra vị trí và tên tệp.

~~~powershell
pwd
dir
~~~

Kết quả cần thấy app.py và requirements.txt. Khi mở đúng thư mục bằng Open Folder, bạn có thể chạy các lệnh tiếp ngay tại đây.

Kiểm tra Python.

~~~powershell
py -3.12 --version
~~~

Nếu chưa có Python 3.12, tải Python 3.12 (Windows 64-bit) tại https://www.python.org/downloads/windows/ và chọn cài Python Launcher. Mở lại terminal sau khi cài.

Tạo môi trường riêng trong thư mục dự án.

~~~powershell
py -3.12 -m venv .venv
~~~

Cài thư viện. Lần đầu cần Internet. Đợi terminal trả về dấu nhắc rồi mới gõ lệnh tiếp.

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
~~~

Chạy web.

~~~powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
~~~

Giữ cửa sổ terminal mở. Trình duyệt thường tự mở. Nếu cần, nhấn Ctrl và nhấp **Local URL** trong terminal. Mặc định là http://localhost:8501. Để dừng, chọn terminal rồi nhấn Ctrl+C. Lần sau mở cùng thư mục và chỉ chạy lại lệnh cuối. Những lệnh trên dùng trực tiếp Python của môi trường riêng nên dùng được cả khi PowerShell chặn Activate.ps1.

## 2. Làm thử một lượt

- Thanh bên hiển thị số giai đoạn hoàn thành trong quy trình Giới thiệu → Nhập số liệu → Kết quả. Nút **Quay lại trang trước** đưa bạn về trang vừa xem. Công cụ **Phân tích từ tệp** nằm riêng bên dưới.
- Di chuột lên biểu tượng tròn ngay cạnh tên ô để đọc tên, đơn vị, cách nhập và khoảng giá trị.
- Mỗi đồ thị có nút **↺ Khôi phục đồ thị** để hiện lại toàn bộ hai trục sau khi kéo hoặc phóng to. Nếu đã sửa số liệu ở trang kết quả, mở mục điều chỉnh và bấm **Khôi phục bộ tham số lúc mở kết quả** để lấy lại cả bộ số ban đầu.

- Tab 1 giới thiệu mô hình vật – lò xo ngang, lực cản nhớt và ngoại lực hình cos. Bấm **Tiếp theo**.
- Tab 2 chọn **Cản yếu**. Bộ mẫu dùng m = 1 kg, k = 25 N/m, b = 1 N·s/m, F₀ = 1 N, ω = 5 rad/s, x₀ = 0.10 m, v₀ = 0, T = 15 s. Đổi giá trị bằng cách gõ số rồi nhấn Enter. Bấm **Tính toán và xem kết quả**.
- Tab 3 phải cho ω₀ = 5 rad/s, f₀ ≈ 0.796 Hz, Q = 5, ζ = 0.1, ωᵣ ≈ 4.950 rad/s. Bấm **Phát**, thử dừng hoặc kéo thanh thời gian. Vật bên phải vạch giữa có x dương. Dùng giá trị x hiện bên dưới để đọc biên độ theo mét.
- Mở **Điều chỉnh tham số ngay trên đồ thị**. Đổi ω từ 2 lên 4.95 rồi lên 8 rad/s. Với bộ mẫu, biên độ đáp ứng điều hòa lớn nhất gần 4.95 rad/s. Các giá trị cập nhật khi xác nhận ô. Đường cộng hưởng quét nhiều ω, còn x(t) chỉ dùng ω đang chọn.
- Để thấy rõ ba chế độ tự do, đặt F₀ = 0, x₀ = 0.10 và v₀ = 0. Giữ m = 1, k = 25. Lần lượt nhập b = 1, 10 và 15. Quan sát x(t) đi qua vị trí cân bằng nhiều lần ở cản yếu. Hai trường hợp sau trở về cân bằng, trường hợp quá cản chậm hơn với điều kiện đầu này.
- Biểu đồ phổ phân chia cơ năng trung bình theo tần số. Mỗi điểm có đơn vị J/bin. Nếu tăng T, khoảng cách giữa các bin tần số giảm. Khi chụp kết quả, ghi rõ bộ tham số và thời gian khảo sát.
- Tải chuỗi thời gian và đường cộng hưởng bằng hai nút dưới đồ thị. Khi lưu nhiều lần, đặt tên gợi nhớ bộ tham số (ví dụ b1_cong_huong.csv).

## 3. Công cụ Phân tích từ tệp

Chọn đúng loại, bấm tải tệp mẫu hoặc mở thư mục du_lieu_mau. Hai tệp thực nghiệm mẫu là **dữ liệu mô phỏng có thêm sai lệch nhỏ** để minh họa. Có thể chỉnh bằng Excel rồi lưu .xlsx, giữ nguyên tên cột và cho dữ liệu vào sheet đầu tiên. CSV dùng dấu chấm thập phân.

| Loại | Cột | Kết quả |
|---|---|---|
| Bộ tham số | m, k, b, F0, omega. Có thể thêm x0, v0, T | Bảng đặc trưng cho từng dòng. Chọn một dòng để xem đầy đủ hoạt ảnh, đồ thị và xuất CSV. |
| Li độ thực nghiệm | t_s, x_m | So sánh li độ đo với mô phỏng tại cùng thời điểm bằng nội suy tuyến tính, tính RMSE theo mét. |
| Biên độ thực nghiệm | omega_rad_s, A_m | Đối chiếu với đường biên độ lý thuyết tại đúng tần số đã đo và tính RMSE. |

Với dữ liệu thực nghiệm, mở phần **Tham số mô hình dùng để đối chiếu** rồi đặt theo hệ đã đo. Hai tệp mẫu dùng bộ **Cản yếu** mặc định. Các giá trị mặc định cho cột tùy chọn vắng mặt trong tệp tham số là x0 = 0.1, v0 = 0, T = 15. Nếu thêm cột, điền số cho mọi dòng. t_s bắt đầu tính từ lúc lấy điều kiện đầu. A_m là biên độ một phía. Nếu dụng cụ cho biên độ đỉnh–đỉnh, chia hai trước khi nhập. Sai lệch từng điểm bằng giá trị đo trừ giá trị mô hình.

## 4. Bố cục mã nguồn

| Tệp | Nội dung |
|---|---|
| app.py | Giao diện 4 trang, điều hướng, bộ tham số, vẽ đồ thị, đọc tệp và tải kết quả |
| model.py | Tính x, v, cơ năng, phổ FFT, đặc trưng hệ và đường cộng hưởng |
| animation.html | Vẽ lò xo và vật bằng Canvas, phát/dừng và tua theo mẫu li độ |
| .streamlit/config.toml | Chủ đề màu của ứng dụng |
| requirements.txt | Thư viện Python cần cài |

Trong model.py, simulate() dùng trạng thái gồm x, v, cos(ωt), sin(ωt). Với ma trận hệ M, mỗi mẫu kế tiếp bằng exp(MΔt) nhân trạng thái hiện tại. Cách này xử lý chung cản yếu, tới hạn, quá cản và không cản. Hàm amplitude() tính biên độ đáp ứng điều hòa khi quét ω. Đỉnh của đường này có thể khác cực đại của chuỗi x(t) còn chứa quá độ.

## 5. Đối chiếu khi báo cáo

| Phần đề | Minh họa trên ứng dụng |
|---|---|
| 4 điểm | Tab 2 nhập m, k, b, F₀, ω. Tab 3 hiển thị x(t), giản đồ pha, f₀, Q, ωᵣ. |
| 3 điểm | Chỉnh tham số ngay ở tab 3, quan sát đường cộng hưởng và phân loại theo ζ. |
| 3 điểm | Tải CSV đường cộng hưởng và dữ liệu chuyển động. Mục Phân tích từ tệp so sánh với tệp đo. |
| Khuyến khích | Hoạt ảnh và phổ năng lượng. Bản giao chạy bằng Python và Streamlit trong VS Code. |
