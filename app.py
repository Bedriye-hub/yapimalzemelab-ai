import os
import altair as alt
import pandas as pd
import streamlit as st
from hesap import ozetle
from model import yorumla

st.set_page_config(page_title="YapıMalzemeLab AI", page_icon="🧱", layout="wide")
st.title("🧱 YapıMalzemeLab AI")
st.write("Deney verilerini hesaplayın, karşılaştırın ve yapay zekâ ile yorumlayın.")

SERILER = {"R": "Tatlı su referans", "Ti": "Tatlı su + nano-TiO2", "RDS": "Deniz suyu referans",
           "DS50": "%50 deniz suyu + nano-TiO2", "DS100": "%100 deniz suyu + nano-TiO2"}
dosya_yukle = st.sidebar.file_uploader("Kendi deney verinizi yükleyin (CSV)", type="csv")
st.sidebar.caption("Sütunlar: seri, deney, once, sonra. Numune değerleri boşlukla ayrılır. "
                   "deney: basinc_MPa, egilme_MPa veya kutle_degisimi_yuzde. "
                   "Yapay zekâ yorumu aynı çalışma düzenindeki (donma-çözülme) veriler için tasarlanmıştır.")
ornek = open("veri.csv", "rb").read()
st.sidebar.download_button("Örnek CSV indir", ornek, "ornek_veri.csv")
try:
    veri = pd.read_csv(dosya_yukle or "veri.csv", dtype=str)
    eksik = {"seri", "deney", "once", "sonra"} - set(veri.columns)
    if eksik:
        raise ValueError(f"eksik sütun: {', '.join(eksik)}")
    ozet = ozetle(veri)
    if not ozet:
        raise ValueError("dosyada veri yok")
except Exception as hata:
    st.error(f"Dosya okunamadı ({hata}). Örnek CSV biçimini kullanın.")
    st.stop()
seriler = list(dict.fromkeys(o["seri"] for o in ozet))
t1, t2, t3, t4 = st.tabs(["Hesaplayıcılar", "Tez sonuçları", "Yapay zekâ yorumu", "Prompt testleri"])

with t1:
    a, b, c = st.columns(3)
    with a:
        st.subheader("Basınç dayanımı")
        f = st.number_input("Maksimum yük (kN)", 0.0, value=50.0)
        g = st.number_input("Genişlik (mm)", 0.1, value=40.0)
        h = st.number_input("Yükseklik (mm)", 0.1, value=40.0)
        st.metric("Sonuç", f"{f * 1000 / (g * h):.2f} MPa")
    with b:
        st.subheader("Eğilme dayanımı")
        fe = st.number_input("Kırılma yükü (kN)", 0.0, value=2.63)
        L = st.number_input("Mesnet açıklığı (mm)", 0.1, value=100.0)
        ge = st.number_input("Kesit genişliği (mm)", 0.1, value=40.0)
        he = st.number_input("Kesit yüksekliği (mm)", 0.1, value=40.0)
        st.metric("Sonuç", f"{3 * fe * 1000 * L / (2 * ge * he ** 2):.2f} MPa")
    with c:
        st.subheader("Kütle değişimi")
        m0 = st.number_input("Önceki kütle (g)", 0.1, value=513.38)
        mn = st.number_input("Sonraki kütle (g)", 0.0, value=514.00)
        st.metric("Değişim", f"{(mn - m0) / m0 * 100:+.2f}%")

with t2:
    for deney, baslik in (("basinc_MPa", "Basınç dayanımı (MPa)"), ("egilme_MPa", "Eğilme dayanımı (MPa)")):
        st.subheader(baslik)
        d = pd.DataFrame([s for s in ozet if s["deney"] == deney])
        if not {"once_ort", "sonra_ort"} <= set(d.columns):
            st.info("Bu deney için önce ve sonra verisi yok.")
            continue
        uzun = d.melt("seri", ["once_ort", "sonra_ort"], "durum", "MPa")
        uzun["durum"] = uzun["durum"].map({"once_ort": "1. Önce", "sonra_ort": "2. Sonra"})
        st.altair_chart(alt.Chart(uzun).mark_bar().encode(
            x=alt.X("seri:N", sort=seriler), xOffset="durum:N",
            y="MPa:Q", color="durum:N", tooltip=["seri", "durum", "MPa"]), use_container_width=True)
        st.dataframe(d.drop(columns="deney"), hide_index=True)

    st.subheader("Kütle değişimi (%)")
    k = pd.DataFrame([
        s for s in ozet
        if s["deney"] == "kutle_degisimi_yuzde"
    ])

    if "sonra_ort" in k:
        st.altair_chart(
            alt.Chart(k).mark_bar().encode(
                x=alt.X("seri:N", sort=seriler, title="Karışım serisi"),
                y=alt.Y("sonra_ort:Q", title="Ortalama kütle değişimi (%)"),
                tooltip=[
                    alt.Tooltip("seri:N", title="Seri"),
                    alt.Tooltip("sonra_ort:Q", title="Değişim (%)", format=".2f"),
                    alt.Tooltip("sonra_n:Q", title="Numune sayısı")
                ]
            ),
            use_container_width=True
        )

        st.dataframe(
            k[["seri", "sonra_ort", "sonra_n"]].rename(
                columns={
                    "seri": "Seri",
                    "sonra_ort": "Ortalama değişim (%)",
                    "sonra_n": "Numune sayısı"
                }
            ),
            hide_index=True
        )
with t3:
    seri = st.selectbox("Karışım serisi", seriler, format_func=lambda s: f"{s}: {SERILER.get(s, s)}")
    soru = st.text_area("Sorunuz", "Bu serinin donma-çözülme performansını değerlendir. Olası nedenler neler?")
    if st.button("Yorumla"):
        try:
            with st.spinner("Yorum yazılıyor"):
                metin, analiz = yorumla([s for s in ozet if s["seri"] == seri], f"{seri} serisi. {soru}", "v3")
            st.markdown(metin)
            with st.expander("Ara analiz (JSON)"):
                st.json(analiz)
        except Exception as hata:
            st.error(f"Yanıt alınamadı: {hata}")

with t4:
    st.write("V1: zero-shot. V2: role, few-shot, JSON çıktı, zincirleme. V3: test sonuçlarına göre iyileştirilmiş.")
    test_sorusu = st.text_area("Test sorusu", "Hangi seri en çok etkilendi ve neden?")
    surum = st.radio("Prompt sürümü", ["v1", "v2", "v3"], horizontal=True)
    if st.button("Test et"):
        try:
            with st.spinner("Test ediliyor"):
                st.markdown(yorumla(ozet, test_sorusu, surum)[0])
        except Exception as hata:
            st.error(f"Yanıt alınamadı: {hata}")
    st.subheader("Kaydedilmiş test sonuçları")
    for dosya in ("test_sonuclari.csv", "test_sonuclari_v3.csv", "test_sonuclari_ek.csv"):
        if os.path.exists(dosya):
            st.dataframe(pd.read_csv(dosya), hide_index=True)
