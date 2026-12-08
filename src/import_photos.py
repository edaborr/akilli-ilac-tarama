import shutil
from pathlib import Path

SOURCE_DIR = Path(r"C:\Users\EDA\OneDrive\Masaüstü\ilac_orijinal")
TARGET_DIR = Path("data/raw")


def main():
    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(SOURCE_DIR.glob("*.JPG"))
    if not files:
        print(f"Fotograf bulunamadi: {SOURCE_DIR}")
        return
    for source in files:
        target = TARGET_DIR / (source.stem.lower() + ".jpg")
        shutil.copy2(source, target)
        print(f"{source.name} -> {target.name}")


if __name__ == "__main__":
    main()