from pathlib import Path
import uuid
import httpx

from ..config import get_settings


class StorageService:
    """Stores uploaded study files locally and mirrors to Supabase Storage when configured."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.root = Path(self.settings.storage_dir)
        self.root.mkdir(parents=True, exist_ok=True)

    def save_file(self, user_id: str, workspace_id: str, filename: str, content: bytes, content_type: str) -> str:
        safe_name = Path(filename).name.replace(" ", "_")
        rel_path = f"{user_id}/{workspace_id}/{uuid.uuid4().hex}_{safe_name}"
        dest = self.root / rel_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(content)

        if self.settings.supabase_url and self.settings.supabase_service_role_key:
            self._upload_to_supabase(rel_path, content, content_type)

        return rel_path

    def read_file(self, storage_path: str) -> bytes:
        full_path = (self.root / storage_path).resolve()
        if not str(full_path).startswith(str(self.root.resolve())):
            raise ValueError("Invalid storage path")
        if not full_path.exists():
            raise FileNotFoundError(storage_path)
        return full_path.read_bytes()

    def delete_file(self, storage_path: str) -> None:
        full_path = (self.root / storage_path).resolve()
        if str(full_path).startswith(str(self.root.resolve())) and full_path.exists():
            full_path.unlink()

    def _upload_to_supabase(self, rel_path: str, content: bytes, content_type: str) -> None:
        url = f"{self.settings.supabase_url.rstrip('/')}/storage/v1/object/{self.settings.supabase_storage_bucket}/{rel_path}"
        headers = {
            "Authorization": f"Bearer {self.settings.supabase_service_role_key}",
            "apikey": self.settings.supabase_service_role_key,
            "Content-Type": content_type or "application/octet-stream",
        }
        try:
            with httpx.Client(timeout=10.0) as client:
                client.post(url, content=content, headers=headers)
        except httpx.HTTPError:
            # Local copy remains primary in hybrid fallback mode
            pass
