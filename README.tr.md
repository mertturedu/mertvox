# MertVox

Kısa hikâyeleri bir insan anlatıyormuş gibi okuyan ses motoru. **12 dil.** Hazırlayan: **Mert Türedü**.

[Örnekleri dinle](https://mertturedu.github.io/mertvox/) · [Hugging Face'teki model](https://huggingface.co/mertturedu/mertvox) · [Google Colab'da dene](https://colab.research.google.com/github/mertturedu/mertvox/blob/main/demo.ipynb) · [English](README.md)

Türkçe, İngilizce, İspanyolca, Portekizce, Almanca, Fransızca, İtalyanca, Rusça, Arapça, Japonca, Çince ve Endonezcenin her birinin kendi sesi var. Türkçe sesler ve ayarlar kör dinleme testleriyle seçildi.

## Ne gerekiyor?

| | |
|---|---|
| Bilgisayar | Apple işlemcili Mac. 24 GB bellekli M5 Pro'da denendi, daha az bellekle denenmedi. NVIDIA ekran kartında çalışması beklenir ama **henüz denenmedi**. |
| Python | 3.10, 3.11 ya da 3.12 |
| İndirme | yaklaşık 5,7 GB: 5,1 GB model, 0,6 GB Python paketi (NVIDIA'lı Linux'ta daha fazla) |
| Hesap | erişim isteğini bir kez onaylamak için ücretsiz Hugging Face hesabı |

## Kurulum ve ilk ses

Önce [model sayfasını](https://huggingface.co/mertturedu/mertvox) aç, giriş yap ve erişim isteğini onayla. Sonra:

```bash
git clone https://github.com/mertturedu/mertvox && cd mertvox
python3.12 -m venv .venv && source .venv/bin/activate && pip install -e .
hf auth login
mertvox check
```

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
| İngilizce, İspanyolca (Latin Amerika), Portekizce (Brezilya), Almanca, Fransızca, İtalyanca, Rusça, Japonca, Endonezce | kendi sesi var; iki okumada yazılım sözlerin %97-100'ünü doğru buldu; anadili olan biri henüz puanlamadı |
| Çince (Mandarin) | kendi sesi var; tek okuma denetlendi, bütün sözler doğru. Başka iki ses tümüyle bozuldu, okumalarını denetle |
| Arapça | kendi sesi var; sözlerin %98 ve %89'u doğru. On iki dilin en zayıfı |
| VoxCPM2'nin öteki 18 dili | burada denenmedi |

## Sınırlar

- En iyi ticari seslerin düzeyinde değil. Kör testlerde bir dinleyici 250 okumanın 91'ine "insan gibi" dedi; önde gelen bir ticari ses 36'da 36 aldı.
- Duygu okumadan okumaya değişir, bazı okumalar yanlış yerde durur.
- Tek okuma en çok 1.200 karakterdir. Uzun metni paragraflardan böl.

## Geliştirmek için

[LESSONS.md](LESSONS.md) ne denendiğini ve neyin tutmadığını, [TRAINING.md](TRAINING.md) kendi kayıtlarınla eğitimi, [AGENTS.md](AGENTS.md) yapay zekâ yardımcılarının izleyeceği adımları anlatır (İngilizce).

## Sorumlu kullanım, kaynaklar ve lisans

İzin almadan gerçek birinin sesini taklit etme. Dinleyene sesin yapay zekâyla üretildiğini söyle.

Apache-2.0, telif 2026 Mert Türedü. MertVox, OpenBMB'nin [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) modeli ve Türkçede 0,3 güçle [Trendyol-TTS](https://huggingface.co/Trendyol/Trendyol-TTS) eki üzerine kuruludur. Bunlar ve ses kayıtları [NOTICE](NOTICE) dosyasında; kendi sürümünü paylaşırken bu dosyayı koru. Trendyol, modelini özel bir veriyle eğitilmiş araştırma yayını olarak tanıtıyor; kullanımına uygun mu, denetle.
