from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def run_step(step_name: str, args: list[str]) -> None:
    print(f"\n=== {step_name} ===")
    cmd = [sys.executable] + args
    print("Executando:", " ".join(cmd))
    subprocess.run(cmd, check=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Pipeline completo do projeto de fluxo maximo")
    parser.add_argument("--scope", choices=["brt", "all", "zone_norte_bus"], default="brt")
    parser.add_argument("--vehicle-capacity", type=float, default=80.0)
    parser.add_argument("--force-download", action="store_true")
    parser.add_argument("--skip-download", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    project_root = Path(__file__).resolve().parent.parent
    src_dir = project_root / "src"

    if not args.skip_download:
        download_args = [str(src_dir / "download_gtfs.py")]
        if args.force_download:
            download_args.append("--force")
        run_step("Download GTFS", download_args)

    run_step(
        "Construcao do grafo",
        [
            str(src_dir / "build_graph.py"),
            "--scope",
            args.scope,
            "--vehicle-capacity",
            str(args.vehicle_capacity),
        ],
    )

    run_step(
        "Analise de fluxo maximo",
        [
            str(src_dir / "maxflow_analysis.py"),
        ],
    )

    print("\nPipeline concluido com sucesso.")


if __name__ == "__main__":
    main()
