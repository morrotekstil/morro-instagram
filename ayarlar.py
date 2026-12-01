"""Morro Instagram otomasyonu - ayarlar.

Bu dosyadaki değerleri değiştirerek programın davranışını ayarlayabilirsin.
Gizli bilgiler (token, API anahtarları) burada DEĞİL, GitHub Secrets'ta durur.
"""
import os

# Instagram hesabı (@morroicgiyim) - gizli değil
IG_USER_ID = os.environ.get("IG_USER_ID", "17841407152280652")
IG_API = "https://graph.instagram.com/v23.0"

# Günlük paylaşım programı (Türkiye saati): (saat, tür, grup)
#   tür:  "gonderi" = kaydırmalı gönderi + aynı ürünün hikayesi
#         "hikaye"  = sadece hikaye
#   grup: "morro"   = Morro markalı ürün, "diger" = diğer markalar
PROGRAM = [
    ("09:30", "hikaye", "diger"),
    ("10:30", "gonderi", "diger"),
    ("12:00", "hikaye", "diger"),
    ("13:00", "gonderi", "morro"),
    ("15:00", "hikaye", "diger"),
    ("16:30", "gonderi", "diger"),
    ("18:00", "hikaye", "diger"),
    ("19:30", "gonderi", "morro"),
    ("21:30", "gonderi", "morro"),
]
SAATLER = [p[0] for p in PROGRAM]
MORRO_MARKA = "morro"     # Trendyol'daki marka adı (büyük/küçük harf fark etmez)
MORRO_TEKRAR_GUN = 10     # Morro ürünü (aynı renk) en erken kaç gün sonra tekrar paylaşılır
MODEL_ARA_GUN = 3         # aynı modelin başka rengi en erken kaç gün sonra paylaşılır

# Ürün seçimi
MIN_STOK = 10            # toplam stoğu bundan az olan ürün paylaşılmaz
TEKRAR_GUN = 21          # bir ürün en erken kaç gün sonra tekrar paylaşılır
YEDEK_SAYISI = 2         # her grup için stok biterse yerine geçecek yedek ürün sayısı
FIYAT_TAKIP_GUN = 30     # fiyat değişikliği kaç günlük paylaşımlar için izlenir
MIN_INDIRIM = 5          # bu yüzdenin altındaki indirimler etikete yazılmaz

# Deponun herkese açık ham dosya adresi (görseller Instagram'a buradan verilir)
REPO = os.environ.get("GITHUB_REPOSITORY", "morrotekstil/morro-instagram")
DAL = os.environ.get("GITHUB_REF_NAME", "main")
HAM_ADRES = f"https://raw.githubusercontent.com/{REPO}/{DAL}"


# Sadece deneme: 1 ise Instagram'a hiçbir şey gönderilmez
DRY_RUN = os.environ.get("DRY_RUN", "0") == "1"

# Her gönderiyle birlikte aynı ürünün fiyatlı hikayesi de paylaşılsın mı
HIKAYE = True

# Hikayeleri belli bir tarih aralığında durdur (gönderiler/Reels devam eder).
# Bu aralıkta ne sadece-hikaye saatleri ne de gönderinin yanındaki hikaye paylaşılır;
# bitiş tarihinden sonra hikayeler kendiliğinden geri açılır. Kapatmak için None yap.
# Adem, 8 Kasım 2026: "hikayeler Kasım ayı boyunca dursun".
# Adem, 1 Aralık 2026: eski videolar hikâyede tekrar paylaşılmasın; Aralık hikâyeleri
# elle (Business Suite) planlanıyor. Bu yüzden duraklatma 31 Aralık'a uzatıldı.
HIKAYE_DURAKLAT = ("2026-11-01", "2026-12-31")


def hikaye_acik(tarih=None):
    """Verilen gün (YYYY-AA-GG, varsayılan bugün, Türkiye saati) hikaye paylaşılır mı."""
    if not HIKAYE_DURAKLAT:
        return True
    if tarih is None:
        import datetime as _dt
        from zoneinfo import ZoneInfo
        tarih = _dt.datetime.now(ZoneInfo("Europe/Istanbul")).date().isoformat()
    bas, bit = HIKAYE_DURAKLAT
    return not (bas <= tarih <= bit)

# Görsel
FOTO_SAYISI = 5   # her gönderideki en fazla fotoğraf (kaydırmalı gönderi, 2-10 arası)
GENISLIK, YUKSEKLIK = 1080, 1350   # Instagram 4:5 dikey
ETIKET_RENK = (146, 6, 109)         # Morro moru
MARKA_ETIKET = "MORRO"              # indirim yoksa yazılacak etiket (logo.png varsa logo kullanılır)

