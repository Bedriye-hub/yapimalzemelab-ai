# YapıMalzemeLab AI
### Yapı Malzemeleri Laboratuvarı için Yapay Zekâ Destekli Asistan

YapıMalzemeLab AI, nano-TiO₂ ve deniz suyu içeren çimento esaslı kompozitlerin donma-çözülme deney sonuçlarını hesaplamak, karşılaştırmak ve yapay zekâ desteğiyle yorumlamak amacıyla geliştirilmiş bir web uygulamasıdır.

## Projenin Amacı

Laboratuvar deneylerinden elde edilen sonuçların doğru hesaplanması ve yorumlanmasını kolaylaştırmak amaçlanmıştır. Sayısal hesaplamalar Python ile yapılırken, deney sonuçlarının açıklanmasında Google Gemini büyük dil modelinden yararlanılmıştır.

## Uygulamanın Özellikleri

- Basınç dayanımı hesaplama
- Eğilme dayanımı hesaplama
- Kütle değişimi hesaplama
- Deney serilerini grafiklerle karşılaştırma
- Gemini ile deney sonuçlarını yorumlama
- Yapay zekâ analizini JSON biçiminde görüntüleme
- Farklı prompt sürümlerini karşılaştırma

## Kullanılan Teknolojiler

- Python
- Streamlit
- Pandas
- Altair
- Google Gemini API
- Google GenAI Python SDK

## Kullanılan Prompt Engineering Teknikleri

Projede beş farklı teknikten yararlanılmıştır:

1. Zero-shot Prompting
2. Role Prompting
3. Few-shot Prompting
4. Structured Output (JSON)
5. Prompt Chaining

V1 temel prompt sürümüdür. V2 rol tanımı, kurallar ve zincirleme analiz adımlarıyla geliştirilmiştir. V3 ise önceki testlerde belirlenen eksikliklere göre iyileştirilmiştir.

## Deney Verileri

Uygulamada beş farklı karışım serisi kullanılmıştır:

- R: Tatlı su referans
- Ti: Tatlı su ve nano-TiO₂
- RDS: Deniz suyu referans
- DS50: %50 deniz suyu ve nano-TiO₂
- DS100: %100 deniz suyu ve nano-TiO₂

## Kurulum

Gerekli Python paketlerini yükleyin:

```bash
pip install -r requirements.txt
```

`.env.example` dosyasını `.env` adıyla kopyalayıp API anahtarınızı yazın. `.env` dosyası depoya yüklenmez.

Uygulamayı çalıştırın:

```bash
python -m streamlit run app.py
```

## Testler

```bash
python test.py       # V1 ve V2
python test_v3.py    # V3
```

Test çıktıları ve puanlar `test_sonuclari.csv` ile `test_sonuclari_v3.csv` dosyalarındadır. Promptlar `promptlar.py` dosyasında, proje raporu `Rapor.pdf` dosyasındadır.

## Kendi verinizle kullanım
Sol menüden CSV yükleyin. Sütunlar: `seri, deney, once, sonra` (örnek: `veri.csv`).

## Ek testler
```bash
python test_ek.py
```
Karşılaştırma ve veride olmayan bilgi senaryoları; sonuçlar `test_sonuclari_ek.csv` dosyasındadır.
