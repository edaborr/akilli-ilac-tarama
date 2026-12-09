
import streamlit as st
import sys
import tempfile
import inspect
from pathlib import Path
from PIL import Image
from io import BytesIO

# Proje ana klasörünü Python'a tanıt
PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Veritabanı fonksiyonları
from src.database import (
    create_table,
    get_log_count,
    get_logs,
    add_log,
    delete_log
)

# Görsel analiz fonksiyonu
from src.analyze import analyze_image
import inspect

st.write("ANALİZ DOSYASI:", inspect.getfile(analyze_image))


# Sayfa ayarları
st.set_page_config(
    page_title="Akıllı İlaç Tarama Sistemi",
    page_icon="🔎",
    layout="wide"
)


# Veritabanı bağlantısı
try:
    create_table()
    database_status = True
    database_error = None

except Exception as error:
    database_status = False
    database_error = error


# Tasarım ayarları
st.markdown("""
<style>
    .main {
        background-color: #f7f9fc;
    }

    .hero {
        background: linear-gradient(120deg, #183b56, #2878a5);
        padding: 35px;
        border-radius: 16px;
        color: white;
        margin-bottom: 25px;
    }

    .hero h1 {
        color: white;
        font-size: 32px;
    }

    .info-card {
        background: white;
        padding: 22px;
        border-radius: 14px;
        border: 1px solid #e5eaf0;
        min-height: 150px;
    }

    .info-card h3 {
        color: #183b56;
    }
</style>
""", unsafe_allow_html=True)


# Yan menü
st.sidebar.title("🔎 Proje Menüsü")

sayfa = st.sidebar.radio(
    "Sayfa seçiniz",
    ["Ana Sayfa", "Proje Hakkında", "Görsel Yükleme"]
)

st.sidebar.divider()
st.sidebar.caption("Akademik Proje | 2026")


