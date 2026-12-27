"""Rebuild synthetic scale and public demo SQLite databases from raw evidence."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ingest.pipeline import ingest_dataset
from trust.engine import run_forensic_reasoning

TARGETS: tuple[tuple[Path, str, str], ...] = (
    (Path("datasets/synthetic/scale_100"), "cases", "chronotrust.db"),
    (Path("datasets/synthetic/scale_500"), "cases", "chronotrust.db"),
    (Path("datasets/synthetic/scale_1000"), "cases", "chronotrust.db"),
    (Path("datasets/synthetic/scale_5000"), "cases", "chronotrust.db"),
    (Path("datasets/synthetic/scale_10000"), "cases", "chronotrust.db"),
    (Path("datasets/public"), "converted", "chronotrust_public.db"),
)


def build_all(force: bool = False) -> list[Path]:
    """Build missing (or all, when force=True) demo databases from raw evidence."""
    schema = ROOT / "schema.sql"
    built: list[Path] = []
    for rel_base, evidence_dir, db_name in TARGETS:
        base = ROOT / rel_base
        dest = base / db_name
        if dest.is_file() and not force:
            continue
        try:
            config, records = ingest_dataset(
                base / "source_profiles.yaml",
                base / evidence_dir,
                dest,
                schema,
            )
            run_forensic_reasoning(dest, config, records)
        except Exception:
            dest.unlink(missing_ok=True)
            raise
        built.append(dest)
    return built


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--force",
        action="store_true",
        help="Rebuild databases even if they already exist.",
    )
    args = parser.parse_args(argv)
    built = build_all(force=args.force)
    if built:
        for path in built:
            print(f"Built {path.relative_to(ROOT)}")
    else:
        print("All demo databases already exist (use --force to rebuild).")


if __name__ == "__main__":
    main()
