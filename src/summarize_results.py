import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv("results/preprocessed_ocr.csv", encoding="utf-8-sig")
cols = ["baseline_score", "preprocessed_score"]

summary = df.groupby("condition")[cols].mean().round(1)
print(summary)
print("\nGenel ortalama:")
print(df[cols].mean().round(1))
print("\nBasarili (skor >= 80):")
print((df[cols] >= 80).sum())

summary.columns = ["Önce", "Sonra"]
summary.plot(kind="bar", rot=0)
plt.ylabel("Ortalama benzerlik skoru")
plt.xlabel("Çekim koşulu")
plt.title("Ön işlemenin OCR sonucuna etkisi")
plt.tight_layout()
plt.savefig("results/once_sonra.png", dpi=200)