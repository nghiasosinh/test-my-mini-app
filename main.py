import argparse
import json
import os
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"
DATA_FILE = BASE_DIR / "todos.json"


def load_env_file(env_path: Path = ENV_FILE) -> None:
    """Đọc các biến môi trường từ file .env (ưu tiên python-dotenv nếu có)."""
    try:
        from dotenv import load_dotenv  # type: ignore

        load_dotenv(env_path)
        return
    except ImportError:
        pass

    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            os.environ.setdefault(key, value)


def get_config() -> dict[str, str]:
    """Lấy cấu hình ứng dụng từ biến môi trường bằng os.getenv."""
    return {
        "INTERNAL_API_KEY": os.getenv("INTERNAL_API_KEY", ""),
        "APP_ENV": os.getenv("APP_ENV") or "development",
    }


def load_todos() -> list[dict[str, Any]]:
    if not DATA_FILE.exists():
        return []
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []


def save_todos(todos: list[dict[str, Any]]) -> None:
    DATA_FILE.write_text(
        json.dumps(todos, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def cmd_add(title: str) -> None:
    todos = load_todos()
    next_id = max((item["id"] for item in todos), default=0) + 1
    todos.append({"id": next_id, "title": title, "done": False})
    save_todos(todos)
    print(f"Đã thêm công việc #{next_id}: {title}")


def cmd_list() -> None:
    todos = load_todos()
    if not todos:
        print("Danh sách công việc hiện đang trống.")
        return

    for item in todos:
        status = "x" if item["done"] else " "
        print(f"[{status}] #{item['id']}: {item['title']}")


def cmd_done(todo_id: int) -> None:
    todos = load_todos()
    for item in todos:
        if item["id"] == todo_id:
            item["done"] = True
            save_todos(todos)
            print(f"Đã đánh dấu hoàn thành công việc #{todo_id}.")
            return
    print(f"Không tìm thấy công việc #{todo_id}.")


def cmd_delete(todo_id: int) -> None:
    todos = load_todos()
    new_todos = [item for item in todos if item["id"] != todo_id]
    if len(new_todos) == len(todos):
        print(f"Không tìm thấy công việc #{todo_id}.")
        return
    save_todos(new_todos)
    print(f"Đã xóa công việc #{todo_id}.")


def cmd_info(config: dict[str, str]) -> None:
    api_key_status = "đã cấu hình" if config["INTERNAL_API_KEY"] else "chưa cấu hình"
    print(f"APP_ENV: {config['APP_ENV']}")
    print(f"INTERNAL_API_KEY: {api_key_status}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Ứng dụng CLI đơn giản quản lý danh sách việc cần làm (To-do list)."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Thêm công việc mới")
    add_parser.add_argument("title", help="Nội dung công việc")

    subparsers.add_parser("list", help="Hiển thị danh sách công việc")

    done_parser = subparsers.add_parser("done", help="Đánh dấu hoàn thành công việc")
    done_parser.add_argument("id", type=int, help="ID công việc")

    delete_parser = subparsers.add_parser("delete", help="Xóa công việc")
    delete_parser.add_argument("id", type=int, help="ID công việc")

    subparsers.add_parser("info", help="Kiểm tra trạng thái cấu hình từ .env")
    return parser


def main() -> None:
    load_env_file()
    config = get_config()

    parser = build_parser()
    args = parser.parse_args()

    if args.command == "add":
        cmd_add(args.title)
    elif args.command == "list":
        cmd_list()
    elif args.command == "done":
        cmd_done(args.id)
    elif args.command == "delete":
        cmd_delete(args.id)
    elif args.command == "info":
        cmd_info(config)


if __name__ == "__main__":
    main()
