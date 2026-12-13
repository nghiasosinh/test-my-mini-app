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


def cmd_add(titles: list[str]) -> None:
    todos = load_todos()
    next_id = max((item["id"] for item in todos), default=0) + 1
    added: list[dict[str, Any]] = []

    for raw_title in titles:
        title = raw_title.strip()
        if not title:
            continue
        item = {"id": next_id, "title": title, "done": False}
        todos.append(item)
        added.append(item)
        next_id += 1

    if not added:
        print("Không có nội dung công việc hợp lệ để thêm.")
        return

    save_todos(todos)
    for item in added:
        print(f"Đã thêm công việc #{item['id']}: {item['title']}")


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


def cmd_delete(todo_ids: list[int], delete_all: bool = False) -> None:
    todos = load_todos()

    if delete_all:
        if not todos:
            print("Danh sách công việc hiện đang trống.")
            return
        count = len(todos)
        save_todos([])
        print(f"Đã xóa toàn bộ {count} công việc.")
        return

    unique_ids = list(dict.fromkeys(todo_ids))
    existing_ids = {item["id"] for item in todos}
    deleted_ids = [tid for tid in unique_ids if tid in existing_ids]
    missing_ids = [tid for tid in unique_ids if tid not in existing_ids]

    if deleted_ids:
        deleted_set = set(deleted_ids)
        new_todos = [item for item in todos if item["id"] not in deleted_set]
        save_todos(new_todos)
        deleted_str = ", ".join(f"#{tid}" for tid in deleted_ids)
        print(f"Đã xóa công việc: {deleted_str}.")

    if missing_ids:
        missing_str = ", ".join(f"#{tid}" for tid in missing_ids)
        print(f"Không tìm thấy công việc: {missing_str}.")


def cmd_info(config: dict[str, str]) -> None:
    api_key_status = "đã cấu hình" if config["INTERNAL_API_KEY"] else "chưa cấu hình"
    print(f"APP_ENV: {config['APP_ENV']}")
    print(f"INTERNAL_API_KEY: {api_key_status}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Ứng dụng CLI đơn giản quản lý danh sách việc cần làm (To-do list)."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Thêm một hoặc nhiều công việc mới")
    add_parser.add_argument(
        "titles",
        nargs="+",
        help="Một hoặc nhiều nội dung công việc",
    )

    subparsers.add_parser("list", help="Hiển thị danh sách công việc")

    done_parser = subparsers.add_parser("done", help="Đánh dấu hoàn thành công việc")
    done_parser.add_argument("id", type=int, help="ID công việc")

    delete_parser = subparsers.add_parser(
        "delete", help="Xóa một, nhiều hoặc toàn bộ công việc"
    )
    delete_parser.add_argument(
        "ids",
        nargs="*",
        type=int,
        help="Một hoặc nhiều ID công việc cần xóa",
    )
    delete_parser.add_argument(
        "-a",
        "--all",
        action="store_true",
        help="Xóa toàn bộ danh sách công việc",
    )

    subparsers.add_parser("info", help="Kiểm tra trạng thái cấu hình từ .env")
    return parser


def main() -> None:
    load_env_file()
    config = get_config()

    parser = build_parser()
    args = parser.parse_args()

    if args.command == "add":
        cmd_add(args.titles)
    elif args.command == "list":
        cmd_list()
    elif args.command == "done":
        cmd_done(args.id)
    elif args.command == "delete":
        if args.all and args.ids:
            parser.error("Không thể dùng đồng thời danh sách ID và cờ --all.")
        if not args.all and not args.ids:
            parser.error("Vui lòng nhập ít nhất một ID hoặc dùng --all để xóa tất cả.")
        cmd_delete(args.ids, delete_all=args.all)
    elif args.command == "info":
        cmd_info(config)


if __name__ == "__main__":
    main()
