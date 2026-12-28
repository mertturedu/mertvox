# MertVox

Kısa hikâyeleri bir insan anlatıyormuş gibi okuyan ses motoru. **12 dil.** Hazırlayan: **Mert Türedü**.

[Örnekleri dinle](https://mertturedu.github.io/mertvox/) · [Hugging Face'teki model](https://huggingface.co/mertturedu/mertvox) · [Google Colab'da dene](https://colab.research.google.com/github/mertturedu/mertvox/blob/main/demo.ipynb) · [English](README.md)

Türkçe, İngilizce, İspanyolca, Portekizce, Almanca, Fransızca, İtalyanca, Rusça, Arapça, Japonca, Çince ve Endonezcenin her birinin kendi sesi ve üzgün hikâyeler için ikinci bir sesi var. Türkçe sesler ve ayarlar kör dinleme testleriyle seçildi.

## Ne gerekiyor?

| | |
|---|---|
| Bilgisayar | Apple işlemcili Mac. 24 GB bellekli M5 Pro'da denendi, daha az bellekle denenmedi. NVIDIA ekran kartında çalışması beklenir ama **henüz denenmedi**. |
| Python | 3.10, 3.11 ya da 3.12 |
| İndirme | yaklaşık 5,7 GB: 5,1 GB model, 0,6 GB Python paketi (NVIDIA'lı Linux'ta 4,5 GB) |
| Hesap | erişim koşullarını bir kez kabul etmek için ücretsiz Hugging Face hesabı |

## Kurulum ve ilk ses

Önce [model sayfasını](https://huggingface.co/mertturedu/mertvox) aç, giriş yap ve erişim koşullarını kabul et. Sonra:

```bash
git clone https://github.com/mertturedu/mertvox && cd mertvox
python3.12 -m venv .venv && source .venv/bin/activate && pip install -e .
hf auth login
mertvox check
```

Python 3.12 yoksa [uv](https://docs.astral.sh/uv/) ile: `uv venv --python 3.12 .venv`, ortamı etkinleştir, sonra `uv pip install -e .`. `hf` ve `mertvox` yalnız `.venv` etkinken çalışır.

`check` modelleri bir kez indirir, bir okuma yapar ve `OK` yazar. Sonra:

```bash
mertvox say "Anahtarı masada bıraktım. Döndüğümde yerinde yoktu." --takes 3
```

`output/` klasöründe üç ses oluşur. Bilerek birbirinden farklıdırlar: dinle, en iyisini seç.

## Sesler

| Ad | Tarz |
|---|---|
| `narrator` | hüzünlü, yakın anlatıcı (Türkçede varsayılan) |
| `chat` | rahat, arkadaşıyla konuşur gibi |
| `joy` | neşeli |
| `en` `es` `pt` `de` `fr` `it` `ru` `ar` `ja` `zh` `id` | yerli konuşma tarzı, o dilin varsayılanı |
| `en-sad` `es-sad` `pt-sad` `de-sad` `fr-sad` `it-sad` `ru-sad` `ar-sad` `ja-sad` `zh-sad` `id-sad` | hüzünlü, o dildeki sakin hikâyeler için. Yeni: henüz biraz boğuk ve yorgun, geliştiriliyor |
| `donor` | düz İngilizce kayıt (geri kalan dillerde varsayılan) |

Kendi temiz, 5-15 saniyelik kaydını da verebilirsin: `--voice ben.wav`. Yalnız izin aldığın sesleri kullan.

## İyi bir okuma için

- Konuşur gibi yaz: kısa cümleler, olağan noktalama, küçük tek bir hikâye.
- Sesi metnin duygusuna göre seç. Sonucu en çok bu değiştiriyor.
- Önemli metinlerde 6 okuma yap, yanlış yerde duranları ele.
- Ayarları değiştirme. Nedeni: [LESSONS.md](LESSONS.md).

## Diller

`mertvox say "I still have the tape." --lang en`

| Dil | Durum |
|---|---|
| Türkçe | ayarlandı, bir dinleyici puanladı |
| İngilizce, İspanyolca (Latin Amerika), Portekizce (Brezilya), Almanca, Fransızca, İtalyanca, Arapça, Japonca, Endonezce | kendi sesi var; üç okumada yazılım sözlerin %97-100'ünü doğru buldu; anadili olan biri henüz puanlamadı |
| Rusça | kendi sesi var; sözlerin %100, %100 ve %92'si doğru |
| Çince (Mandarin) | kendi sesi var; üç okumanın biri tümüyle doğru, ikisi bozuldu. Daha çok okuma yap ve denetle |
| VoxCPM2'nin öteki 18 dili | burada denenmedi |

## Sınırlar

- En iyi ticari seslerin düzeyinde değil. Kör testlerde bir dinleyici 250 okumanın 91'ine "insan gibi" dedi; önde gelen bir ticari ses 36'da 36 aldı.
- Duygu okumadan okumaya değişir, bazı okumalar yanlış yerde durur. Ötekilerden çok daha uzun çıkan okumanın sonu genelde bozuktur; program ona `CHECK` yazar.
- Tek okuma en çok 600 karakterdir; Arapça, Japonca, Çince ve benzeri yazılarda 300. Uzun metni paragraflardan böl.
- Model bazı dillerde hafif bir hışırtı ekler. MertVox bunu ve uzun duraklardaki uğultuyu temizler; Türkçede gerek olmadığı için temizlemez. `--no-clean` ham sesi verir.

## Geliştirmek için

[LESSONS.md](LESSONS.md) ne denendiğini ve neyin tutmadığını, [TRAINING.md](TRAINING.md) kendi kayıtlarınla eğitimi, [AGENTS.md](AGENTS.md) yapay zekâ yardımcılarının izleyeceği adımları anlatır (İngilizce).

## Sorumlu kullanım, kaynaklar ve lisans

İzin almadan gerçek birinin sesini taklit etme. Dinleyene sesin yapay zekâyla üretildiğini söyle.

Apache-2.0, telif 2026 Mert Türedü. MertVox, OpenBMB'nin [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) modeli ile Türkçe, İngilizce, Portekizce, Fransızca ve İtalyancada 0,3 güçle [Trendyol-TTS](https://huggingface.co/Trendyol/Trendyol-TTS) eki üzerine kuruludur. Bunlar ve ses kayıtları [NOTICE](NOTICE) dosyasında; kendi sürümünü paylaşırken bu dosyayı koru. Trendyol, modelini özel bir veriyle eğitilmiş araştırma yayını olarak tanıtıyor; kullanımına uygun mu, denetle.
