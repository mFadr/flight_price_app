import pandas as pd
import numpy as np
from config import DATASET_PATHS

# =====================================================================
# Kalkulátor Giniho koeficientu
# Vychází z: Santos & Dias (2024) — "An assessment of the true Gini
# coefficient regarding the fulfilment of the basic criteria for
# inequality measures", Acta Scientiarum Technology, v.46, e64563
#
# Implementovány jsou dvě formulace:
#
#   Standardní Gini (rovnice 5 ve studii):
#       G = Σ_i Σ_j |xi - xj| / (2 * x̄ * n²)
#       Zahrnuje rozdíly prvku se sebou samým (n² dvojic)
#
#   True Gini (rovnice 6 ve studii — doporučeno):
#       GT = Σ_{i<j} |xi - xj| / (x̄ * n * (n-1))
#       Vylučuje rozdíly prvku se sebou samým (jen n*(n-1)/2 unikátních dvojic)
#       GT = (n / (n-1)) * G
#
# True Gini je preferovaná formulace, protože měří pouze
# rozdíly mezi odlišnými jednotlivci (bez fiktivních nulových dvojic).
# =====================================================================

# ── Sloupce k analýze ─────────────────────────────────────────────────
# Podle potřeby zde přidejte nebo odeberte sloupce
COLUMNS_OF_INTEREST = [
    'price',
    'est. co2 (kg)',
    'avg co2 (kg/hr)',
    'emissions_per_seat (avg)'
]

# ── Volitelné: filtr na konkrétní destinaci ──────────────────────────
# Nastavte na None pro zahrnutí všech tras, nebo např. "AMS" pro filtraci
DESTINATION_FILTER = None   # e.g. "AMS", "BCN", "FCO", "LON"


# =====================================================================
# Jádrové funkce
# =====================================================================
def true_gini(values: np.ndarray) -> float:
    """
    True Gini coefficient (Equation 6, Santos & Dias 2024).

    GT = Σ_{i<j} |xi - xj| / (x̄ * n * (n-1))

    Only considers unique pairs (i < j), excluding self-on-self
    differences. Returns NaN if fewer than 2 valid values or mean = 0.
    Range: [0, 1] where 0 = perfect equality, 1 = maximal inequality.
    """
    v = values[~np.isnan(values)]
    v = v[v >= 0]           # studie předpokládá xi >= 0
    n = len(v)
    if n < 2:
        return np.nan
    mean = np.mean(v)
    if mean == 0:
        return np.nan
    # Vektorizované absolutní rozdíly pro všechny unikátní dvojice (i < j)
    diff_sum = np.sum(np.abs(v[:, None] - v[None, :]))  # zahrnuje i==j (=0)
    diff_sum /= 2           # každá dvojice je započtena dvakrát -> dělení 2
    return diff_sum / (mean * n * (n - 1))


def standard_gini(values: np.ndarray) -> float:
    """
    Standard Gini coefficient (Equation 5, Santos & Dias 2024).

    G = Σ_i Σ_j |xi - xj| / (2 * x̄ * n²)

    Includes self-on-self differences. Related to True Gini by:
    GT = (n / (n-1)) * G
    """
    v = values[~np.isnan(values)]
    v = v[v >= 0]
    n = len(v)
    if n < 2:
        return np.nan
    mean = np.mean(v)
    if mean == 0:
        return np.nan
    diff_sum = np.sum(np.abs(v[:, None] - v[None, :]))
    return diff_sum / (2 * mean * n ** 2)


def interpret_gini(g: float) -> str:
    """Qualitative interpretation of Gini value."""
    if np.isnan(g):
        return "N/A"
    if g < 0.2:
        return "Very low inequality"
    if g < 0.3:
        return "Low inequality"
    if g < 0.4:
        return "Moderate inequality"
    if g < 0.5:
        return "High inequality"
    return "Very high inequality"


# =====================================================================
# Načtení a zpracování datasetů
# =====================================================================
def load_dataset(origin: str, path: str) -> pd.DataFrame | None:
    try:
        df = pd.read_csv(path, sep=r"[\t;,]", engine="python")
        df.columns = df.columns.str.strip().str.lower()
        return df
    except Exception as e:
        print(f"  ✗ Could not load {origin}: {e}")
        return None


def find_column(df: pd.DataFrame, target: str) -> str | None:
    """Find column by partial case-insensitive match."""
    target_clean = target.lower().replace(" ", "").replace(".", "").replace("(", "").replace(")", "")
    for col in df.columns:
        col_clean = col.lower().replace(" ", "").replace(".", "").replace("(", "").replace(")", "")
        if target_clean in col_clean or col_clean in target_clean:
            return col
    return None


