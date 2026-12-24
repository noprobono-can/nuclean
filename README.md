# NUCLEAN

Küçük modüler reaktör (SMR) teknolojisi için bilgi platformu. Haber akışı, şirket ve kurum kataloğu, akademik kaynaklar, pazar araştırması, temel belgeler, asistan ve tesis simülatörü aynı çalışma alanında toplanır.

Renk skalası [nuclean.com.tr](https://www.nuclean.com.tr/) kimliğine göredir: gece laciverti zemin, camgöbeği, zümrüt ve menekşe vurgular.

Bu bir lisans, güvenlik analizi veya işletme prosedürü aracı değildir. Simülatör sayıları kamuya açık katalog ve literatürdeki planlama aralıklarına dayanır.

## Çalıştırma

```
py -3 -m pip install -r requirements.txt
py -3 -m streamlit run app.py
```

Tarayıcıda `http://localhost:8501` açılır. Tesis simülatörü `http://127.0.0.1:8502` üzerinden sunulur.

Depo: https://github.com/noprobono-can/nuclean

Simülatör: https://noprobono-can.github.io/nuclean/

Uygulama Streamlit Community Cloud üzerinde `app.py` ile çalışır. Yayın için share.streamlit.io üzerinden GitHub hesabı bağlanır; depo `noprobono-can/nuclean`, dal `master`, ana dosya `app.py` seçilir.

İlk kurulumda yerel yönetici hesabı oluşur:

- kullanıcı: `admin`
- şifre: `nuclean`

Şifreyi Ayarlar sekmesinden değiştirin.

## Bölümler

- Haber akışı: IAEA, World Nuclear News, NucNet ve Google News kaynakları
- Şirketler ve kurumlar
- Akademik ve teknik kaynaklar
- Pazar araştırması ve ülke profilleri
- Temel kaynaklar
- Tesis simülatörü: teknoloji ailesi, yerleşim, takvim, ekonomi, 3B ikiz
- Asistan
- Ayarlar ve hesap

Tesis simülatörü `static/simulator/` altındadır. Kaynak kopya, masaüstündeki SMR tesis simülatörü çalışmasından alınmıştır.
