"""Secure update checks and installer staging for the Windows desktop app."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import logging
import os
from pathlib import Path
import subprocess
import tempfile
from typing import Callable
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from occidental.help_content import PUBLISHER, VERSION


logger = logging.getLogger(__name__)
REPOSITORY = "arianjoel93/occidental-maderas-software-impresion"
LATEST_RELEASE_API = f"https://api.github.com/repos/{REPOSITORY}/releases/latest"
DOWNLOAD_TIMEOUT_SECONDS = 15
INSTALLER_SUFFIX = "_Setup.exe"
CHECKSUM_FILE = "SHA256SUMS.txt"


class UpdateError(RuntimeError):
    """Raised when an update cannot be trusted or staged."""


@dataclass(frozen=True)
class ReleaseInfo:
    version: str
    installer_name: str
    installer_url: str
    checksums_url: str
    release_url: str


def version_tuple(value: str) -> tuple[int, int, int]:
    clean = value.strip().lstrip("vV")
    parts = clean.split(".")
    if len(parts) != 3 or any(not part.isdigit() for part in parts):
        raise UpdateError(f"Versión inválida: {value!r}")
    return tuple(int(part) for part in parts)


def is_newer_version(candidate: str, current: str = VERSION) -> bool:
    return version_tuple(candidate) > version_tuple(current)


def _read_url(url: str, *, opener: Callable = urlopen) -> bytes:
    if urlparse(url).scheme != "https":
        raise UpdateError("La actualización debe descargarse mediante HTTPS.")
    request = Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "Occidental-Maderas-Updater",
    })
    try:
        with opener(request, timeout=DOWNLOAD_TIMEOUT_SECONDS) as response:
            return response.read()
    except HTTPError:
        raise
    except (OSError, URLError) as error:
        raise UpdateError(f"No se pudo consultar la actualización: {error}") from error


def _asset_map(payload: dict) -> dict[str, str]:
    assets = payload.get("assets")
    if not isinstance(assets, list):
        raise UpdateError("La release no contiene assets válidos.")
    result = {}
    for asset in assets:
        if isinstance(asset, dict) and isinstance(asset.get("name"), str) and isinstance(asset.get("browser_download_url"), str):
            result[asset["name"]] = asset["browser_download_url"]
    return result


def parse_release(payload: dict, *, current: str = VERSION) -> ReleaseInfo | None:
    if not isinstance(payload, dict):
        raise UpdateError("La respuesta de releases no es válida.")
    tag = payload.get("tag_name")
    if not isinstance(tag, str):
        raise UpdateError("La release no tiene tag de versión.")
    version = tag.lstrip("vV")
    if not is_newer_version(version, current):
        return None

    assets = _asset_map(payload)
    installer_name = next((name for name in assets if name.endswith(INSTALLER_SUFFIX)), None)
    if not installer_name or CHECKSUM_FILE not in assets:
        raise UpdateError("La release no contiene instalador y checksums completos.")
    if Path(installer_name).name != installer_name:
        raise UpdateError("El nombre del instalador publicado no es seguro.")
    return ReleaseInfo(
        version=version,
        installer_name=installer_name,
        installer_url=assets[installer_name],
        checksums_url=assets[CHECKSUM_FILE],
        release_url=payload.get("html_url", ""),
    )


def check_for_update(*, api_url: str = LATEST_RELEASE_API, current: str = VERSION,
                     opener: Callable = urlopen) -> ReleaseInfo | None:
    try:
        response = _read_url(api_url, opener=opener)
    except HTTPError as error:
        if error.code == 404:
            return None
        raise UpdateError(f"No se pudo consultar la actualización: HTTP {error.code}.") from error
    try:
        payload = json.loads(response.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as error:
        raise UpdateError("La respuesta de releases no es JSON válido.") from error
    return parse_release(payload, current=current)


def expected_checksum(checksums: str, artifact_name: str) -> str:
    for line in checksums.splitlines():
        fields = line.strip().split(maxsplit=1)
        if len(fields) == 2 and fields[1].lstrip("*") == artifact_name:
            value = fields[0].lower()
            if len(value) == 64 and all(char in "0123456789abcdef" for char in value):
                return value
    raise UpdateError(f"No hay SHA-256 publicado para {artifact_name}.")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_authenticode(path: Path) -> bool:
    """Return True only when Windows reports a valid Authenticode signature."""

    if os.name != "nt":
        return False
    command = (
        "param([string]$Path) "
        "$signature = Get-AuthenticodeSignature -LiteralPath $Path; "
        "[Console]::Write(\"$($signature.Status)|$($signature.SignerCertificate.Subject)\")"
    )
    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", command, str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    status, _, subject = result.stdout.strip().partition("|")
    return (
        result.returncode == 0
        and status.lower() == "valid"
        and PUBLISHER.lower() in subject.lower()
    )


def download_verified_installer(release: ReleaseInfo, destination_dir: Path | None = None,
                                *, opener: Callable = urlopen,
                                signature_checker: Callable[[Path], bool] = verify_authenticode) -> Path:
    destination_dir = destination_dir or Path(tempfile.gettempdir()) / "Occidental Maderas" / "updates"
    destination_dir.mkdir(parents=True, exist_ok=True)
    installer = destination_dir / release.installer_name
    installer.write_bytes(_read_url(release.installer_url, opener=opener))
    checksums = _read_url(release.checksums_url, opener=opener).decode("utf-8")
    expected = expected_checksum(checksums, release.installer_name)
    actual = sha256_file(installer)
    if actual != expected:
        installer.unlink(missing_ok=True)
        raise UpdateError("El hash SHA-256 del instalador no coincide con la release.")
    if not signature_checker(installer):
        installer.unlink(missing_ok=True)
        raise UpdateError("El instalador no tiene una firma Authenticode válida.")
    logger.info("Verified update installer staged: %s", installer.name)
    return installer


def installer_command(path: Path) -> list[str]:
    return [str(path), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"]


def launch_installer(path: Path) -> None:
    subprocess.Popen(installer_command(path), cwd=str(path.parent))
