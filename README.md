# Akıllı İlaç Tarama ve Bilgilendirme Sistemi

Malatya Turgut Özal Üniversitesi · Görüntü İşleme Dersi Projesi

İlaç kutusu görüntülerinden OCR ile ilaç adını tanıyan ve doğrulanmış
kaynakla eşleştirerek bilgilendirme yapan prototip.

> ⚠️ Bu sistem yalnızca bilgilendirme amaçlıdır. Tıbbi tavsiye değildir.

## Ekip
- Eda Bor (02230202023)
- Beyza Akçoban (02230202028)

## Kurulum
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

## Yol Haritası
- [x] Kurulum ve repo yapısı
- [ ] Veri seti toplama
- [ ] Baseline OCR
- [ ] Görüntü ön işleme (OpenCV)
- [ ] Önce/sonra ölçümü (CER, WER)
- [ ] İlaç eşleştirme (fuzzy matching)
- [ ] Streamlit arayüzü
- [ ] Final rapor ve sunum