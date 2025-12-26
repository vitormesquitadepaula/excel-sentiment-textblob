#!/usr/bin/env python3
"""
Excel Sentiment Classifier (TextBlob)

Reads an Excel file (e.g., .xlsx/.xlsm), classifies sentiment for a text column using
TextBlob polarity, and writes the result to a new Excel file.

Typical use case
- Input file contains a column with message text
- Output adds an "experience" column with: Positive / Negative / Neutral
"""

from __future__ import annotations

import argparse
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Optional

import pandas as pd
from textblob import TextBlob


LabelSet = Literal["en", "pt"]


@dataclass(frozen=True)
class Config:
    input_path: Path
    output_path: Path
    id_column: str
    text_column: str
    output_column: str
    label_set: LabelSet
    neutral_threshold: float


def setup_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="sentiment_excel.py",
        description="Classify sentiment in an Excel column using TextBlob polarity.",
    )

    parser.add_argument(
        "-i",
        "--input",
        default="pis_ouvidoria.xlsm",
        help="Path to the input Excel file (.xlsx/.xlsm). Default: pis_ouvidoria.xlsm",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Path to the output Excel file (.xlsx). Default: <input_folder>/resultado.xlsx",
    )
    parser.add_argument(
        "--id-column",
        default="pi",
        help="Name of an identifier column to keep (optional for validation). Default: pi",
    )
    parser.add_argument(
        "--text-column",
        default="texto_da_mensagem",
        help="Name of the text column to analyze. Default: texto_da_mensagem",
    )
    parser.add_argument(
        "--output-column",
        default="experience",
        help="Name of the output sentiment column. Default: experience",
    )
    parser.add_argument(
        "--labels",
        choices=["en", "pt"],
        default="en",
        help="Output label language. en: Positive/Negative/Neutral, pt: Boa/Ruim/Neutra. Default: en",
    )
    parser.add_argument(
        "--neutral-threshold",
        type=float,
        default=0.05,
        help=(
            "Polarity values between [-threshold, +threshold] are treated as Neutral. "
            "Default: 0.05"
        ),
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose (debug) logging.",
    )

    return parser.parse_args()


def validate_columns(df: pd.DataFrame, required: list[str]) -> None:
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(
            f"Missing required column(s): {missing}. "
            f"Available columns: {list(df.columns)}"
        )


def get_labels(label_set: LabelSet) -> dict[str, str]:
    if label_set == "pt":
        return {"pos": "Boa", "neg": "Ruim", "neu": "Neutra"}
    return {"pos": "Positive", "neg": "Negative", "neu": "Neutral"}


def classify_sentiment(text: object, *, neutral_threshold: float, labels: dict[str, str]) -> str:
    """Classify text sentiment based on TextBlob polarity.

    Polarity range: [-1.0, 1.0]
    """
    if not isinstance(text, str) or not text.strip():
        return labels["neu"]

    polarity = TextBlob(text).sentiment.polarity

    if polarity > neutral_threshold:
        return labels["pos"]
    if polarity < -neutral_threshold:
        return labels["neg"]
    return labels["neu"]


def build_config(args: argparse.Namespace) -> Config:
    input_path = Path(args.input).expanduser().resolve()
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    if input_path.suffix.lower() not in {".xlsx", ".xlsm"}:
        raise ValueError("Input file must be .xlsx or .xlsm")

    output_path = (
        Path(args.output).expanduser().resolve()
        if args.output
        else input_path.parent / "resultado.xlsx"
    )

    return Config(
        input_path=input_path,
        output_path=output_path,
        id_column=args.id_column,
        text_column=args.text_column,
        output_column=args.output_column,
        label_set=args.labels,
        neutral_threshold=float(args.neutral_threshold),
    )


def run(cfg: Config) -> Path:
    logging.info("Reading input file: %s", cfg.input_path)
    df = pd.read_excel(cfg.input_path, engine="openpyxl")

    validate_columns(df, [cfg.text_column])

    labels = get_labels(cfg.label_set)

    logging.info("Classifying sentiment for column: %s", cfg.text_column)
    df[cfg.output_column] = df[cfg.text_column].apply(
        lambda x: classify_sentiment(x, neutral_threshold=cfg.neutral_threshold, labels=labels)
    )

    logging.info("Writing output file: %s", cfg.output_path)
    cfg.output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(cfg.output_path, index=False, engine="openpyxl")

    return cfg.output_path


def main() -> int:
    args = parse_args()
    setup_logging(args.verbose)

    try:
        cfg = build_config(args)
        out = run(cfg)
        logging.info("Done. Output saved to: %s", out)
        return 0
    except Exception as exc:
        logging.exception("Error: %s", exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
