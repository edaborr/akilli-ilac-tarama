from pathlib import Path

import cv2

RAW_DIR = Path("data/raw")
OUT_DIR = Path("data/processed")


def preprocess_image(image):
    # 1. Renkli görüntüyü gri tonlamaya (grayscale) çevir
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # 2. CLAHE: yerel kontrastı dengeler (karanlık ve parlak bölgelerde detayı korur)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)

    # 3. Hafif gürültü azaltma (bilateralFilter kenarları koruyarak düzleştirir)
    denoised = cv2.bilateralFilter(enhanced, d=7, sigmaColor=50, sigmaSpace=50)

    return denoised


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(RAW_DIR.glob("*.jpg"))
    if not files:
        print(f"Gorsel bulunamadi: {RAW_DIR}")
        return

    for path in files:
        image = cv2.imread(str(path))
        if image is None:
            print(f"{path.name}: OKUNAMADI")
            continue

        processed = preprocess_image(image)
        out_path = OUT_DIR / path.name
        cv2.imwrite(str(out_path), processed)
        print(f"Islendi -> {out_path}")


if __name__ == "__main__":
    main()