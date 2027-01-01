# Panduan MertVox

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

MertVox membacakan cerita pendek seperti orang bercerita, dalam 12 bahasa. Semuanya berjalan gratis di komputermu sendiri.

## Yang kamu perlukan

|  |  |
|---|---|
| Komputer | Mac dengan Apple Silicon, sudah diuji dengan memori 24 GB. Kartu grafis NVIDIA seharusnya bisa dipakai, tetapi belum diuji. |
| Python | Versi 3.10, 3.11, atau 3.12 |
| Unduhan | Sekitar 5,7 GB, hanya sekali |
| Akun | Akun Hugging Face gratis |

## Pemasangan

1. Buka [halaman model](https://huggingface.co/mertturedu/mertvox), masuk, lalu setujui syaratnya. Ini hanya dilakukan sekali.
2. Lalu salin baris-baris ini ke terminal:

```bash
git clone https://github.com/mertturedu/mertvox && cd mertvox
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e .
hf auth login
mertvox check
```

**Windows atau Linux?** Gunakan [perintah untuk sistem Anda](../README.md#install) (halaman berbahasa Inggris). Jika ada yang tidak berfungsi, jalankan `mertvox doctor`.

`mertvox check` mengunduh model, membuat satu bacaan percobaan, dan menampilkan `OK`.

Di setiap jendela terminal baru, masuk dulu ke foldernya dan aktifkan lingkungannya:

```bash
cd mertvox && source .venv/bin/activate
```

## Studio

Buka dengan perintah ini:

```bash
mertvox
```

Tulis teks, lalu tekan Enter. MertVox membacanya tiga kali dan memutar bacaan pertama. Setiap bacaan terdengar berbeda: dengarkan dan simpan yang terbaik.

Perintah diawali dengan `/`:

| Perintah | Fungsinya |
|---|---|
| `/help` | menampilkan semua perintah |
| `/lang` | memilih bahasa: `/lang es` |
| `/voice` | menampilkan daftar suara dan memilih satu: `/voice 2` atau `/voice joy` |
| `/hear` | memutar contoh suara sebelum dipakai: `/hear joy` |
| `/takes` | mengatur jumlah bacaan: `/takes 6` |
| `/again` | membaca lagi teks terakhir dan membuat bacaan baru |
| `/play` | memutar satu bacaan: `/play 2` |
| `/stop` | menghentikan suara |
| `/open` | membuka folder berisi file wav |
| `/file` | membaca file teks: `/file story.txt` |
| `/set` | menampilkan dan mengubah semua pengaturan |
| `/clear` | membersihkan layar |
| `/quit` | menutup studio |

## Suara

| Suara | Gaya |
|---|---|
| `narrator` | bahasa Turki, pencerita yang sedih dan akrab |
| `chat` | bahasa Turki, santai, seperti mengobrol dengan teman |
| `joy` | bahasa Turki, ceria |
| `varen` | bahasa Turki, suara pria yang dalam dan jelas |
| `orvan` | bahasa Turki, suara pria yang bersih dan stabil |
| `savrin` | bahasa Turki, suara pria yang hangat dan hidup |
| `denvar` | bahasa Turki, suara pria yang lebih muda dan cerah; keempat suara ini baru di versi 0.6.0 |
| `en` `es` `pt` `de` `fr` `it` `ru` `ar` `ja` `zh` `id` | gaya bicara penutur asli; dipilih otomatis sesuai bahasa |
| `en-sad` `es-sad` `pt-sad` `de-sad` `fr-sad` `it-sad` `ru-sad` `ar-sad` `ja-sad` `zh-sad` `id-sad` | sedih, untuk cerita yang tenang; masih baru dan agak teredam |
| `donor` | rekaman bahasa Inggris biasa, dipakai untuk semua bahasa lain |

Kamu juga bisa memakai rekaman bersih berdurasi 5 sampai 15 detik: `/voice my-recording.wav`. Pakai hanya suara yang sudah kamu dapat izinnya.

## Tanpa studio

Satu perintah membuat bacaan yang sama, misalnya dari programmu sendiri:

```bash
mertvox say "Besok pagi kita berangkat lebih awal, cuacanya juga bagus." --lang id --takes 3
```

File wav ada di folder `output`.

## Tips

- Tulis seperti orang berbicara: kalimat pendek dan tanda baca biasa.
- Pilih suara yang cocok dengan perasaan dalam teks. Ini paling mengubah hasilnya.
- Buat 6 bacaan untuk teks penting dan buang yang jedanya aneh.
- Satu teks boleh berisi 600 karakter, atau 300 dalam bahasa Arab, Jepang, dan Tionghoa. Bagi teks yang lebih panjang per paragraf.

## Jika ada masalah

| Pesan | Yang harus dilakukan |
|---|---|
| `ACCESS NEEDED` | Setujui syarat di halaman model, lalu jalankan `hf auth login`. |
| `NO CONNECTION` | Periksa koneksi internet dan coba lagi. Unduhan yang terhenti akan dilanjutkan. |
| `out of memory` | Tutup program besar lainnya dan coba lagi. |
| `command not found: mertvox` | Aktifkan lingkungannya: `source .venv/bin/activate` |
| `the end may be broken` | Bacaan ini jauh lebih panjang daripada yang lain. Buat yang baru dengan `/again`. |

## Perlu diketahui

Mutunya berubah dari bacaan ke bacaan dan belum setara dengan suara komersial terbaik. Suara bahasa Turki dinilai oleh satu pendengar. Bahasa lainnya belum dinilai oleh penutur asli.

Suara ini dibuat oleh AI: beri tahu pendengarmu, dan jangan meniru orang sungguhan tanpa izin.

Sumber dan lisensi: [NOTICE](../NOTICE) · [LICENSE](../LICENSE)
