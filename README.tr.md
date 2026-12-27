# MertVox

Kısa hikâyeleri bir insan anlatıyormuş gibi okuyan ses motoru. **Türkçe** için ayarlandı. Hazırlayan: **Mert Türedü**.

[Örnekleri dinle](https://mertturedu.github.io/mertvox/) · [Hugging Face'teki model](https://huggingface.co/mertturedu/mertvox) · [Google Colab'da dene](https://colab.research.google.com/github/mertturedu/mertvox/blob/main/demo.ipynb) · [English](README.md)

MertVox sıfırdan eğitilmiş bir model değil, iki açık model üzerine kurulu bir tariftir: [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) (OpenBMB) ve [Trendyol-TTS](https://huggingface.co/Trendyol/Trendyol-TTS) Türkçe ekinin %30'u. Sesler ve ayarlar kör dinleme testleriyle seçildi.

## Ne gerekiyor?

| | |
|---|---|
| Bilgisayar | Apple işlemcili Mac. 24 GB bellekli M5 Pro'da denendi, daha az bellekle denenmedi. NVIDIA ekran kartında çalışması beklenir ama **henüz denenmedi**. |
| Python | 3.10, 3.11 ya da 3.12 |
| İndirme | yaklaşık 5,7 GB: 5,1 GB model, 0,6 GB Python paketi (NVIDIA'lı Linux'ta daha fazla) |
| Hesap | gerekmez |

## Kurulum ve ilk ses

```bash
git clone https://github.com/mertturedu/mertvox && cd mertvox
python3.12 -m venv .venv && source .venv/bin/activate && pip install -e .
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
| `donor` | düz İngilizce kayıt (öteki dillerde varsayılan) |

Kendi temiz, 5-15 saniyelik kaydını da verebilirsin: `--voice ben.wav`. Yalnız izin aldığın sesleri kullan.

## İyi bir okuma için

- Konuşur gibi yaz: kısa cümleler, olağan noktalama, küçük tek bir hikâye.
- Sesi metnin duygusuna göre seç. Sonucu en çok bu değiştiriyor.
- Önemli metinlerde 6 okuma yap, yanlış yerde duranları ele.
- Ayarları değiştirme. Nedeni: [LESSONS.md](LESSONS.md).

## Diller

VoxCPM2 30 dil sayıyor. Yalnız Türkçe ayarlandı ve kulakla puanlandı. Küçük bir otomatik denetimde (dil başına tek okuma) İngilizce, Almanca ve Fransızcada bütün sözler doğru, İspanyolcada bir söz belirsiz çıktı, ama doğallığını kimse puanlamadı. Türkçe dışındaki bütün diller **deneyseldir**.

## Sınırlar

- En iyi ticari seslerin düzeyinde değil. Kör testlerde bir dinleyici 250 okumanın 91'ine "insan gibi" dedi; önde gelen bir ticari ses 36'da 36 aldı.
- Duygu okumadan okumaya değişir, bazı okumalar yanlış yerde durur.
- Tek okuma en çok 1.200 karakterdir. Uzun metni paragraflardan böl.

## Geliştirmek için

[LESSONS.md](LESSONS.md) ne denendiğini ve neyin tutmadığını, [TRAINING.md](TRAINING.md) kendi kayıtlarınla eğitimi, [AGENTS.md](AGENTS.md) yapay zekâ yardımcılarının izleyeceği adımları anlatır (İngilizce).

## Sorumlu kullanım ve lisans

İzin almadan gerçek birinin sesini taklit etme. Dinleyene sesin yapay zekâyla üretildiğini söyle.

Apache-2.0, telif 2026 Mert Türedü. Kullanılan modeller ve ses kayıtları [NOTICE](NOTICE) dosyasında; kendi sürümünü paylaşırken bu dosyayı koru. Trendyol, modelini özel bir veriyle eğitilmiş araştırma yayını olarak tanıtıyor; kullanımına uygun mu, denetle.
