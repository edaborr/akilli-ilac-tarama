from pathlib import Path
import pandas as pd
from rapidfuzz import fuzz

DRUGS_CSV = Path("data/drugs.csv")


def load_drugs(csv_path: Path = DRUGS_CSV) -> pd.DataFrame:
    return pd.read_csv(csv_path)


def match_drug(ocr_text: str, drugs_df: pd.DataFrame, threshold: float = 75.0) -> dict:
    clean_ocr = " ".join(str(ocr_text).lower().split())
    if not clean_ocr:
        return {
            "status": "not_found",
            "drug_name": None,
            "score": 0.0,
            "active_ingredient": None,
            "usage_area": None,
            "warnings": ["Metin okunamadı. Lütfen kutuyu yeniden, net ve ışıklı çekin."],
        }

    best_row = None
    best_score = -1.0

    for _, row in drugs_df.iterrows():
        target = str(row["drug_name"]).lower()
        score = float(fuzz.partial_ratio(target, clean_ocr))
        if score > best_score:
            best_score = score
            best_row = row

    if best_row is not None and best_score >= threshold:
        status = "matched"
    elif best_score >= 55.0:
        status = "uncertain"
    else:
        status = "not_found"

    return {
        "status": status,
        "drug_name": best_row["drug_name"] if best_row is not None else None,
        "score": round(best_score, 1),
        "active_ingredient": best_row["active_ingredient"] if best_row is not None else None,
        "usage_area": best_row["usage_area"] if best_row is not None else None,
        "warnings": [best_row["warnings"]] if best_row is not None else [],
    }


if __name__ == "__main__":
    df = load_drugs()
    for sample in ["DroFlu Colc 200mg/30mg Tablet", "Par ol 500 mg Tablet", "anlamsiz metin"]:
        print(sample, "->", match_drug(sample, df))