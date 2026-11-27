import sys
from pathlib import Path
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR / "src"))

from profiler import generate_data_profile
from llm_engine import run_analysis_agent
from knowledge_base import DEFAULT_RULES

st.set_page_config(
    page_title="DataPulse AI | Yerel Otonom Veri Analisti",
    page_icon="📊",
    layout="wide"
)

st.title("📊 DataPulse AI — Yerel Otonom Veri Analisti")
st.caption("Verileriniz bilgisayarınızdan dışarı çıkmadan Qwen 2.5, RAG İş Kuralları & Pandas ile analiz edilir.")

if "custom_rules" not in st.session_state:
    st.session_state.custom_rules = []

with st.sidebar:
    st.header("1. Veri Kaynağı")
    uploaded_file = st.file_uploader("Bir CSV dosyası yükleyin", type=["csv"])
    use_sample = st.checkbox("Örnek şirket satış verisini kullan", value=True)

    df = None
    file_name = "dataset.csv"

    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        file_name = uploaded_file.name
        st.success(f"Yüklendi: {file_name} ({len(df)} satır)")
    elif use_sample:
        sample_path = BASE_DIR / "data" / "sirket_satislari.csv"
        if sample_path.exists():
            df = pd.read_csv(sample_path)
            file_name = "sirket_satislari.csv"
            st.info(f"Örnek veri aktif ({len(df)} satır)")

    if df is not None:
        with st.expander("🔍 Veri Röntgeni (Şema Kartı)"):
            st.text(generate_data_profile(df, file_name))

    st.divider()
    st.header("2. Şirket İş Kuralları (RAG)")
    with st.expander("📚 Aktif KPI & İş Kuralları"):
        for r in DEFAULT_RULES + st.session_state.custom_rules:
            st.markdown(f"**• {r['baslik']}:** {r['kural']}")

    with st.expander("➕ Yeni İş Kuralı Öğret"):
        new_title = st.text_input("Kural Başlığı", placeholder="Örn: KDV Dahil Tutar")
        new_keys = st.text_input("Anahtar Kelimeler", placeholder="Örn: kdv vergi brüt")
        new_desc = st.text_area("Formül / Kural", placeholder="Örn: KDV dahil tutar = adet * birim_fiyat * 1.20")
        if st.button("Kuralı Hafızaya Ekle") and new_title and new_desc:
            st.session_state.custom_rules.append({
                "baslik": new_title,
                "anahtarlar": new_keys or new_title,
                "kural": new_desc
            })
            st.success("Yeni iş kuralı bilgi tabanına eklendi!")

if df is None:
    st.warning("Başlamak için sol menüden bir CSV dosyası yükleyin veya örnek veriyi seçin.")
else:
    with st.expander("📋 Ham Veri Önizlemesi (İlk 10 Satır)", expanded=False):
        st.dataframe(df.head(10), use_container_width=True)

    st.subheader("3. Verinize Doğal Dille Soru Sorun")

    if "question_input" not in st.session_state:
        st.session_state.question_input = ""

    col1, col2, col3 = st.columns(3)
    if col1.button("Şehirlere göre Net Kâr ve grafik"):
        st.session_state.question_input = "Şehirlere göre toplam net kârı hesapla, büyükten küçüğe sırala ve sütun grafiğini çiz."
    if col2.button("VIP Siparişlerin şehirlere dağılımı"):
        st.session_state.question_input = "VIP siparişleri filtrele ve şehirlere göre VIP sipariş sayılarını göster."
    if col3.button("Bölgelere göre toplam ciro"):
        st.session_state.question_input = "Şehirleri şirket kurallarındaki bölgelere göre grupla ve her bölgenin toplam cirosunu hesapla."

    question = st.text_input(
        "Analiz sorunuzu yazın:",
        key="question_input",
        placeholder="Örn: Şehirlere göre toplam net kârı hesapla ve grafiğini çiz."
    )

    if st.button("🚀 Analizi Çalıştır", type="primary"):
        if not question.strip():
            st.warning("Lütfen önce bir soru yazın veya yukarıdaki örnek butonlardan birine tıklayın.")
        else:
            with st.spinner("Yerel Qwen 2.5 şirket kurallarını okuyor ve analizi çalıştırıyor..."):
                output = run_analysis_agent(df, question, file_name, st.session_state.custom_rules)

            if output["success"]:
                st.success(f"Analiz tamamlandı! (Deneme sayısı: {output['attempts']})")

                with st.expander("🧠 RAG Katmanından Çekilen ve Uygulanan Şirket Kuralları", expanded=True):
                    st.markdown(output.get("applied_rules", ""))

                res_col, chart_col = st.columns([1, 1])

                with res_col:
                    st.markdown("### 📌 Analiz Sonucu")
                    result_data = output["result"]
                    if isinstance(result_data, (pd.DataFrame, pd.Series)):
                        st.dataframe(result_data, use_container_width=True)
                    else:
                        st.write(result_data)

                with chart_col:
                    if output.get("chart_path"):
                        st.markdown("### 📈 Oluşturulan Grafik")
                        st.image(output["chart_path"], use_container_width=True)

                with st.expander("🛠️ Arka Planda Üretilen & Çalıştırılan Python Kodu"):
                    st.code(output["code"], language="python")
            else:
                st.error(f"Analiz başarısız oldu: {output.get('error')}")
                with st.expander("Üretilen Hatalı Kodu Gör"):
                    st.code(output.get("code", ""), language="python")