# MertVox kılavuzu

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

MertVox kısa hikâyeleri bir insan anlatıyormuş gibi seslendirir. 12 dil bilir. Her şey kendi bilgisayarında, ücretsiz çalışır.

## Neler gerekli

|  |  |
|---|---|
| Bilgisayar | Apple işlemcili Mac (24 GB bellekle denendi) ya da Windows/Linux bilgisayar, en iyisi NVIDIA kartlı (çalışması beklenir, gerçek sesle henüz denenmedi) |
| Yer | Diskte yaklaşık 10 GB. Ses modeli (5,2 GB) yalnız bir kez iner |
| Hesap | Ücretsiz bir Hugging Face hesabı |

## Kurulum

1. Terminali aç. **Mac:** ⌘ ile boşluk tuşuna bas, `Terminal` yaz, Enter'a bas. **Windows:** Windows tuşuna bas, `PowerShell` yaz, Enter'a bas. **Linux:** Ctrl, Alt ve T tuşlarına birlikte bas.
2. Bilgisayarına uygun satırı kopyalayıp terminale yapıştır, Enter'a bas:

**macOS, Linux**

```bash
curl -fsSL https://raw.githubusercontent.com/mertturedu/mertvox/main/install.sh | sh
```

**Windows**

```powershell
irm https://raw.githubusercontent.com/mertturedu/mertvox/main/install.ps1 | iex
```

Birkaç dakika sürer. Kendi Python'unu ve ekran kartına uygun PyTorch'u getirir, yönetici izni istemez. [Başka kurulum yolları](../README.md#other-ways-to-install) (İngilizce sayfa).

3. **Yeni** bir terminal penceresi aç ve şunu yaz:

```bash
mertvox
```

## İlk açılış

MertVox seni üç adımda hazırlar. Bunu yalnız bir kez yaparsın:

1. Tarayıcınla Hugging Face'e **giriş yap**. Hesap ücretsizdir.
2. Açılan sayfada **koşulları kabul et**: "Agree and access repository" düğmesine bas.
3. Ses modelini **indir**. Çubuk ne kadar kaldığını gösterir. Ctrl-C ile durdurabilirsin; `mertvox setup` kaldığı yerden sürdürür.

![MertVox'un terminaldeki açılış ekranı](../docs/studio-start.png)

## Stüdyo

Metnini yaz, Enter'a bas. MertVox onu üç kez okur ve ilk okumayı çalar. Her okuma farklıdır: dinle, en iyisini seç. Her okumanın ilerlemesini bir çubuk gösterir. Bitince her okuma, süresiyle birlikte bir ses dalgası olarak görünür; duraklarını bile görürsün.

![Üç okuma, ilerlemeleri ve ses dalgaları](../docs/studio-reading.png)

| Tuş | Ne yapar |
|---|---|
| `/` | komut menüsünü açar: ↑ ↓ ve Enter ile seç |
| `↑` | önceki metni geri getirir |
| `Space` | `/voice` listesinde seçili sesi çalar |
| `Ctrl-C` | okumayı durdurur; iki kez basınca stüdyoyu kapatır |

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
| `/setup` | ses modelini getirir: giriş, koşullar, indirme |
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
| `zelya` | İngilizce, genç, parlak ve hareketli bir kadın sesi |
| `nerisa` | İngilizce, sakin ve net bir kadın sesi |
| `velmira` | İngilizce, dengeli, İngiliz aksanlı bir kadın sesi |
| `corvan` | İngilizce, tok ve kararlı bir erkek sesi |
| `kaelor` | İngilizce, yumuşak ve sıcak bir erkek sesi |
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
| `ACCESS NEEDED` | Stüdyoda `/setup` yaz ya da `mertvox setup` komutunu çalıştır. |
| `NO CONNECTION` | İnternet bağlantını denetle ve yeniden dene. Yarım kalan indirme sürer. |
| `out of memory` | Bellek isteyen öteki programları kapat ve yeniden dene. |
| `command not found: mertvox` | Yeni bir terminal penceresi aç. Yine olmazsa kurulum satırını yeniden çalıştır. |
| `the end may be broken` | Bu okuma ötekilerden çok daha uzun. `/again` ile yenilerini yap. |
| başka bir sorun | `mertvox doctor` komutunu çalıştır: sorunu bulur ve nasıl çözüleceğini söyler. |

## Güncelleme ve kaldırma

Güncellemek için kurulum satırını yeniden çalıştır. MertVox'u kaldırmak için:

```bash
uv tool uninstall mertvox
```

Ses modeli `~/.cache/huggingface` klasöründedir. Yerini geri kazanmak için oradaki `hub` içinden `models--mertturedu--mertvox` klasörünü sil.

## Bilmen iyi olur

Kalite okumadan okumaya değişir ve en iyi ticari seslerin düzeyinde değildir. Türkçe sesleri bir dinleyici puanladı. Öteki dilleri ana dili o dil olan biri henüz puanlamadı.

Ses yapay zekâyla üretilir: dinleyicilerine söyle ve izin almadan gerçek birini taklit etme.

Kaynaklar ve lisans: [NOTICE](../NOTICE) · [LICENSE](../LICENSE)
