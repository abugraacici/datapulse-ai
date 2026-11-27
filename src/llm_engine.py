import os
import re
from pathlib import Path
import requests
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from profiler import generate_data_profile
from knowledge_base import retrieve_relevant_rules

BASE_DIR = Path(__file__).resolve().parent.parent
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5-coder:3b"


def extract_python_code(text: str) -> str:
    match = re.search(r"```(?:python)?\s*(.*?)```", text, re.DOTALL)
    code = match.group(1).strip() if match else text.strip()
    code = re.sub(r"^.*pd\.read_csv\(.*\).*$", "", code, flags=re.MULTILINE)
    return code.strip()


def is_safe_code(code: str) -> bool:
    forbidden = [r"\bimport\s+os\b", r"\bimport\s+sys\b", r"\bsubprocess\b", r"\beval\(", r"\bexec\(", r"\bopen\(", r"\bshutil\b"]
    return not any(re.search(pattern, code) for pattern in forbidden)


def ask_ollama(prompt: str) -> str:
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.1}
    }
    response = requests.post(OLLAMA_URL, json=payload, timeout=120)
    response.raise_for_status()
    return response.json().get("response", "")


def run_analysis_agent(
    df: pd.DataFrame,
    question: str,
    file_name: str = "dataset.csv",
    custom_rules: list = None,
    max_retries: int = 3
) -> dict:
    schema_profile = generate_data_profile(df, file_name)
    business_rules = retrieve_relevant_rules(question, custom_rules)
    chart_path = str(BASE_DIR / "outputs" / "chart.png")

    if os.path.exists(chart_path):
        os.remove(chart_path)

    system_prompt = f"""Sen kıdemli bir Python Veri Analistisin. Elinde `df` adında hazır bir Pandas DataFrame var.
Aşağıdaki veri profilini ve şirket iş kurallarını kullanarak kullanıcının sorusunu çözen Python/Pandas kodunu yaz.

{schema_profile}

{business_rules}

KURALLAR:
1. Sadece çalıştırılabilir Python kodu ver, açıklama yazma.
2. `df` zaten yüklü, tekrar `pd.read_csv` kullanma.
3. Önce veriyi temizle (`df = df[df['adet'] > 0].dropna()`), yukarıdaki ŞİRKET İŞ KURALLARI formüllerine birebir uy ve sorunun cevabını mutlaka `result` değişkenine ata.
4. Ardından `plt` (matplotlib.pyplot) ile uygun bir grafik çiz, `plt.savefig('{chart_path}', bbox_inches='tight')` ile kaydet ve `plt.close()` çağır.
"""

    current_prompt = f"{system_prompt}\nKULLANICI SORUSU: {question}\n```python\n"
    code = ""
    last_error = ""

    for attempt in range(1, max_retries + 1):
        raw_response = ask_ollama(current_prompt)
        code = extract_python_code(raw_response)

        if not is_safe_code(code):
            return {"success": False, "error": "Güvenlik ihlali: Yasaklı komut tespit edildi.", "code": code}

        local_env = {"df": df.copy(), "pd": pd, "np": np, "plt": plt}
        try:
            exec(code, {}, local_env)
            result = local_env.get("result", "Kod çalıştı ancak 'result' değişkeni atanmadı.")
            has_chart = os.path.exists(chart_path)
            return {
                "success": True,
                "result": result,
                "code": code,
                "attempts": attempt,
                "chart_path": chart_path if has_chart else None,
                "applied_rules": business_rules
            }

        except Exception as e:
            last_error = f"{type(e).__name__}: {str(e)}"
            current_prompt = (
                f"{system_prompt}\nKULLANICI SORUSU: {question}\n"
                f"Önceki denemede şu kodu yazdın:\n```python\n{code}\n```\n"
                f"Ancak şu Python hatası oluştu: {last_error}\n"
                f"Lütfen hatayı düzeltip çalışan kodu tekrar yaz:\n```python\n"
            )

    return {"success": False, "error": f"Maksimum deneme sayısına ulaşıldı. Son hata: {last_error}", "code": code}


if __name__ == "__main__":
    csv_path = BASE_DIR / "data" / "sirket_satislari.csv"
    test_df = pd.read_csv(csv_path)
    soru = "Şehirlere göre toplam net kârı hesapla, büyükten küçüğe sırala ve sütun grafiğini çiz."
    cikti = run_analysis_agent(test_df, soru, "sirket_satislari.csv")

    print(f"Durum: {cikti['success']} (Deneme: {cikti.get('attempts', '-')})")
    print("\n--- UYGULANAN KURALLAR ---")
    print(cikti.get("applied_rules"))
    print("\n--- ÜRETİLEN PANDAS KODU ---")
    print(cikti.get("code"))

    if cikti["success"]:
        print("\n--- ANALİZ SONUCU ---")
        print(cikti["result"])
        print("\n--- GRAFİK DURUMU ---")
        print("Grafik oluşturuldu:", cikti.get("chart_path"))
    else:
        print("\n--- HATA DETAYI ---")
        print(cikti.get("error"))