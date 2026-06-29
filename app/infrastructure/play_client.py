from __future__ import annotations

from google.cloud import storage
from google.cloud.exceptions import NotFound
from google.oauth2 import service_account

from app.infrastructure.config import PlayConfig


class PlayConsoleStorageClient:
    def __init__(self, config: PlayConfig):
        if not config.bucket:
            raise ValueError("play: bucket is required")
        if not config.package_name:
            raise ValueError("play: package_name is required")
        if not config.service_account_path:
            raise ValueError("play: service_account_path is required")

        credentials = service_account.Credentials.from_service_account_file(
            config.service_account_path
        )
        self._client = storage.Client(
            credentials=credentials,
            project=credentials.project_id,
        )
        self._bucket_name = config.bucket.removeprefix("gs://").rstrip("/")
        self._package_name = config.package_name

    def installs_overview(self, year_month: str) -> bytes | None:
        blob_name = (
            f"stats/installs/installs_{self._package_name}_{year_month}_overview.csv"
        )
        blob = self._client.bucket(self._bucket_name).blob(blob_name)
        try:
            return blob.download_as_bytes()
        except NotFound:
            return None
