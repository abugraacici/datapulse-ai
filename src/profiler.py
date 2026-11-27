import pandas as pd

def generate_data_profile(df: pd.DataFrame, file_name: str = "dataset.csv") -> str:
    """
    Verilen Pandas DataFrame'in şemasını, istatistiklerini ve örnek değerlerini
    yerel LLM'in (Qwen 2.5) anlayacağı kompakt ve net bir metin kartına dönüştürür.
    """
    profile_lines = [
        f"DOSYA ADI: {file_name}",
        f"TOPLAM SATIR: {len(df)} | TOPLAM SÜTUN: {len(df.columns)}",
        "SÜTUN DETAYLARI:"
    ]

    for col in df.columns:
        dtype = str(df[col].dtype)
        null_count = int(df[col].isna().sum())
        
        # Sayısal sütunlar için özet istatistikler
        if pd.api.types.is_numeric_dtype(df[col]):
            min_val = df[col].min()
            max_val = df[col].max()
            mean_val = round(float(df[col].mean()), 2) if not df[col].isna().all() else "NaN"
            info = f"- {col} (Tip: {dtype}, Eksik: {null_count}) -> Min: {min_val}, Max: {max_val}, Ort: {mean_val}"
        
        # Metin/Kategorik sütunlar için örnek benzersiz değerler
        else:
            unique_vals = df[col].dropna().unique()[:5].tolist()
            total_unique = df[col].nunique()
            info = f"- {col} (Tip: {dtype}, Eksik: {null_count}, Benzersiz: {total_unique}) -> Örnekler: {unique_vals}"
            
        profile_lines.append(info)

    profile_lines.append("\nİLK 3 ÖRNEK SATIR:")
    profile_lines.append(df.head(3).to_string(index=False))

    return "\n".join(profile_lines)


# Doğrudan dosyayı çalıştırarak test edelim
if __name__ == "__main__":
    sample_df = pd.read_csv("data/sirket_satislari.csv")
    print(generate_data_profile(sample_df, "sirket_satislari.csv"))