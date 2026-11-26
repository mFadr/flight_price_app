import os
from pathlib import Path

# Cesty k datům. Výchozí je složka demo/data vedle Django projektu.
# Lze přepsat proměnnou prostředí LOCAL_DATA_PATH (stejně jako v původním config.py).
DEFAULT_BASE = Path(__file__).resolve().parent.parent / "data"

ENV = os.getenv("APP_ENV", "local")

BASE_PATHS = {
    "local": os.getenv("LOCAL_DATA_PATH", str(DEFAULT_BASE)),
    "cloud": "data",   # relativní cesta, leží vedle skriptů
}

BASE = Path(BASE_PATHS[ENV]).as_posix()

ORIGINS = ["PRG", "WAW", "BER", "VIE", "BUD"]

DATASET_PATHS = {code: f"{BASE}/FORM/{code}_form.csv" for code in sorted(ORIGINS)}

COM_PATHS = {code: f"{BASE}/COM/{code}_com.csv" for code in ORIGINS}

OUTPUT_PATHS = {f"{code}_form": f"{BASE}/FORM/{code}_form.csv" for code in ORIGINS}

GINI_RESULTS_PATH = f"{BASE}/gini_results.csv"
