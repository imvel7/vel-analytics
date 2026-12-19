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

## Oyuncu Merkezi ve veri lisansları
- **Herkese açık:** football-data.org gol krallığı (gol, asist, maç, penaltı). Ücretsiz planda açık olup olmadığı hesabınıza bağlıdır; kapalıysa sayfa bunu söyler.
- **Yalnızca yönetici:** Premier League için Fantasy Premier League API. Premier League şartları yalnızca özel ve kişisel kullanıma izin verir, bu yüzden ziyaretçilere gösterilmez ve veritabanına yazılmaz.
- Dakika, şut, pas, xG/xA, boy ve fotoğraf için herkese açık ücretsiz kaynak bulunamadı; bu alanlar "Veri mevcut değil" olarak kalır.
- Korner, kart ve şut modelleri `core/validation.py` bayrağı doğrulanana kadar ana tahmin ekranında güvenilir sayılmaz. Sonuçlar: Model Performansı sayfası.

## Oyuncu ve gelişmiş takım analizi
- Oyuncu: Premier League için FPL API (resmî olmayan; kullanım şartları nedeniyle yalnızca yönetici görür), diğer ligler için football-data.org gol listesi. Süper Lig oyuncu verisi yok.
- Gelişmiş takım istatistikleri: football-data.co.uk CSV (şut, korner, kart, yarı gol). xG, büyük şans, ilk yarı korner/kart: kaynakta yok.
- Model Performansı: geriye dönük test; modeller doğrulanana kadar `core/validation.py` bayrağı False kalır.

## Geçmiş veri
`scripts/build_history.py` (GitHub Actions > Gecmis veri, ayda bir veya elle) Club-Football-Match-Data (MIT; veri: football-data.co.uk, ClubElo; kaynak gösterilmelidir) deposundan altı ligin son 5 sezonunu `data/history.csv.gz` dosyasına yazar. H2H ve Model Performansı testleri varsa bu dosyayı kullanır. Tahmin modelleri henüz yalnızca güncel sezonla çalışır.
