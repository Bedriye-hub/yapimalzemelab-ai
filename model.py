import json, os, time
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types
import promptlar as p

load_dotenv()

def sor(istem, **ayar):
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    for deneme in range(1, 9):
        try:
            cevap = client.models.generate_content(
                model=os.getenv("MODEL", "gemini-3.5-flash-lite"), contents=istem,
                config=types.GenerateContentConfig(**ayar))
            return cevap.text
        except errors.APIError as hata:
            # Geçici hatalar (yoğunluk, hız sınırı): bekleyip yeniden dene
            if hata.code not in (429, 500, 503, 504) or deneme == 8:
                raise
            bekle = min(15 * deneme, 60)
            print(f"Sunucu yoğun ({hata.code}). {bekle} saniye sonra {deneme + 1}. deneme...", flush=True)
            time.sleep(bekle)

def yorumla(ozet, soru, surum="v2"):
    veri = json.dumps(ozet, ensure_ascii=False)
    if surum == "v1":
        return sor(p.V1.format(veri=veri, soru=soru)), None
    analiz_p, rapor_p, sistem = (p.ANALIZ3, p.RAPOR3, p.SISTEM3) if surum == "v3" else (p.ANALIZ, p.RAPOR, p.SISTEM)
    ham = sor(analiz_p.format(baglam=p.BAGLAM, veri=veri, soru=soru),
              system_instruction=sistem, response_mime_type="application/json")
    analiz = json.loads(ham)
    metin = sor(rapor_p.format(baglam=p.BAGLAM, analiz=ham, soru=soru), system_instruction=sistem)
    return metin, analiz
