# To-do List CLI

Ứng dụng CLI đơn giản bằng Python quản lý danh sách việc cần làm, có hỗ trợ đọc cấu hình từ file `.env` thông qua `os.getenv`.

## Yêu cầu

- Python 3.10+ (chỉ dùng thư viện chuẩn; tùy chọn cài `python-dotenv` nếu muốn)

## Cấu hình

1. Tạo file `.env` từ file mẫu:
   ```bash
   cp .env.example .env
   ```
2. Mở `.env` và điền giá trị cho `INTERNAL_API_KEY` và `APP_ENV` (ví dụ: `development` hoặc `production`).

## Cách chạy

```bash
# Kiểm tra cấu hình môi trường
python3 main.py info

# Thêm 1 hoặc nhiều công việc cùng lúc
python3 main.py add "Viết tài liệu hướng dẫn"
python3 main.py add "Đi chợ" "Nấu cơm" "Tập thể dục"

# Xem danh sách công việc
python3 main.py list

# Đánh dấu hoàn thành công việc theo ID
python3 main.py done 1

# Xóa 1, nhiều hoặc toàn bộ công việc
python3 main.py delete 1
python3 main.py delete 2 3
python3 main.py delete --all
```
