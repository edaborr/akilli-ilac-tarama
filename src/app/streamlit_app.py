import sys
import re

from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2
import numpy as np
import plotly.graph_objects as go
import pytesseract
import streamlit as st

from PIL import Image, ImageOps


# =====================================================
# 1. PROJE KLASÖRÜ VE BACKEND BAĞLANTILARI
# =====================================================

ROOT = Path(__file__).resolve().parents[2]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.database import (
    create_table,
    get_logs,
    delete_log
)

from src.preprocess import preprocess_image


# =====================================================
# 2. SAYFA AYARLARI
# =====================================================

st.set_page_config(
    page_title="Akıllı İlaç Tarama",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =====================================================
# 3. TASARIM VE RENK AYARLARI
# =====================================================

st.html("""
<style>

.stApp {
    background: linear-gradient(
        125deg,
        #F5F8FE,
        #EAF4FC 56%,
        #EAF9FB
    );
    color: #101B34;
}

header[data-testid="stHeader"] {
    display: none;
}

.block-container {
    max-width: 1310px;
    padding: 0 2.2% 12px;
}

[data-testid="stVerticalBlock"] {
    gap: 8px;
}

/* Üst menü */

.st-key-head {
    background: white;
    padding: 6px 2.4%;
    margin: 0;
    width: 100% !important;
    border-bottom: 1px solid #DFEBF6;
    border-radius: 0 0 12px 12px;
}

.st-key-head [data-testid="stMarkdownContainer"] p {
    color: #111D35;
}

.st-key-head [data-testid="stColumn"]:first-child p {
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: clamp(17px, 2vw, 25px);
    letter-spacing: -0.7px;
}

.st-key-head [data-testid="stColumn"]:first-child p:before {
    content: "";
    flex: 0 0 32px;
    height: 14px;
    border-radius: 20px;
    background: linear-gradient(
        90deg,
        #0883AC 46%,
        white 46% 54%,
        #11C7DE 54%
    );
    transform: rotate(-45deg);
}

.st-key-head button {
    border: none;
    background: white;
    color: #132942;
    min-height: 32px;
    padding: 3px 8px;
    border-radius: 20px;
}

.st-key-head button p {
    font-size: 13px;
}

.st-key-head button[kind="primary"] {
    background: #163C66;
}

.st-key-head button[kind="primary"] p {
    color: white;
}

/* Fotoğraf yükleme alanı */

[data-testid="stFileUploaderDropzone"] {
    background: #FFFFFFC7;
    border: 1.5px dashed #61B9DF;
    border-radius: 13px;
    display: flex;
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
    padding: 6px 16px;
    min-height: 56px;
}

[data-testid="stFileUploaderDropzone"]:before {
    content: "İlaç fotoğrafını buraya sürükle";
    color: #12243E;
    font-size: 14px;
    font-weight: 650;
    white-space: nowrap;
}

[data-testid="stFileUploaderDropzone"]:has(
    [data-testid="stFileChip"]
):before {
    content: "Yüklenen fotoğraf";
}

[data-testid="stFileUploaderDropzoneInstructions"] {
    display: none;
}

[data-testid="stFileUploaderDropzone"] button[kind="secondary"] {
    background: linear-gradient(
        115deg,
        #0A96B4,
        #0876A4
    );
    color: white;
    border: none;
    min-height: 32px;
    padding: 3px 20px;
    border-radius: 10px;
}

[data-testid="stFileUploaderDropzone"] button[kind="secondary"] p {
    font-size: 0;
}

[data-testid="stFileUploaderDropzone"] button[kind="secondary"] p:after {
    content: "Dosya seç";
    font-size: 14px;
    color: white;
    font-weight: 650;
}

[data-testid="stFileUploaderDropzone"] button[kind="secondary"]
[data-testid="stIconMaterial"] {
    display: none;
}

/* Genel kart tasarımı */

.st-key-bilgi,
.st-key-photo,
.st-key-namebox,
.st-key-activebox,
.st-key-meter,
.st-key-stages,
.st-key-hist,
.st-key-conf,
.st-key-ready {
    background: white;
    border-radius: 15px;
    box-shadow: 0 4px 14px #245B9010;
    padding: 11px 14px;
    border: 1px solid #E5EEF7;
}

/* Fotoğraf kartı */

.st-key-photo {
    padding: 8px;
}

.st-key-photo img,
.st-key-stages img {
    width: 100%;
    object-fit: contain;
    background: #EAF1F8;
    border-radius: 9px;
}

.st-key-photo img {
    height: clamp(144px, 22vh, 258px);
}

.st-key-stages img {
    height: clamp(68px, 12vh, 152px);
}

/* İlaç adı ve etken madde kartları */

.st-key-namebox,
.st-key-activebox {
    min-height: clamp(
        75px,
        calc(11vh + 4px),
        133px
    );
    justify-content: center;
    overflow-wrap: anywhere;
    gap: 1px;
}

.st-key-namebox {
    background: linear-gradient(
        126deg,
        #173560,
        #0E6497 65%,
        #02A2B8
    );
    color: white;
    border: none;
}

.st-key-namebox p,
.st-key-activebox p {
    font-size: 13px;
    line-height: 1.15;
}

.st-key-namebox p {
    color: white;
}

.st-key-activebox p {
    color: #42556E;
}

.st-key-namebox strong,
.st-key-activebox strong {
    display: block;
    font-size: clamp(19px, 2.3vw, 32px);
    letter-spacing: -0.6px;
    line-height: 1.13;
    margin-top: 5px;
}

.st-key-activebox strong {
    font-size: clamp(15px, 1.55vw, 23px);
    color: #132039;
}

/* Grafik kartları */

.st-key-meter,
.st-key-hist,
.st-key-conf,
.st-key-stages {
    gap: 4px;
}

.st-key-meter p,
.st-key-hist p,
.st-key-conf p,
.st-key-stages p {
    color: #101C33;
    font-size: clamp(14px, 1.3vw, 19px);
    letter-spacing: -0.35px;
    line-height: 1.3;
}

.st-key-meter {
    min-height: clamp(
        162px,
        calc(22vh + 18px),
        276px
    );
    justify-content: space-evenly;
}

/* Görüntü işleme aşamaları */

.st-key-stages [data-testid="stImageCaption"] {
    background: #DFF8F2;
    border-radius: 20px;
    padding: 2px 10px;
    margin: 5px auto 0;
    width: fit-content;
    color: #164F52;
    font-size: 12px;
    line-height: 1.25;
}

.st-key-stages [data-testid="stColumn"] {
    position: relative;
}

.st-key-stages [data-testid="stColumn"]:not(:last-child):after {
    content: "›";
    position: absolute;
    right: -12px;
    top: 24%;
    color: #008F96;
    font-size: 22px;
    font-weight: 600;
}

.st-key-stages p span,
.st-key-conf p span,
.st-key-hist p span {
    color: #088E95;
}

/* Açıklama yazıları */

.st-key-meter [data-testid="stCaptionContainer"] p,
.st-key-conf [data-testid="stCaptionContainer"] p,
.st-key-hist [data-testid="stCaptionContainer"] p {
    font-size: 12px;
    text-align: center;
    color: #415874;
    letter-spacing: 0;
}

.st-key-meter [data-testid="stCaptionContainer"] p {
    background: #EDF4FC;
    color: #214669;
    border-radius: 16px;
    padding: 4px;
}

.st-key-ready {
    padding: 38px;
    text-align: center;
}

[data-testid="stExpander"] {
    background: white;
    border-radius: 12px;
}

/* Dar ekranlar */

@media(max-width: 640px) {

    .st-key-head [data-testid="stHorizontalBlock"] {
        gap: 3px;
    }

    .st-key-head [data-testid="stColumn"] {
        min-width: fit-content;
    }

    .st-key-stages [data-testid="stColumn"]:after {
        display: none;
    }

    [data-testid="stFileUploaderDropzone"]:before {
        display: none;
    }
}

</style>
""")


# =====================================================
# 4. GRAFİK RENKLERİ VE GEÇMİŞ
# =====================================================

MAVI = "#159CD1"
MINT = "#27C69C"

gecmis = st.session_state.setdefault(
    "gecmis",
    []
)


# =====================================================
# 5. OCR GÜVEN SKORU HESAPLAMA
# =====================================================

def guven(img):

    try:

        data = pytesseract.image_to_data(

            img,

            lang="tur+eng",

            timeout=30,

            output_type=pytesseract.Output.DICT
        )

        puanlar = []

        for puan, kelime in zip(
            data["conf"],
            data["text"]
        ):

            if kelime.strip() and 0 <= float(puan) <= 100:

                puanlar.append(
                    float(puan)
                )

        if puanlar:

            return round(
                float(np.mean(puanlar)),
                1
            )

        return None

    except (RuntimeError, OSError, ValueError):

        return None


# =====================================================
# 6. GÖRÜNTÜ ÖNİZLEME
# =====================================================

def onizleme(img):

    resim = Image.fromarray(img)

    resim.thumbnail((650, 480))

    return resim


# =====================================================
# 7. FOTOĞRAF ANALİZİ
# =====================================================

def analiz(raw):

    from src.analyze import analyze_image

    # Fotoğrafı aç
    with Image.open(BytesIO(raw)) as resim:

        if resim.format not in ("JPEG", "PNG"):

            raise ValueError(
                "JPG veya PNG dosyası yükleyin."
            )

        if resim.width * resim.height > 20_000_000:

            raise ValueError(
                "En fazla 20 MP fotoğraf yükleyin."
            )

        rgb = ImageOps.exif_transpose(
            resim
        ).convert("RGB")

    # Geçici dosya oluştur
    with TemporaryDirectory() as klasor:

        yol = Path(klasor) / "kutu.png"

        rgb.save(yol)

        # Backend analiz fonksiyonu
        sonuc = analyze_image(yol)

    if sonuc.get("status") == "error":

        raise ValueError(
            "Görüntü okunamadı."
        )

    # OpenCV formatına dönüştür
    bgr = cv2.cvtColor(
        np.asarray(rgb),
        cv2.COLOR_RGB2BGR
    )

    # 1. Gri tonlama
    gri = cv2.cvtColor(
        bgr,
        cv2.COLOR_BGR2GRAY
    )

    # 2. CLAHE ile kontrast iyileştirme
    clahe_nesnesi = cv2.createCLAHE(

        clipLimit=2.0,

        tileGridSize=(8, 8)
    )

    clahe = clahe_nesnesi.apply(gri)

    # 3. Mevcut backend'in işlediği son görüntü
    son = preprocess_image(bgr)

    # İlaç adını al
    ad = str(
        sonuc.get("drug_name") or ""
    ).strip()

    # İşlenmiş görüntüden okunan metin
    metin = sonuc.get(
        "processed_ocr_text"
    ) or ""

    # İlaç adının tam eşleşme kontrolü
    tam_eslesme = ad and re.search(

        r"(?<!\w)"
        + re.escape(ad)
        + r"(?!\w)",

        metin,

        re.IGNORECASE
    )

    uygun = bool(

        sonuc["status"] == "matched"

        and tam_eslesme
    )

    # Eşleşme durumunu belirle
    if sonuc["status"] not in (
        "matched",
        "uncertain"
    ) or not ad:

        ad = "Bulunamadı"

        durum = "Eşleşme yok"

    elif uygun:

        durum = "Olası eşleşme"

    else:

        durum = "Doğrulama gerekli"

    # Görüntü işleme aşamaları
    asamalar = {

        "Orijinal": np.asarray(rgb),

        "Gri tonlama": gri,

        "CLAHE": clahe,

        "Bilateral filtre": son
    }

    # Backend ile görüntü işleme uyumluluğu
    beklenen = cv2.bilateralFilter(

        clahe,

        7,

        50,

        50
    )

    if not np.array_equal(son, beklenen):

        asamalar = {

            "Orijinal": np.asarray(rgb),

            "Gri tonlama": gri,

            "İşlenmiş": son
        }

    # Ana fotoğrafı hazırla
    rgb = rgb.copy()

    rgb.thumbnail((1150, 950))

    # Histogram hesapla
    histogramlar = [

        np.bincount(

            img.ravel(),

            minlength=256

        ).tolist()

        for img in (gri, son)
    ]

    # Kontrast ve Laplacian varyansı
    olcumler = [

        (
            img.std(),

            cv2.Laplacian(
                img,
                cv2.CV_64F
            ).var()
        )

        for img in (gri, son)
    ]

    # Sonuçları döndür
    return {

        "sonuc": sonuc,

        "ad": ad,

        "durum": durum,

        "uygun": uygun,

        "foto": rgb,

        "adimlar": {

            isim: onizleme(goruntu)

            for isim, goruntu in asamalar.items()
        },

        "guven": [

            guven(bgr),

            guven(son)
        ],

        "hist": histogramlar,

        "olcum": olcumler
    }


# =====================================================
# 8. PLOTLY GRAFİK AYARLARI
# =====================================================

def grafik(kolon, fig, yukseklik):

    if yukseklik == 108:

        kenar = dict(
            l=6,
            r=9,
            t=6,
            b=4
        )

    else:

        kenar = dict(
            l=46,
            r=15,
            t=7,
            b=22
        )

    fig.update_layout(

        height=yukseklik,

        margin=kenar,

        paper_bgcolor="white",

        plot_bgcolor="white",

        font=dict(
            color="#203750",
            size=11
        ),

        hovermode="closest"
    )

    kolon.plotly_chart(

        fig,

        width="stretch",

        theme=None,

        config={
            "displayModeBar": False
        }
    )


# =====================================================
# 9. ANALİZ SONUÇLARINI EKRANA YAZDIRMA
# =====================================================

def goster(data):

    sonuc = data["sonuc"]

    skor = min(

        100,

        max(
            0,
            float(sonuc.get("score") or 0)
        )
    )

    sol, orta, sag = st.columns(

        [1.52, 0.94, 1.13]
    )

    # -------------------------------------------------
    # SOL TARAF - İLAÇ FOTOĞRAFI
    # -------------------------------------------------

    with sol.container(key="photo"):

        st.image(

            data["foto"],

            width="stretch"
        )

    # -------------------------------------------------
    # ORTA TARAF - İLAÇ ADI
    # -------------------------------------------------

    with orta.container(key="namebox"):

        st.write(

            "Olası ilaç adı  \n**"

            + data["ad"]

            + "**"
        )

    # Etken madde
    if data["uygun"]:

        madde = str(

            sonuc.get("active_ingredient")

            or "Bilgi bulunamadı"
        )

    else:

        madde = "Doğrulanamadı"

    with orta.container(key="activebox"):

        st.write(

            "Etken madde  \n**"

            + madde

            + "**"
        )

    # -------------------------------------------------
    # SAĞ TARAF - YARIM DAİRE EŞLEŞME SKORU
    # -------------------------------------------------

    with sag.container(key="meter"):

        st.write("**Eşleşme skoru**")

        adimlar = []

        # Parçalı gösterge oluştur
        for i in range(30):

            if i + 0.5 <= skor * 0.30:

                renk = (
                    f"rgb("
                    f"{15 + i * 4},"
                    f"{193 + 2 * i},"
                    f"{225 - i})"
                )

            else:

                renk = "#E5F1F5"

            adimlar.append(

                dict(

                    range=[

                        100 * i / 30,

                        100 * (i + 0.90) / 30
                    ],

                    color=renk,

                    thickness=0.93
                )
            )

        fig = go.Figure(

            go.Indicator(

                mode="gauge+number",

                value=skor,

                number=dict(

                    font=dict(

                        size=34,

                        color="#111B33"
                    )
                ),

                gauge=dict(

                    axis=dict(

                        visible=False,

                        range=[0, 100]
                    ),

                    bgcolor="white",

                    borderwidth=0,

                    bar=dict(
                        thickness=0
                    ),

                    steps=adimlar
                )
            )
        )

        grafik(st, fig, 108)

        st.caption(

            data["durum"]

            + " · 100 üzerinden"
        )

        # -------------------------------------------------
    # İLAÇ BİLGİ KARTI
    # -------------------------------------------------

    with st.container(key="bilgi"):

        if data["uygun"]:

            st.markdown("**Ne için kullanılır?**")
            st.write(str(sonuc.get("usage_area") or "Bilgi bulunamadı."))

            uyarilar = sonuc.get("warnings") or []

            if isinstance(uyarilar, str):
                uyarilar = [uyarilar]

            for uyari in uyarilar:
                st.warning(str(uyari))

        else:

            st.warning(
                "İlaç güvenle doğrulanamadı. Lütfen kutuyu kontrol edin "
                "veya eczacınıza danışın."
            )


    # =================================================
    # 10. GÖRÜNTÜ İYİLEŞTİRME AŞAMALARI
    # =================================================

    with st.container(key="stages"):

        st.write(
            ":material/layers: "
            "**Görüntü iyileştirme aşamaları**"
        )

        kolonlar = st.columns(

            len(data["adimlar"])
        )

        for kolon, (isim, resim) in zip(

            kolonlar,

            data["adimlar"].items()
        ):

            kolon.image(

                resim,

                caption=isim,

                width="stretch"
            )

    # =================================================
    # 11. ALT GRAFİKLER
    # =================================================

    grafik_sol, grafik_sag = st.columns(2)

    # -------------------------------------------------
    # PİKSEL YOĞUNLUĞU HİSTOGRAMI
    # -------------------------------------------------

    with grafik_sol.container(key="hist"):

        st.write(
            ":material/bar_chart: "
            "**Piksel yoğunluğu**"
        )

        histogram = go.Figure()

        for isim, renk, degerler in zip(

            ["Önce", "Sonra"],

            [MAVI, MINT],

            data["hist"]
        ):

            histogram.add_scatter(

                y=degerler,

                name=isim,

                mode="lines",

                fill="tozeroy",

                line=dict(

                    color=renk,

                    width=1.6
                )
            )

        histogram.update_layout(

            legend=dict(

                orientation="h",

                y=1.02,

                x=0.18
            )
        )

        histogram.update_xaxes(

            range=[0, 255],

            tickvals=[
                0,
                64,
                128,
                192,
                255
            ],

            gridcolor="#EDF2F8"
        )

        histogram.update_yaxes(

            rangemode="tozero",

            gridcolor="#E8EEF6"
        )

        grafik(

            st,

            histogram,

            119
        )

        st.caption(
            "Gri değeri (0–255) · Piksel sayısı"
        )

    # -------------------------------------------------
    # OCR GÜVEN SKORU GRAFİĞİ
    # -------------------------------------------------

    with grafik_sag.container(key="conf"):

        st.write(
            ":material/document_scanner: "
            "**OCR güven skoru**"
        )

        cubuk = go.Figure()

        # Grafik arka planı
        cubuk.add_bar(

            x=[100, 100],

            y=["Önce", "Sonra"],

            orientation="h",

            marker_color="#EAF0F8",

            width=0.45,

            hoverinfo="skip"
        )

        # Gerçek OCR değerleri
        cubuk.add_bar(

            x=data["guven"],

            y=["Önce", "Sonra"],

            orientation="h",

            marker_color=[

                "#49C7EB",

                "#54DCB0"
            ],

            width=0.45
        )

        cubuk.update_layout(

            barmode="overlay",

            showlegend=False,

            barcornerradius=6
        )

        cubuk.update_xaxes(

            range=[0, 100],

            dtick=20,

            gridcolor="#EDF2F8"
        )

        cubuk.update_yaxes(

            autorange="reversed"
        )

        grafik(

            st,

            cubuk,

            119
        )

        once = data["guven"][0]

        sonra = data["guven"][1]

        once_yazi = (

            str(once)

            if once is not None

            else "Ölçülemedi"
        )

        sonra_yazi = (

            str(sonra)

            if sonra is not None

            else "Ölçülemedi"
        )

        st.caption(

            f"Önce {once_yazi} · "

            f"Sonra {sonra_yazi}"
        )

    st.caption(

        "Eşleşme skoru metin benzerliğini gösterir. "

        "Bu akademik prototipi ilaç kullanım "

        "kararı için kullanmayın."
    )

    # =================================================
    # 12. DETAYLI ANALİZ SONUÇLARI
    # =================================================

    with st.expander(

        "OCR metinleri, kontrast ve netlik",

        expanded=False
    ):

        col1, col2 = st.columns(2)

        with col1:

            st.write("**Orijinal görüntü**")

            st.text(

                sonuc.get("original_ocr_text")

                or "Metin okunamadı."
            )

            st.metric(

                "Kontrast",

                f"{data['olcum'][0][0]:.2f}"
            )

            st.metric(

                "Laplacian varyansı",

                f"{data['olcum'][0][1]:.2f}"
            )

        with col2:

            st.write("**İyileştirilmiş görüntü**")

            st.text(

                sonuc.get("processed_ocr_text")

                or "Metin okunamadı."
            )

            st.metric(

                "Kontrast",

                f"{data['olcum'][1][0]:.2f}"
            )

            st.metric(

                "Laplacian varyansı",

                f"{data['olcum'][1][1]:.2f}"
            )

        


# =====================================================
# 13. FOTOĞRAF YÜKLEME SIFIRLAMA
# =====================================================

def yukleme_sifirla():

    st.session_state["ornek"] = None

    st.session_state.pop(
        "son_tarama",
        None
    )


# =====================================================
# 14. ÖRNEK FOTOĞRAF SEÇİMİ
# =====================================================

def ornek_sec(yol):

    st.session_state["ornek"] = yol

    st.session_state["sayac"] += 1


st.session_state.setdefault(
    "sayac",
    0
)


# =====================================================
# 15. ÜST MENÜ
# =====================================================

with st.container(key="head"):

    baslik, tarama, menu, ornek = st.columns(

        [4, 1.2, 1.4, 1.85],

        vertical_alignment="center"
    )

    baslik.write(
        "**Akıllı İlaç Tarama**"
    )

    tarama.button(

        "Tarama",

        type="primary",

        on_click=ornek_sec,

        args=(None,),

        help="Yeni tarama"
    )

    # Örnek veriler menüsü
    with ornek.popover("Örnek veriler"):

        resimler = sorted(

            p

            for p in (ROOT / "data/raw").glob("*")

            if p.suffix.lower() in (
                ".jpg",
                ".jpeg",
                ".png"
            )

            and p.is_file()
        )

        if not resimler:

            st.info(

                "Örnek kutu fotoğraflarını "

                "data/raw klasörüne ekleyebilirsin."
            )

        for p in resimler:

            st.button(

                p.name,

                key=str(p),

                on_click=ornek_sec,

                args=(p,)
            )


# =====================================================
# 16. FOTOĞRAF YÜKLEME ALANI
# =====================================================

dosya = st.file_uploader(

    "Fotoğraf seç · JPG veya PNG · 5 MB",

    type=[
        "jpg",
        "jpeg",
        "png"
    ],

    max_upload_size=5,

    label_visibility="collapsed",

    key=f"kutu{st.session_state.sayac}",

    on_change=yukleme_sifirla
)


# =====================================================
# 17. OTOMATİK FOTOĞRAF ANALİZİ
# =====================================================

secim = st.session_state.get("ornek")

if dosya is None and not secim:

    st.session_state.pop(
        "son_tarama",
        None
    )

    with st.container(key="ready"):

        st.subheader(
            "İlaç kutusunun ön yüzünü yükle"
        )

        st.caption(
            "JPG veya PNG · En fazla 5 MB"
        )

        st.write(

            "Fotoğraf yüklendiğinde kutu üzerindeki "

            "metin okunur ve katalogla karşılaştırılır."
        )

else:

    try:

        # Örnek fotoğraf seçilmişse
        if dosya is None:

            if secim.stat().st_size > 5 * 1024 * 1024:

                raise ValueError(
                    "En fazla 5 MB fotoğraf seç."
                )

            raw = secim.read_bytes()

        # Kullanıcı fotoğraf yüklemişse
        else:

            raw = dosya.getvalue()

        # Aynı fotoğrafı tekrar analiz etme
        if st.session_state.get(
            "son_tarama",
            (None,)
        )[0] != raw:

            with st.spinner(

                "Görüntü analiz ediliyor..."
            ):

                veri = analiz(raw)

            st.session_state.son_tarama = (

                raw,

                veri
            )

            # Geçmişe ekle
            gecmis.insert(

                0,

                veri["ad"]

                + " · "

                + veri["durum"]
            )

            # Son 20 işlemi sakla
            del gecmis[20:]

        # Sonuçları ekrana getir
        with st.container():

            goster(

                st.session_state.son_tarama[1]
            )

    except Exception as hata:

        st.error(

            f"Analiz tamamlanamadı. {hata}"
        )


# =====================================================
# 18. GEÇMİŞ MENÜSÜ
# =====================================================

with menu.popover("Geçmiş"):

    st.write(
        "**Bu oturumdaki son 20 tarama**"
    )

    if gecmis:

        for kayit in gecmis:

            st.text(kayit)

    else:

        st.info(
            "Henüz tarama yok."
        )

    # SQLite veritabanı bağlantısı
    try:

        create_table()

        with st.expander(
            "SQLite işlem kayıtları"
        ):

            kayitlar = get_logs()

            if kayitlar:

                for no, mesaj, tarih in kayitlar:

                    st.text(
                        f"{tarih} · {mesaj}"
                    )

                    if st.button(

                        "Sil",

                        key=f"sil_{no}"
                    ):

                        delete_log(no)

                        st.rerun()

            else:

                st.info(
                    "Henüz kayıt bulunmuyor."
                )

    except Exception as hata:

        st.warning(

            f"Kayıtlar açılamadı. {hata}"
        )