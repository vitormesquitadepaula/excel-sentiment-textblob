# Excel Sentiment Classifier (TextBlob)

A small, portfolio-friendly Python project that reads an Excel file (`.xlsx` / `.xlsm`),
runs a sentiment classification over a text column using **TextBlob polarity**, and
exports the results to a new Excel file.

## What it does

- Reads an input Excel file (default: `pis_ouvidoria.xlsm`)
- Validates required columns
- Classifies sentiment based on TextBlob polarity
- Adds an output column (default: `experience`)
- Saves a new Excel file (default: `resultado.xlsx`)

## Requirements

- Python 3.9+
- `pandas`
- `openpyxl`
- `textblob`

## Installation

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

## Usage

### Basic (defaults)

```bash
python sentiment_excel.py
```

This expects `pis_ouvidoria.xlsm` in the same folder and generates `resultado.xlsx`.

### Specify input/output and columns

```bash
python sentiment_excel.py --input "pis_ouvidoria.xlsm" --output "resultado.xlsx" --text-column "texto_da_mensagem"
```

### Portuguese labels (Boa/Ruim/Neutra)

```bash
python sentiment_excel.py --labels pt
```

### Tune neutral threshold

TextBlob polarity is in `[-1, 1]`. Values close to zero can be treated as Neutral.

```bash
python sentiment_excel.py --neutral-threshold 0.10
```

## Input format

Your input Excel file must contain a text column (default name: `texto_da_mensagem`).
You can override it with `--text-column`.

## Notes & limitations

- TextBlob polarity is a lightweight baseline, not a domain-tuned model.
- For better quality in Portuguese, consider training a model with `transformers`
  (e.g., BERTimbau) and evaluating on a labeled dataset.
- If you process sensitive data, make sure your repository does not include real customer data.

## License

MIT
