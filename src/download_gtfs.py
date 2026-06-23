from __future__ import annotations

import argparse
import shutil
from pathlib import Path
from zipfile import ZipFile

import requests

DEFAULT_GTFS_URL = "https://www.arcgis.com/sharing/rest/content/items/8ffe62ad3b2f42e49814bf941654ea6c/data"


def download_file(url: str, out_path: Path, force: bool) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists() and not force:
        print(f"Arquivo ja existe: {out_path}")
        return

    print(f"Baixando GTFS de: {url}")
    with requests.get(url, stream=True, timeout=120) as response:
        response.raise_for_status()
        with out_path.open("wb") as f:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    f.write(chunk)

    print(f"Download concluido em: {out_path}")


def extract_zip(zip_path: Path, target_dir: Path, force: bool) -> None:
    if target_dir.exists() and force:
        shutil.rmtree(target_dir)

    if target_dir.exists() and any(target_dir.iterdir()) and not force:
        print(f"Pasta de extracao ja existe: {target_dir}")
        return

    target_dir.mkdir(parents=True, exist_ok=True)
    with ZipFile(zip_path, "r") as archive:
        archive.extractall(target_dir)

    print(f"Extracao concluida em: {target_dir}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Baixa e extrai o GTFS do Rio de Janeiro")
    parser.add_argument("--url", default=DEFAULT_GTFS_URL, help="URL do feed GTFS")
    parser.add_argument(
        "--zip-path",
        default="data/raw/gtfs_rio.zip",
        help="Caminho de saida para o arquivo zip",
    )
    parser.add_argument(
        "--extract-dir",
        default="data/raw/gtfs",
        help="Diretorio para extrair o GTFS",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Sobrescreve arquivos existentes",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    zip_path = Path(args.zip_path)
    extract_dir = Path(args.extract_dir)

    download_file(args.url, zip_path, args.force)
    extract_zip(zip_path, extract_dir, args.force)


if __name__ == "__main__":
    main()
