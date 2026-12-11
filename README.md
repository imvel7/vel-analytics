# VEL ANALYTICS v1.0
Futbol veri ve analiz platformu. 1/5. aşama: 2/5. aşama.

## 1. GitHub (Android, Codespaces ile)
1. Chrome'da github.com > New repository > `vel-analytics`, Public, "Add a README" işaretli.
2. Code > Codespaces > Create codespace (gerekirse "Masaüstü sitesi"ni açın).
3. Dosya gezgininde boş alana uzun basın > Upload > `vel-analytics.zip`.
4. Terminale:
   `unzip -o vel-analytics.zip && git add . && git commit -m "v1.0" && git push`
5. İş bitince Codespace'i durdurun (ücretsiz kota harcanmasın).

Denemek için: `pip install -r requirements.txt && streamlit run app.py`
(Bilgisayarda da aynı komutlar; Python 3.11+.)

## 2. Supabase
1. supabase.com > New project (ücretsiz).
2. SQL Editor > `database/schema.sql` içeriğini yapıştır > Run.
3. Project Settings > Data API: Project URL. API Keys: **secret** anahtar.
4. Secret anahtarı kimseyle paylaşmayın, GitHub'a yazmayın.

## 3. Streamlit Community Cloud
1. share.streamlit.io > GitHub ile giriş > Create app.
2. Repo `vel-analytics`, branch `main`, dosya `app.py`.
3. Advanced settings > Python 3.12; Secrets alanına
   `.streamlit/secrets.toml.example` biçiminde gerçek değerleri yazın > Deploy.

## Güvenlik
Site herkese açıktır. Okuma serbest, veritabanına yazma `ADMIN_PIN` ister.
Uzun bir parola seçin. Kaydedilen kupon, oran ve tahminler herkese görünür.

## 2. aşama: veri
Kaynak: football-data.org ücretsiz plan (10 istek/dk, gecikmeli skor).
Ligler: Premier League, La Liga, Bundesliga, Serie A, Ligue 1, Şampiyonlar Ligi.
Yok: Süper Lig, Avrupa/Konferans Ligi, kadro, olay, istatistik, oyuncu verisi.
Secrets'a `FOOTBALL_DATA_TOKEN` ekleyin. Tablolar: `fixtures`, `api_usage`.

## 3. aşama: analiz motoru
- `models/goals.py`: zaman ağırlıklı (yarı ömür 90 gün) hücum/savunma Poisson + Dixon-Coles. Rakip gücü ve iç saha avantajı modelin içindedir.
- Pazarlar: 1X2, çifte şans, ilk yarı, 0.5-3.5 alt/üst, karşılıklı gol.
- NO BET: az veya eski veri, düşük olasılık, form modeliyle çelişki. Kadro verisi olmadığından güven en fazla "Orta".
- Korner, kart, şut, oyuncu: veri yok.
- Test: `python -m unittest discover -s tests`

## 4. aşama: oran ve kupon
- The Odds API (ücretsiz, ayda 500 kredi; lig yenileme 2 kredi, yalnızca yönetici). Pazarlar: 1X2 ve alt/üst.
- İddaa/Misli: izinli resmî API bulunamadı, scraping yok, elle giriş.
- Manuel oranlar ve kayıtlı kuponlar yalnızca yöneticiye görünür.
- Model doğrulanmadığı için hiçbir seçim "value bet" sayılmaz (`core/betting.py: MODEL_VALIDATED`).

## Sade sürüm
Korner/kart/şut ve Süper Lig: football-data.co.uk CSV. Bahisçi adları gösterilmez. Kupon önerisi en olası seçimlerdir, value bet değildir.
