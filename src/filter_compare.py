"""Tüm yöntemleri aynı fotoğraflarda, aynı OCR ayarıyla karşılaştırır."""
import shutil
import sys
from pathlib import Path

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import pytesseract
from rapidfuzz import fuzz

sys.path.insert(0, str(Path(__file__).parent))
from preprocess import preprocess_image

tesseract = shutil.which("tesseract") or shutil.which(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
if tesseract:
    pytesseract.pytesseract.tesseract_cmd = tesseract


def gray(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)


METHODS = {
    "orijinal": lambda img: img,
    "mevcut": preprocess_image,
    "median": lambda img: cv2.medianBlur(gray(img), 5),
    "clahe": lambda img: cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray(img)),
    "sharpen": lambda img: cv2.addWeighted(gray(img), 1.5, cv2.GaussianBlur(gray(img), (0, 0), 3), -0.5, 0),
    "adaptive": lambda img: cv2.adaptiveThreshold(
        gray(img), 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 10),
}


def main():
    truth = pd.read_csv("data/ground_truth.csv", encoding="utf-8-sig").set_index("ilac_id")
    rows = []
    for path in sorted(Path("data/raw").glob("*.jpg")):
        parts = path.stem.split("_")
        if len(parts) != 2 or parts[0] not in truth.index:
            print(f"Atlandı: {path.name}")
            continue
        image = cv2.imread(str(path))
        if image is None:
            print(f"Okunamadı: {path.name}")
            continue
        expected = truth.loc[parts[0], "ilac_adi"]
        for name, method in METHODS.items():
            text = " ".join(pytesseract.image_to_string(method(image), lang="tur+eng").split())
            score = round(fuzz.partial_ratio(expected.lower(), text.lower()), 1)
            rows.append({"file": path.name, "condition": parts[1], "method": name, "score": score})
        print(f"Bitti: {path.name}")

    if not rows:
        print("data/raw içinde uygun fotoğraf bulunamadı.")
        return

    df = pd.DataFrame(rows)
    Path("results").mkdir(exist_ok=True)
    df.to_csv("results/filter_compare.csv", index=False, encoding="utf-8-sig")

    order = list(METHODS)
    table = df.pivot_table(index="condition", columns="method", values="score")[order]
    table.loc["GENEL"] = df.groupby("method")["score"].mean()[order]
    print("\nFotoğraf sayısı:", df["file"].nunique())
    print(table.round(1).to_string())
    print("\n80 ve üstü fotoğraf sayısı:")
    print((df["score"] >= 80).groupby(df["method"]).sum()[order].to_string())

    table.plot(kind="bar", figsize=(11, 6), rot=0)
    plt.ylabel("Ortalama ad benzerlik skoru")
    plt.xlabel("Çekim koşulu")
    plt.ylim(0, 105)
    plt.legend(title="Yöntem", ncol=6, loc="upper center", bbox_to_anchor=(0.5, 1.1))
    plt.tight_layout()
    plt.savefig("results/filter_compare.png", dpi=200)


if __name__ == "__main__":
    main()