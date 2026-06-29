from __future__ import annotations

from dotenv import load_dotenv

from app.application.installed_audience_service import InstalledAudienceService
from app.application.trends_service import TrendsService
from app.infrastructure.appstore_client import AppStoreConnectClient
from app.infrastructure.config import load_config, load_play_config
from app.infrastructure.installed_audience_repository import PlayInstalledAudienceRepository
from app.infrastructure.play_client import PlayConsoleStorageClient
from app.infrastructure.sales_repository import AppStoreSalesRepository
from app.presentation.dashboard import render

load_dotenv()


def build_app_store_service() -> TrendsService:
    client = AppStoreConnectClient(load_config())
    repository = AppStoreSalesRepository(client)
    return TrendsService(repository)


def build_installed_audience_service() -> InstalledAudienceService:
    config = load_play_config()
    client = PlayConsoleStorageClient(config)
    repository = PlayInstalledAudienceRepository(client)
    return InstalledAudienceService(repository, config.package_name)


def main() -> None:
    render(build_app_store_service, build_installed_audience_service)


main()
