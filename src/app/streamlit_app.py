
import streamlit as st

st.set_page_config(
    page_title="Akıllı İlaç Tarama Sistemi",
    page_icon="🔎",
    layout="wide"
)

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
    ["Ana Sayfa", "Proje Hakkında"]
)

st.sidebar.divider()
st.sidebar.caption("Akademik Proje | 2026")

# Ana Sayfa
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

    st.info(
        "Bu uygulama akademik amaçlı bir prototiptir. "
        "Tıbbi karar veya ilaç kullanım önerisi sunmaz."
    )

# Proje Hakkında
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
    - OpenCV
    - NumPy
    - Pandas
    - Matplotlib
    """)

    st.warning(
        "Uygulama akademik prototip niteliğindedir; "
        "tıbbi karar vermek için kullanılmamalıdır."
    )
