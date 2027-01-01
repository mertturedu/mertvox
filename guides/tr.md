# MertVox kılavuzu

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

MertVox kısa hikâyeleri bir insan anlatıyormuş gibi seslendirir. 12 dil bilir. Her şey kendi bilgisayarında, ücretsiz çalışır.

## Neler gerekli

|  |  |
|---|---|
| Bilgisayar | Apple işlemcili Mac, 24 GB bellekle denendi. NVIDIA ekran kartlarında çalışması beklenir ama henüz denenmedi. |
| Python | 3.10, 3.11 ya da 3.12 sürümü |
| İndirme | Yaklaşık 5,7 GB, yalnız bir kez |
| Hesap | Ücretsiz bir Hugging Face hesabı |

## Kurulum

1. [Model sayfasını](https://huggingface.co/mertturedu/mertvox) aç, giriş yap ve koşulları kabul et. Bunu yalnız bir kez yaparsın.
2. Sonra şu satırları terminale kopyala:

```bash
git clone https://github.com/mertturedu/mertvox && cd mertvox
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e .
hf auth login
mertvox check
```

**Windows ya da Linux mu?** [Sistemine uygun komutları](../README.md#install) kullan (İngilizce sayfa). Bir şey çalışmazsa `mertvox doctor` yaz.

`mertvox check` modeli indirir, bir deneme okuması yapar ve `OK` yazar.

Her yeni terminal penceresinde önce klasöre gir ve ortamı aç:

```bash
cd mertvox && source .venv/bin/activate
```

## Stüdyo

Şu komutla açılır:

```bash
mertvox
```

Metnini yaz, Enter'a bas. MertVox onu üç kez okur ve ilk okumayı çalar. Her okuma farklıdır: dinle, en iyisini seç.

Komutlar `/` ile başlar:

| Komut | Ne yapar |
|---|---|
| `/help` | bütün komutları gösterir |
| `/lang` | dili seçer: `/lang es` |
| `/voice` | sesleri gösterir ve seçer: `/voice 2` ya da `/voice joy` |
| `/hear` | bir sesi kullanmadan önce dinletir: `/hear joy` |
| `/takes` | okuma sayısını ayarlar: `/takes 6` |
| `/again` | son metni yeniden okur, yeni okumalar ekler |
| `/play` | bir okumayı çalar: `/play 2` |
| `/stop` | sesi durdurur |
| `/open` | wav dosyalarının klasörünü açar |
| `/file` | bir metin dosyasını okur: `/file story.txt` |
| `/set` | bütün ayarları gösterir ve değiştirir |
| `/clear` | ekranı temizler |
| `/quit` | stüdyoyu kapatır |

## Sesler

| Ses | Tarz |
|---|---|
| `narrator` | Türkçe, hüzünlü ve yakın bir anlatıcı |
| `chat` | Türkçe, rahat, arkadaşıyla konuşur gibi |
| `joy` | Türkçe, neşeli |
| `varen` | Türkçe, tok ve net bir erkek sesi |
| `orvan` | Türkçe, temiz ve dengeli bir erkek sesi |
| `savrin` | Türkçe, sıcak ve canlı bir erkek sesi |
| `denvar` | Türkçe, daha genç ve parlak bir erkek sesi; bu dört ses 0.6.0 ile yenilendi |
| `en` `es` `pt` `de` `fr` `it` `ru` `ar` `ja` `zh` `id` | ana dili o dil olan bir okuyucunun konuşma tarzı; dile göre kendiliğinden seçilir |
| `en-sad` `es-sad` `pt-sad` `de-sad` `fr-sad` `it-sad` `ru-sad` `ar-sad` `ja-sad` `zh-sad` `id-sad` | hüzünlü, sakin hikâyeler için; yeni ve hâlâ biraz boğuk |
| `donor` | düz bir İngilizce kayıt, geri kalan bütün dillerde kullanılır |

5-15 saniyelik temiz bir kaydı da kullanabilirsin: `/voice my-recording.wav`. Yalnız izin aldığın sesleri kullan.

## Stüdyo olmadan

Aynı okumaları tek komutla da yapabilirsin, örneğin kendi programlarından:

```bash
mertvox say "Yarın sabah erkenden çıkıyoruz, hava da güzel görünüyor." --lang tr --takes 3
```

Wav dosyaları `output` klasöründedir.

## İpuçları

- Konuşur gibi yaz: kısa cümleler, olağan noktalama.
- Metnin duygusuna uyan sesi seç. Sonucu en çok bu değiştirir.
- Önemli metinlerde 6 okuma yap, yanlış yerde duraklayanları ele.
- Bir metin en çok 600 karakter olabilir; Arapça, Japonca ve Çincede 300. Uzun metinleri paragraflardan böl.

## Bir sorun çıkarsa

| İleti | Ne yapmalı |
|---|---|
| `ACCESS NEEDED` | Model sayfasında koşulları kabul et, sonra `hf auth login` komutunu çalıştır. |
| `NO CONNECTION` | İnternet bağlantını denetle ve yeniden dene. Yarım kalan indirme sürer. |
| `out of memory` | Bellek isteyen öteki programları kapat ve yeniden dene. |
| `command not found: mertvox` | Ortamı aç: `source .venv/bin/activate` |
| `the end may be broken` | Bu okuma ötekilerden çok daha uzun. `/again` ile yenilerini yap. |

## Bilmen iyi olur

Kalite okumadan okumaya değişir ve en iyi ticari seslerin düzeyinde değildir. Türkçe sesleri bir dinleyici puanladı. Öteki dilleri ana dili o dil olan biri henüz puanlamadı.

Ses yapay zekâyla üretilir: dinleyicilerine söyle ve izin almadan gerçek birini taklit etme.

Kaynaklar ve lisans: [NOTICE](../NOTICE) · [LICENSE](../LICENSE)
