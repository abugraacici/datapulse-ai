# 📊 DataPulse AI — Yerel Otonom Veri Analisti & RAG Tabanlı BI Ajanı

**DataPulse AI**, şirket verilerini harici bulut API'lerine göndermeden (%100 yerel ve gizlilik odaklı), doğal dil sorularını çalıştırılabilir **Python/Pandas** koduna ve **Matplotlib** grafiklerine dönüştüren otonom bir veri analitiği ajanıdır.

---

## 🏗️ Sistem Mimarisi

```text
[Kullanıcı Doğal Dil Sorusu] + [CSV Veri Seti]
                     │
        ┌────────────┴────────────┐
        ▼                         ▼
[1. Şema Röntgeni]      [2. RAG İş Kuralları Motoru]
 (src/profiler.py)       (src/knowledge_base.py)
   • Sütun tipleri         • Şirket KPI formülleri
   • Min/Max/Ort           • İade/hatalı veri filtreleri
   • Örnek satırlar        • Canlı kural ekleme
        └────────────┬────────────┘
                     ▼
        [3. Yerel LLM Kod Üretici]
        (Ollama: qwen2.5-coder:3b)
                     │
                     ▼
     [4. Guardrails & İzole Sandbox]
        (src/llm_engine.py)
   • Regex Guard (pd.read_csv engelleme)
   • Yasaklı sistem modülü kontrolü (os, sys, subprocess)
   • Self-Correction Döngüsü (Hata yakalama & otomatik onarım)
                     │
                     ▼
     [5. Streamlit İnteraktif Arayüz]
               (app.py)
   • Canlı DataFrame tablosu & Grafik çıktısı
   • Uygulanan RAG kuralları & üretilen kod denetimi
```

---

## ✨ Öne Çıkan Mühendislik Özellikleri

* **%100 Yerel ve Veri Gizliliği Odaklı (Air-Gapped Ready):** Hassas finansal ve operasyonel CSV verileri dış sunuculara gönderilmez; çıkarım (inference) tamamen yerel Ollama servisi üzerinden `qwen2.5-coder:3b` ile yapılır.
* **Domain-Specific RAG (İş Kuralları Bilgi Tabanı):** LLM'lerin şirket içi özel KPI tanımlarını (ör. *Net Kâr*, *VIP Müşteri Eşiği*, *Bölge Gruplamaları*) halüsinasyonla uydurmasını engellemek için anahtar kelime ve skor tabanlı geri çağırma (`retrieve_relevant_rules`) katmanı entegre edilmiştir.
* **Otonom Hata Düzeltme (Self-Correction Loop):** Üretilen Pandas kodu izole bir `exec()` ortamında çalıştırılır. Olası bir `KeyError`, `TypeError` veya `SyntaxError` durumunda hata izi (traceback) yakalanarak modele geri beslenir ve kod maksimum 3 denemede otonom olarak onarılır.
* **Güvenlik Katmanı (Sandbox & Post-Processing Guardrails):** Zararlı sistem çağrıları (`os`, `sys`, `subprocess`, `eval`, `shutil`) düzenli ifadelerle (Regex) engellenir ve modelin dosya yolu uydurarak `pd.read_csv()` çağırması otomatik temizlenir.

---

## 🚀 Kurulum ve Çalıştırma

### 1. Gereksinimler
* Python 3.10+
* [Ollama](https://ollama.com/) yerel servisi

### 2. Yerel Modeli İndirin
```bash
ollama pull qwen2.5-coder:3b
```

### 3. Projeyi Klonlayın ve Bağımlılıkları Kurun
```bash
git clone https://github.com/kullanici-adin/datapulse-ai.git
cd datapulse-ai
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Web Arayüzünü Başlatın
```bash
streamlit run app.py
```

---

## 📂 Proje Dizin Yapısı

```text
datapulse-ai/
├── app.py                   # Streamlit web arayüzü ve canlı kural yönetim paneli
├── data/
│   └── sirket_satislari.csv # Örnek test veri seti
├── outputs/                # Dinamik üretilen grafik çıktıları (chart.png)
├── src/
│   ├── profiler.py         # Kompakt veri şeması ve istatistik çıkarıcı
│   ├── knowledge_base.py   # Şirket KPI & iş kuralları RAG modülü
│   └── llm_engine.py       # Ollama istemcisi, güvenlik katmanı ve Self-Correction döngüsü
├── requirements.txt
└── README.md
```