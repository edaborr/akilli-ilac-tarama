from pathlib import Path

import cv2

RAW_DIR = Path("data/raw")


def main():
    for path in sorted(RAW_DIR.glob("*.jpg")):
        image = cv2.imread(str(path))
        if image is None:
            print(f"{path.name}: OKUNAMADI")
            continue
        height, width = image.shape[:2]
        print(f"{path.name:20} {width} x {height} px")


if __name__ == "__main__":
    main()