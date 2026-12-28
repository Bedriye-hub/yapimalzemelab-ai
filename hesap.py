"""Tüm hesaplar burada yapılır; yapay zeka hesap yapmaz."""
from statistics import mean, stdev

def sayilar(metin):
    return [float(x) for x in str(metin).split()] if str(metin) != "nan" else []

def ozetle(df):
    sonuc = []
    for _, s in df.iterrows():
        satir = {"seri": s["seri"], "deney": s["deney"]}
        for durum in ("once", "sonra"):
            d = sayilar(s[durum])
            if d:
                satir[f"{durum}_ort"] = round(mean(d), 2)
                satir[f"{durum}_n"] = len(d)
                if len(d) > 1:
                    satir[f"{durum}_std"] = round(stdev(d), 2)
        if "once_ort" in satir and "sonra_ort" in satir:
            satir["degisim_yuzde"] = round((satir["sonra_ort"] - satir["once_ort"]) / satir["once_ort"] * 100, 2)
        sonuc.append(satir)
    return sonuc