def parse_numeric(series: pd.Series) -> np.ndarray:
    """Parse column to float, stripping any currency symbols or strings."""
    return pd.to_numeric(
        series.astype(str).str.replace(r"[^\d.]", "", regex=True),
        errors="coerce"
    ).values


# =====================================================================
# Hlavní analýza
# =====================================================================
print("=" * 70)
print("GINI COEFFICIENT ANALYSIS")
print("Based on: Santos & Dias (2024) — True Gini Coefficient")
print("=" * 70)

results = []

for origin, path in DATASET_PATHS.items():
    df = load_dataset(origin, path)
    if df is None:
        continue

    print(f"\n{'─' * 70}")
    print(f"ORIGIN: {origin}  ({len(df)} total records)")
    print(f"{'─' * 70}")

    # Volitelný filtr destinace
    if DESTINATION_FILTER:
        dest_col = find_column(df, "destination")
        if dest_col:
            df = df[df[dest_col].astype(str).str.upper() == DESTINATION_FILTER.upper()]
            print(f"  Filter: destination = {DESTINATION_FILTER}  ({len(df)} records)")

    # Analýza každého sloupce
    for col_target in COLUMNS_OF_INTEREST:
        col = find_column(df, col_target)
        if col is None:
            print(f"  {'─' * 28}  {col_target:<30} → column not found")
            continue

        values = parse_numeric(df[col])
        valid   = values[~np.isnan(values)]
        valid   = valid[valid >= 0]
        n       = len(valid)

        if n < 2:
            print(f"  {col_target:<32} → insufficient data (n={n})")
            continue

        gt = true_gini(values)
        g  = standard_gini(values)

        print(
            f"  {col_target:<32} "
            f"n={n:>6}  "
            f"mean={np.mean(valid):>9.2f}  "
            f"True Gini={gt:.4f}  "
            f"Std Gini={g:.4f}  "
            f"[{interpret_gini(gt)}]"
        )

        results.append({
            "origin":        origin,
            "column":        col_target,
            "n":             n,
            "mean":          round(np.mean(valid), 4),
            "median":        round(np.median(valid), 4),
            "std":           round(np.std(valid), 4),
            "true_gini":     round(gt, 6),
            "standard_gini": round(g, 6),
            "interpretation": interpret_gini(gt)
        })

# =====================================================================
# Souhrnná tabulka
# =====================================================================
print(f"\n{'=' * 70}")
print("SUMMARY — True Gini by column across all origins")
print(f"{'=' * 70}")

results_df = pd.DataFrame(results)

if not results_df.empty:
    for col_target in COLUMNS_OF_INTEREST:
        subset = results_df[results_df["column"] == col_target]
        if subset.empty:
            continue
        print(f"\n  {col_target.upper()}")
        print(f"  {'Origin':<8} {'True Gini':>10} {'Std Gini':>10} {'Mean':>10} {'Interpretation'}")
        print(f"  {'─' * 60}")
        for _, row in subset.iterrows():
            print(
                f"  {row['origin']:<8} "
                f"{row['true_gini']:>10.4f} "
                f"{row['standard_gini']:>10.4f} "
                f"{row['mean']:>10.2f}  "
                f"{row['interpretation']}"
            )

    # Porovnání nerovnosti cen mezi jednotlivými odletovými letišti
    price_results = results_df[results_df["column"] == "price"]
    if not price_results.empty:
        print(f"\n{'─' * 70}")
        print("PRICE INEQUALITY RANKING (True Gini, ascending):")
        print(f"{'─' * 70}")
        ranked = price_results.sort_values("true_gini")
        for rank, (_, row) in enumerate(ranked.iterrows(), 1):
            bar = "█" * int(row["true_gini"] * 40)
            print(f"  {rank}. {row['origin']}  {row['true_gini']:.4f}  {bar}")

    # Uložení výsledků do CSV
    output_path = "gini_results.csv"
    results_df.to_csv(output_path, index=False, sep=";")
    print(f"\n✓ Full results saved to: {output_path}")

print(f"\n{'=' * 70}")
print("NOTE: True Gini satisfies symmetry, scale invariance, and the")
print("Pigou-Dalton transfer principle, but NOT the population principle.")
print("It cannot be classified as a relative inequality index (RII).")
print("Reference: Santos & Dias (2024), Acta Scientiarum Technology.")
print(f"{'=' * 70}\n")