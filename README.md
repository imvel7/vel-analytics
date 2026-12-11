# VEL ANALYTICS v1.0
Futbol verisi, tahmin, oran ve kupon platformu. Bilgi amaçlıdır, kazanç garantisi yoktur. 18+

## Özellikler ve teknolojiler
Maç listesi, gol/sonuç tahmini (Poisson + Dixon-Coles), korner/kart/şut tahmini, ortalama oranlar, kupon,
tahmin geçmişi, Telegram botu. Python, Streamlit, Pandas, NumPy, Plotly, Supabase, GitHub Actions.

## Kurulum
1. Supabase: yeni projede `database/schema.sql` dosyasını SQL Editor'da çalıştırın.
2. Streamlit Community Cloud: depo, `app.py`, Python 3.12; Secrets için `.streamlit/secrets.toml.example`.
3. Yerelde: `pip install -r requirements.txt && streamlit run app.py`

## API'ler ve ücretsiz sınırlar
- football-data.org (`FOOTBALL_DATA_TOKEN`): 10 istek/dk, gecikmeli skor, 5 lig + Şampiyonlar Ligi.
- football-data.co.uk: anahtarsız CSV; korner, kart, şut, Süper Lig. Türkiye'den erişime engelli.
- The Odds API (`ODDS_API_KEY`): 500 kredi/ay; lig yenileme 2 kredi, elle.

## Telegram ve GitHub Actions
@BotFather ile bot açın. GitHub > Settings > Secrets and variables > Actions altına
`SUPABASE_URL, SUPABASE_KEY, FOOTBALL_DATA_TOKEN, TELEGRAM_BOT_TOKEN, TELEGRAM_ADMIN_ID` ekleyin
(`ADMIN_ID`: bota `/id` yazınca gelen sayı). `.github/workflows/bot.yml` 15 dakikada bir çalışır, gecikebilir.
Herkese açık depoda standart çalıştırıcı ücretsizdir; 60 gün hareketsizlikte zamanlama kapanır.

## Yönetici ve güvenlik
Sol menüde `ADMIN_PIN` ile giriş: oran güncelleme, kayıt, kupon ve tahmin geçmişi. PIN gerçek kullanıcı
hesabı doğrulamasının yerine geçmez. Tablolarda RLS açık, politika yok; yalnızca sunucudaki gizli anahtar erişir.
Telegram'da yalnızca sohbet numarası ve bildirim tercihi saklanır; `/stop` siler.

## Bilinen eksikler
Oyuncu ve kadro verisi yok. Value bet bildirimi yok (model doğrulanmadı). Korner/kart modeli geriye dönük
test edilmedi. Avrupa ve Konferans Ligi'nde yalnızca oran var. Gol dakikası ve golcü bilgisi yok.

## Test
`python -m unittest discover -s tests`
