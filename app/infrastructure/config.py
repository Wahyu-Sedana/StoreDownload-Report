from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AppStoreConfig:
    key_id: str
    issuer_id: str
    vendor_number: str
    private_key: str


@dataclass(frozen=True)
class PlayConfig:
    bucket: str
    package_name: str
    service_account_path: str


def load_config() -> AppStoreConfig:
    key_path = os.getenv("ASC_KEY_PATH") or "AuthKey_Z4N5YXP25D.p8"
    with open(key_path, "r", encoding="utf-8") as handle:
        private_key = handle.read()

    return AppStoreConfig(
        key_id=os.getenv("ASC_KEY_ID") or "Z4N5YXP25D",
        issuer_id=os.getenv("ASC_ISSUER_ID", ""),
        vendor_number=os.getenv("ASC_VENDOR_NUMBER", ""),
        private_key=private_key,
    )


def load_play_config() -> PlayConfig:
    return PlayConfig(
        bucket=os.getenv("PLAY_BUCKET", ""),
        package_name=os.getenv("PLAY_PACKAGE_NAME", ""),
        service_account_path=os.getenv("PLAY_SA_KEY_PATH") or "play-sa.json",
    )
