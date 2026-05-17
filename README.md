# Quan Trắc và Dự Báo Chất Lượng Không Khí (AQI)

Ứng dụng Desktop giúp theo dõi chỉ số chất lượng không khí (AQI) thời gian thực từ trạm quan trắc và cảm biến cá nhân, đồng thời tích hợp mô hình AI để dự báo xu hướng trong 30 ngày tới.

## Tính năng chính
- **Dữ liệu thời gian thực**: Lấy dữ liệu từ API WAQI (Hà Nội).
- **Kết nối cảm biến**: Đọc dữ liệu từ Arduino qua cổng Serial (COM3).
- **Dự báo AI**: Sử dụng mô hình LSTM để dự báo AQI 30 ngày tới.
- **Giao diện hiện đại**: Xây dựng bằng `customtkinter` với biểu đồ trực quan.

## Yêu cầu hệ thống
- **Hệ điều hành**: Windows 10/11.
- **Python**: Phiên bản 3.9 trở lên (Khuyên dùng 3.11).

## Hướng dẫn

# 1. Tạo môi trường ảo
```bash
python -m venv venv
```
# 2. Thiết lập cấu hình bảo mật
- Tạo tệp `.env` từ tệp mẫu:
```bash
copy .env.example .env
```
- Mở tệp `.env` và điền `API_KEY` của bạn.

# 3. Cài đặt thư viện
```bash
venv\Scripts\python.exe -m pip install -r requirements.txt
```
# 4. Chạy chương trình
```bash
venv\Scripts\python.exe main.py
```
## Cấu trúc dự án
- `main.py`: Điểm khởi đầu của ứng dụng.
- `frontend/`: Chứa mã nguồn giao diện.
- `backend/`: Chứa logic xử lý.
- `data/`: Nơi lưu trữ dữ liệu CSV lịch sử.
- `requirements.txt`: Danh sách các thư viện cần cài đặt.

## Lưu ý
- Nếu sử dụng cảm biến, hãy đảm bảo cổng **COM3** đã được kết nối (hoặc thay đổi trong `backend/config.py`).
- Lần đầu chạy tính năng dự báo AI có thể mất vài giây để nạp mô hình.

## Owned by
- Phạm Minh Phương