# Instagram'da PAYLAŞILMAYACAK ürünler: başlığında veya kategorisinde bu kelimeler
# geçenler (mankenli iç çamaşırı fotoğrafları). Bu ürünlerden birini yine de
# paylaşmak istersen ozel/<ürün kodu>.jpg adıyla kendi görselini yükle
# (ör. cansız manken veya ürünün tek başına çekimi); o zaman o görsel kullanılır.
# Hassas ürünler (sütyen, külot, takım...) paylaşılırken yapay zeka ürünü bulur;
# ürün net kalır, kadının yüzü/teni/saçı güçlü bulanıklaştırılır (çıplaklık görünmez).
# Adem, 15 Kasım 2026: "bu ürünleri bu şekilde ekleyelim".
SOYUTLA = True    # Actions denemesi (4 sütyen, 8 kare): yüz/saç/ten bulanık, ürün net
HASSAS_YONTEM = "bulanik"   # "bulanik" = kadın bulanık, ürün net; "manken" = cansız mankene çevir
GUNLUK_HASSAS = 1        # bir günde en fazla kaç hassas ürün paylaşılsın
# Erkek ürünleri (başlıkta/kategoride "erkek" geçen) bu kurala hiç takılmaz.
HASSAS_KELIMELER = [
    "sütyen", "bralet", "büstiyer", "külot", "string", "tanga", "slip",
    "body", "gecelik", "babydoll", "jartiyer", "korse", "fantezi", "mayo",
    "bikini", "iç çamaşırı takım", "iç giyim takım", "dantel takım",
]
# Yukarıdaki kelimeler geçse de hassas SAYILMAYANLAR (bulanıklaştırılmaz, normal paylaşılır):
# toparlayıcı taytlar ("Korse Etkili"), Kaşkorse Atlet, KOTA bluzlar (kategori "Body"), tesettür mayo.
HASSAS_DEGIL = ["tayt", "kaşkorse", "bluz", "tesettür"]

# Başlığa göre eklenen hashtag'ler
ETIKETLER = {
    "boxer": "#boxer #erkekboxer #erkekiçgiyim",
    "külot": "#külot #kadıniçgiyim #pamuklukülot",
    "kulot": "#külot #kadıniçgiyim",
    "slip": "#slip #külot",
    "çorap": "#çorap #çoraptasarım #günlükçorap",
    "babet": "#babetçorap #görünmezçorap",
    "tayt": "#tayt #sportayt #toparlayıcıtayt",
    "pijama": "#pijama #pijamatakımı #evgiyim",
    "sütyen": "#sütyen #kadıniçgiyim",
    "atlet": "#atlet #erkekatlet",
    "bambu": "#bambu #bambuboxer",
    "hamile": "#hamile #hamilegiyim",
    "çocuk": "#çocukiçgiyim",
}
SABIT_ETIKETLER = "#morro #morroicgiyim #içgiyim #trendyol"


# --- Reels -------------------------------------------------------------------
REELS = True                 # gönderiler Reels videosu olarak paylaşılır (olmazsa kaydırmalı gönderi)
HIKAYE_REELS = True          # gönderinin hikayesinde ayrı görsel yerine aynı Reels videosu paylaşılır
HIKAYE_REELS_TEKRAR = True   # sadece-hikaye saatlerinde önceki günlerin Reels'leri tekrar paylaşılır
GERCEK_MUZIK = True          # Reels'e telifsiz gerçek şarkı (muzik.py PARCALAR); indirilemezse sentez müzik


# --- Kampanya (Reels çerçevesi ve açıklama) ---------------------------------
# Tarih aralığı dışında otomatik kapanır. Kapatmak için KAMPANYA = None yap.
KAMPANYA = {
    "baslangic": "2026-11-02",
    "bitis": "2026-11-30",
    "ust_kucuk": "KASIM'A ÖZEL",
    "ust": "4 AL 3 ÖDE",
    "alt": "Mağazamızda ve morro.com.tr'de",
    "buyuk1": "4 AL",
    "buyuk2": "3 ÖDE",
    "alt_satir1": "Kasım boyunca tüm ürünlerde",
    "alt_satir2": "Mağazamıza ve morro.com.tr'ye özel",
    "aciklama": "🍂 KASIM'A ÖZEL: 4 AL 3 ÖDE! Kasım boyunca tüm ürünlerde, mağazamızda ve morro.com.tr'de geçerli.",
}

# 4 al 3 öde kampanyası kaldırıldı (Adem, 8 Kasım 2026): Reels bandı, kampanya sahnesi ve açıklama satırı kapalı.
KAMPANYA = None
