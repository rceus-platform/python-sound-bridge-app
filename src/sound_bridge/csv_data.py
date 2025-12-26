import csv
import threading
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from uuid import uuid4

DATA_DIR = Path("data/csv")
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Thread locks for each CSV file
locks = {
    "users": threading.Lock(),
    "platform_accounts": threading.Lock(),
    "tracks": threading.Lock(),
    "sync_jobs": threading.Lock(),
}


def _get_csv_path(table: str) -> Path:
    return DATA_DIR / f"{table}.csv"


def _read_csv(table: str) -> List[Dict]:
    path = _get_csv_path(table)
    if not path.exists():
        return []
    with open(path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


def _write_csv(table: str, data: List[Dict]):
    path = _get_csv_path(table)
    if not data:
        # Write header only
        headers = {
            "users": ["id", "email", "created_at"],
            "platform_accounts": [
                "id",
                "user_id",
                "platform",
                "platform_user_id",
                "access_token",
                "refresh_token",
                "token_expires_at",
                "created_at",
            ],
            "tracks": [
                "id",
                "title",
                "artist",
                "album",
                "duration_ms",
                "isrc",
                "created_at",
            ],
            "sync_jobs": [
                "id",
                "user_id",
                "source_platform",
                "target_platform",
                "status",
                "started_at",
                "completed_at",
                "created_at",
            ],
        }
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=headers.get(table, []))
            writer.writeheader()
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)


def get_next_id(table: str) -> int:
    with locks[table]:
        data = _read_csv(table)
        if not data:
            return 1
        ids = [int(row["id"]) for row in data if row["id"]]
        return max(ids) + 1 if ids else 1


# Users
def create_user(email: str) -> Dict:
    with locks["users"]:
        data = _read_csv("users")
        user_id = get_next_id("users")
        created_at = datetime.utcnow().isoformat()
        new_user = {
            "id": str(user_id),
            "email": email,
            "created_at": created_at,
        }
        data.append(new_user)
        _write_csv("users", data)
        return new_user


def get_user_by_email(email: str) -> Optional[Dict]:
    with locks["users"]:
        data = _read_csv("users")
        for row in data:
            if row["email"] == email:
                return row
        return None


def get_all_users() -> List[Dict]:
    with locks["users"]:
        return _read_csv("users")


def get_user_by_id(user_id: int) -> Optional[Dict]:
    with locks["users"]:
        data = _read_csv("users")
        for row in data:
            if int(row["id"]) == user_id:
                return row
        return None


# Platform Accounts
def create_platform_account(
    user_id: int,
    platform: str,
    platform_user_id: str,
    access_token: str,
    refresh_token: Optional[str] = None,
    token_expires_at: Optional[datetime] = None,
) -> Dict:
    with locks["platform_accounts"]:
        data = _read_csv("platform_accounts")
        account_id = get_next_id("platform_accounts")
        created_at = datetime.utcnow().isoformat()
        new_account = {
            "id": str(account_id),
            "user_id": str(user_id),
            "platform": platform,
            "platform_user_id": platform_user_id,
            "access_token": access_token,
            "refresh_token": refresh_token or "",
            "token_expires_at": token_expires_at.isoformat()
            if token_expires_at
            else "",
            "created_at": created_at,
        }
        data.append(new_account)
        _write_csv("platform_accounts", data)
        return new_account


def get_platform_account(platform: str, platform_user_id: str) -> Optional[Dict]:
    with locks["platform_accounts"]:
        data = _read_csv("platform_accounts")
        for row in data:
            if (
                row["platform"] == platform
                and row["platform_user_id"] == platform_user_id
            ):
                return row
        return None


def update_platform_account(account_id: int, **updates) -> Optional[Dict]:
    with locks["platform_accounts"]:
        data = _read_csv("platform_accounts")
        for i, row in enumerate(data):
            if int(row["id"]) == account_id:
                for key, value in updates.items():
                    if isinstance(value, datetime):
                        value = value.isoformat()
                    row[key] = str(value) if value is not None else ""
                _write_csv("platform_accounts", data)
                return row
        return None


def get_platform_accounts_by_platform(platform: str) -> List[Dict]:
    with locks["platform_accounts"]:
        data = _read_csv("platform_accounts")
        return [row for row in data if row["platform"] == platform]


# Tracks
def create_track(
    title: str,
    artist: str,
    album: Optional[str] = None,
    duration_ms: Optional[int] = None,
    isrc: Optional[str] = None,
) -> Dict:
    with locks["tracks"]:
        data = _read_csv("tracks")
        track_id = get_next_id("tracks")
        created_at = datetime.utcnow().isoformat()
        new_track = {
            "id": str(track_id),
            "title": title,
            "artist": artist,
            "album": album or "",
            "duration_ms": str(duration_ms) if duration_ms else "",
            "isrc": isrc or "",
            "created_at": created_at,
        }
        data.append(new_track)
        _write_csv("tracks", data)
        return new_track


def get_track_by_isrc_title_artist(
    isrc: Optional[str], title: str, artist: str
) -> Optional[Dict]:
    with locks["tracks"]:
        data = _read_csv("tracks")
        for row in data:
            if (
                isrc
                and row["isrc"] == isrc
                and row["title"] == title
                and row["artist"] == artist
            ):
                return row
            elif not isrc and row["title"] == title and row["artist"] == artist:
                return row
        return None


# Sync Jobs
def create_sync_job(
    user_id: int, source_platform: str, target_platform: str, status: str = "pending"
) -> Dict:
    with locks["sync_jobs"]:
        data = _read_csv("sync_jobs")
        job_id = str(uuid4())
        created_at = datetime.utcnow().isoformat()
        new_job = {
            "id": job_id,
            "user_id": str(user_id),
            "source_platform": source_platform,
            "target_platform": target_platform,
            "status": status,
            "started_at": "",
            "completed_at": "",
            "created_at": created_at,
        }
        data.append(new_job)
        _write_csv("sync_jobs", data)
        return new_job


def update_sync_job(job_id: str, **updates) -> Optional[Dict]:
    with locks["sync_jobs"]:
        data = _read_csv("sync_jobs")
        for i, row in enumerate(data):
            if row["id"] == job_id:
                for key, value in updates.items():
                    if isinstance(value, datetime):
                        value = value.isoformat()
                    row[key] = str(value) if value is not None else ""
                _write_csv("sync_jobs", data)
                return row
        return None
