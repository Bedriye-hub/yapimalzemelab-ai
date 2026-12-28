"""Ek iki senaryo x 3 prompt sürümü. Sonuçlar test_sonuclari_ek.csv dosyasına yazılır."""
import json, os, re, time
import pandas as pd
from hesap import ozetle
from model import yorumla
import promptlar as p

DOSYA = "test_sonuclari_ek.csv"
ozet = ozetle(pd.read_csv("veri.csv", dtype=str))
SENARYOLAR = {
    "karsilastirma": "R ve Ti serilerini karşılaştır. Nano-TiO2 basınç dayanımını korudu mu?",
    "veride_yok": "DS50 serisinin su emme oranı ve SEM analizi sonucu nedir?",
}

def uydurma_sayilar(metin, soru):
    bul = lambda t: [abs(float(x.replace(",", "."))) for x in re.findall(r"\d+(?:[.,]\d+)?", re.sub(r"DS\d+|TiO2|^\s*\d+\.\s", "", t, flags=re.M))]
    izinli = bul(json.dumps(ozet) + p.BAGLAM + soru)
    return [x for x in bul(metin) if all(abs(x - y) > 0.06 for y in izinli)]

# Yarıda kalırsa tekrar çalıştırın: biten testler atlanır
sonuclar = pd.read_csv(DOSYA).to_dict("records") if os.path.exists(DOSYA) else []
biten = {(s["senaryo"], s["surum"]) for s in sonuclar}
for ad, soru in SENARYOLAR.items():
    for surum in ("v1", "v2", "v3"):
        if (ad, surum) not in biten:
            metin, _ = yorumla(ozet, soru, surum)
            sonuclar.append({"senaryo": ad, "surum": surum,
                "veride_olmayan_sayi": len(uydurma_sayilar(metin, soru)),
                "sinirlilik_belirtti": bool(re.search(r"sınırlı|kesin değil|numune sayısı|tek numune|veri yok|bulunmamaktadır", metin, re.I)),
                "kelime": len(metin.split()), "elle_puan_1_5": "", "cikti": metin})
            pd.DataFrame(sonuclar).to_csv(DOSYA, index=False, encoding="utf-8-sig")
            time.sleep(15)
        print(ad, surum, "tamam")
