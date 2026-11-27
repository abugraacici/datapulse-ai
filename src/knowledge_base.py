import re
from typing import List, Dict

DEFAULT_RULES: List[Dict[str, str]] = [
    {
        "baslik": "Brüt Ciro Formülü",
        "anahtarlar": "ciro satış gelir tutar hasılat",
        "kural": "Ciro her zaman geçerli siparişler için (adet * birim_fiyat) formülüyle hesaplanır."
    },
    {
        "baslik": "Net Kâr Formülü",
        "anahtarlar": "net kar kâr kazanç marj maliyet",
        "kural": "Net Kâr = (adet * birim_fiyat * 0.72) - 45. (%28 ürün maliyeti ve sipariş başına 45 TL sabit lojistik gideri düşülür.)"
    },
    {
        "baslik": "İade ve Hatalı Kayıt Filtresi",
        "anahtarlar": "iade iptal hatalı negatif geçersiz temiz",
        "kural": "adet <= 0 olan kayıtlar hatalı/iade kabul edilir. İade oranı sorulmadığı sürece analizlerde adet > 0 filtresi uygulanmalıdır."
    },
    {
        "baslik": "VIP Sipariş Tanımı",
        "anahtarlar": "vip büyük yüksek değerli premium",
        "kural": "Toplam tutarı (adet * birim_fiyat) 5.000 TL ve üzerinde olan siparişler 'VIP Sipariş' olarak sınıflandırılır."
    },
    {
        "baslik": "Bölgesel Gruplama",
        "anahtarlar": "bölge marmara ege iç anadolu",
        "kural": "İstanbul ve Bursa 'Marmara', İzmir 'Ege', Ankara 'İç Anadolu' bölgesine dahildir."
    }
]


def retrieve_relevant_rules(question: str, custom_rules: List[Dict[str, str]] = None, top_k: int = 3) -> str:
    """Kullanıcı sorusuyla en alakalı şirket kurallarını skorlayıp döndürür."""
    all_rules = DEFAULT_RULES + (custom_rules or [])
    q_tokens = set(re.findall(r"\w+", question.lower()))

    scored_rules = []
    for item in all_rules:
        rule_tokens = set(re.findall(r"\w+", f"{item['baslik']} {item['anahtarlar']} {item['kural']}".lower()))
        overlap = len(q_tokens.intersection(rule_tokens))
        score = overlap + (1 if "Filtresi" in item["baslik"] else 0)
        if score > 0:
            scored_rules.append((score, item))

    scored_rules.sort(key=lambda x: x[0], reverse=True)
    selected = [r[1] for r in scored_rules[:top_k]]

    if not selected:
        return "Özel iş kuralı eşleşmedi; standart veri analizi kurallarını uygula."

    formatted = ["### ŞİRKET İŞ KURALLARI & KPI TANIMLARI (ZORUNLU UYGULA):"]
    for idx, r in enumerate(selected, 1):
        formatted.append(f"{idx}. **{r['baslik']}**: {r['kural']}")

    return "\n".join(formatted)