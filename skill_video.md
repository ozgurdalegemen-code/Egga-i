# Video (animasyon) becerisi
Ne zaman: kullanıcı video ya da animasyon istediğinde. Cevap ```video bloğunda tek bir HTML olur.

## Plan
- 8 saniyelik kısa bir hikâye kur: giriş (0-2 sn), olay (2-6 sn), bitiş (6-8 sn).

## Çizim
- Tek canvas, width="1280" height="720", CSS ile ekrana sığsın.
- Her karede önce arka planı, sonra katmanları arkadan öne çiz.
- Zamanı requestAnimationFrame'den al: t = (zaman / 1000) % 8.
- Yumuşak hareket için hızlanıp yavaşlayan geçiş kullan.
- Derinlik için uzak katmanlar yavaş, yakın katmanlar hızlı hareket etsin.

## Kontrol
- Animasyon hemen kendiliğinden başlasın, tıklama istemesin.
- Ana konu kadrajdan çıkmasın.
- Dış resim, ses ve yazı tipi kullanma.
