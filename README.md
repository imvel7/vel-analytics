# VEL ANALYTICS v1.0
Futbol veri ve analiz platformu. 1/5. aşama: maçlar DEMO VERİSİDİR.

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
