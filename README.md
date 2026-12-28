# Akıllı İlaç Tarama ve Bilgilendirme Sistemi

İlaç kutusu fotoğrafındaki yazıyı okuyup ilacı listeyle eşleştiren görüntü işleme dersi projesi.

> Yalnızca bilgilendirme amaçlıdır, tıbbi tavsiye değildir.

## Kurulum (Windows)

1. [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) programını Türkçe dil paketiyle kurun.
2. Proje klasöründe:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Çalıştırma

```powershell
python -m streamlit run src\app\streamlit_app.py
```

## Nasıl çalışır?

Fotoğraf → gri tonlama, CLAHE, bilateral filtre → OCR (Tesseract ve RapidOCR) → `data/drugs.csv` ile eşleştirme → bilgi kartı

İlacın tam adı okunamazsa bilgi gösterilmez, kullanıcı uyarılır.

## Filtre karşılaştırması

15 fotoğraf (3 ilaç), Tesseract, ortalama ad benzerlik skoru (0-100):

| Yöntem | Skor |
|---|---|
| Mevcut (CLAHE + bilateral) | 83,3 |
| Adaptive | 71,9 |
| CLAHE | 67,6 |
| Median | 67,2 |
| Orijinal | 57,8 |
| Sharpen | 52,4 |

Tekrar üretmek için fotoğrafları `data/raw` klasörüne koyup `python src\filter_compare.py` çalıştırın.

![Karşılaştırma](results/filter_compare.png)

## Sınırlılıklar

- Yalnızca listedeki ilaçlar tanınır.
- Parlama, kesik yazı ve çok bulanık çekim başarıyı düşürür.
- Tam perspektif düzeltme yoktur; eğik kutular döndürülerek okunur.

## Hazırlayanlar

Eda Bor, Beyza Akçoban