# ANA SAYFA
if sayfa == "Ana Sayfa":

    st.markdown("""
    <div class="hero">
        <h1>Akıllı İlaç Tarama ve Bilgilendirme Sistemi</h1>
        <p>Görüntü işleme ve metin işleme üzerine akademik prototip</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Proje Genel Bakış")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="info-card">
            <h3>📷 Görüntü İşleme</h3>
            <p>Görüntü işleme çalışmalarının genel proje altyapısı.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="info-card">
            <h3>📝 Metin İşleme</h3>
            <p>Metin verileri üzerinde yürütülen akademik çalışmalar.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="info-card">
            <h3>💻 Uygulama</h3>
            <p>Projenin kullanıcı arayüzü ve genel ekran yapısı.</p>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # Veritabanı bölümü
    st.subheader("🗄️ Veritabanı Durumu")

    if database_status:

        if st.button("➕ Test Kaydı Ekle"):
            try:
                add_log("Uygulama üzerinden test kaydı oluşturuldu")
                st.success("Yeni kayıt başarıyla eklendi!")
                st.rerun()

            except Exception as error:
                st.error(f"Kayıt eklenemedi: {error}")

        log_count = get_log_count()
        logs = get_logs()

        st.success("Veritabanı bağlantısı başarılı!")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Toplam İşlem Kaydı", log_count)

        with col2:
            st.metric("Veritabanı", "SQLite")

        st.divider()

        st.subheader("📋 İşlem Kayıtları")

        with st.expander("İşlem Kayıtlarını Görüntüle", expanded=True):

            if logs:

                for log in logs:

                    col1, col2 = st.columns([5, 1])

                    with col1:
                        st.write(f"**Kayıt No:** {log[0]}")
                        st.write(f"**İşlem:** {log[1]}")
                        st.caption(f"Tarih: {log[2]}")

                    with col2:
                        if st.button("🗑️ Sil", key=f"sil_{log[0]}"):
                            try:
                                silindi = delete_log(log[0])

                                if silindi:
                                    st.success("Kayıt silindi!")
                                else:
                                    st.warning("Kayıt bulunamadı.")

                                st.rerun()

                            except Exception as error:
                                st.error(f"Kayıt silinemedi: {error}")

                    st.divider()

            else:
                st.info("Henüz kayıt bulunmuyor.")

    else:
        st.error("Veritabanına bağlanılamadı.")
        st.caption(str(database_error))

    st.divider()

    st.info(
        "Bu uygulama akademik amaçlı bir prototiptir. "
        "Tıbbi karar veya ilaç kullanım önerisi sunmaz."
    )


# PROJE HAKKINDA
elif sayfa == "Proje Hakkında":

    st.title("📚 Proje Hakkında")

    st.write("""
    Bu proje, bilgisayar mühendisliği kapsamında
    görüntü işleme, metin işleme ve yazılım geliştirme
    konularını bir araya getiren akademik bir çalışmadır.
    """)

    st.subheader("Kullanılan Teknolojiler")

    st.markdown("""
    - Python
    - Streamlit
    - SQLite
    - OpenCV
    - NumPy
    - Pandas
    - Matplotlib
    """)

    st.warning(
        "Uygulama akademik prototip niteliğindedir; "
        "tıbbi karar vermek için kullanılmamalıdır."
    )


# GÖRSEL YÜKLEME
elif sayfa == "Görsel Yükleme":

    st.title("📷 Görsel Yükleme")

    st.write(
        "Bilgisayarınızdan bir görsel seçerek "
        "ön izlemesini ve dosya bilgilerini görüntüleyebilirsiniz."
    )

    st.divider()

    # Yükleme anahtarını oluştur
    if "yukleme_anahtari" not in st.session_state:
        st.session_state.yukleme_anahtari = 0

    # Görsel yükleme alanı
    yuklenen_gorsel = st.file_uploader(
        "Bir görsel seçin",
        type=["jpg", "jpeg", "png"],
        help="JPG, JPEG veya PNG formatında, en fazla 5 MB görsel yükleyebilirsiniz.",
        key=f"gorsel_yukleme_{st.session_state.yukleme_anahtari}"
    )

    if yuklenen_gorsel is not None:

        # Dosya boyutunu hesapla
        dosya_boyutu = yuklenen_gorsel.size
        maksimum_boyut = 5 * 1024 * 1024

        if dosya_boyutu > maksimum_boyut:

            st.error("Dosya boyutu 5 MB sınırını aşıyor.")
            st.info("Lütfen daha küçük bir görsel seçin.")

        else:

            try:
                # Görseli bellekte aç
                gorsel = Image.open(
                    BytesIO(yuklenen_gorsel.getvalue())
                )

                # Görsel bilgilerini al
                genislik, yukseklik = gorsel.size
                format = gorsel.format

                st.success("Görsel başarıyla yüklendi!")

                col1, col2 = st.columns([2, 1])

                with col1:
                    st.subheader("🖼️ Görsel Önizleme")

                    st.image(
                        gorsel,
                        caption="Yüklediğiniz görsel",
                        use_container_width=True
                    )

                with col2:
                    st.subheader("📄 Dosya Bilgileri")

                    st.write("**Dosya adı**")
                    st.write(yuklenen_gorsel.name)

                    st.write("**Dosya formatı**")
                    st.write(format)

                    st.write("**Dosya boyutu**")
                    st.write(f"{dosya_boyutu / 1024:.2f} KB")

                    st.write("**Görsel genişliği**")
                    st.write(f"{genislik} piksel")

                    st.write("**Görsel yüksekliği**")
                    st.write(f"{yukseklik} piksel")

                    st.write("**Renk modu**")
                    st.write(gorsel.mode)

                st.divider()

                st.subheader("Yükleme Durumu")

                st.progress(100)
                st.success("Görsel yükleme ve kontrol işlemi tamamlandı.")

                # OCR VE İLAÇ EŞLEŞTİRME
                st.divider()

                if st.button("🔍 İlacı Analiz Et", type="primary"):

                    gecici_dosya = None

                    try:

                        with st.spinner("Görsel analiz ediliyor..."):

                            # Yüklenen görseli geçici dosyaya kaydet
                            with tempfile.NamedTemporaryFile(
                                suffix=Path(yuklenen_gorsel.name).suffix,
                                delete=False
                            ) as dosya:

                                dosya.write(
                                    yuklenen_gorsel.getvalue()
                                )

                                gecici_dosya = Path(dosya.name)

                            # OCR ve ilaç eşleştirme işlemi
                            sonuc = analyze_image(gecici_dosya)

                        st.subheader("🔎 Analiz Sonucu")

                        if sonuc["status"] == "matched":

                            st.success("Veritabanında olası bir ilaç eşleşmesi bulundu.")

                            st.write(
                                "**Olası ilaç adı:**",
                                sonuc["drug_name"]
                            )

                            st.write(
                                "**Etken madde:**",
                                sonuc["active_ingredient"]
                            )

                            st.write(
                                "**Kullanım alanı:**",
                                sonuc["usage_area"]
                            )

                            st.write(
                                "**Uyarılar:**",
                                sonuc["warnings"]
                            )

                            st.write(
                                "**Eşleşme skoru:**",
                                sonuc["score"]
                            )

                        elif sonuc["status"] == "uncertain":

                            st.warning("İlaç eşleşmesi kesin değil.")

                            st.write(
                                "**Olası ilaç:**",
                                sonuc["drug_name"]
                            )

                            st.write(
                                "**Eşleşme skoru:**",
                                sonuc["score"]
                            )

                            st.info(
                                "Bu sonuç yalnızca metin benzerliğine dayalıdır "
                                "ve doğrulanması gerekir."
                            )

                        else:

                            st.error("Veritabanında uygun bir eşleşme bulunamadı.")

                            st.write(
                                "Uyarılar:",
                                sonuc["warnings"]
                            )

                        # OCR tarafından okunan metin
                        with st.expander("OCR Karşılaştırma Sonuçları", expanded=True):

                             st.subheader("Orijinal Görselden Okunan Metin")
                             st.write(
                                 sonuc["original_ocr_text"] or "Orijinal OCR sonucu bulunamadı.")

                             st.divider()

                             st.subheader("İşlenmiş Görselden Okunan Metin")
                             st.write(
                                 sonuc["processed_ocr_text"] or "İşlenmiş OCR sonucu bulunamadı.")

                        st.info(
                            "Bu sonuç akademik prototip amaçlıdır. "
                            "OCR ve metin eşleştirme hataları oluşabilir. "
                            "İlaç tanımlaması veya kullanım kararı için "
                            "tek başına kullanılmamalıdır."
                        )

                    except Exception as error:

                        st.error(
                            f"Analiz sırasında hata oluştu: {error}"
                        )

                    finally:

                        # Geçici dosyayı sil
                        if gecici_dosya and gecici_dosya.exists():
                            gecici_dosya.unlink()

            except Exception:

                st.error(
                    "Yüklenen dosya geçerli bir görsel olarak açılamadı."
                )

            # Görseli kaldırma
            if st.button("🗑️ Görseli Kaldır", key="gorsel_kaldir"):

                st.session_state.yukleme_anahtari += 1
                st.rerun()

    else:

        st.info("Henüz bir görsel seçmediniz.")
