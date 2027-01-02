# Panduan MertVox

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

MertVox membacakan cerita pendek seperti orang bercerita, dalam 12 bahasa. Semuanya berjalan gratis di komputermu sendiri.

## Yang kamu perlukan

|  |  |
|---|---|
| Komputer | Mac dengan chip Apple (sudah diuji, memori 24 GB), atau PC Windows atau Linux, sebaiknya dengan kartu NVIDIA (seharusnya bisa, belum diuji dengan suara asli) |
| Ruang | Sekitar 10 GB di disk. Model suara (5,2 GB) hanya diunduh sekali |
| Akun | Akun Hugging Face gratis |

## Pemasangan

1. Buka terminal. **Mac:** tekan ⌘ dan spasi, ketik `Terminal`, tekan Enter. **Windows:** tekan tombol Windows, ketik `PowerShell`, tekan Enter. **Linux:** tekan Ctrl, Alt, dan T.
2. Salin baris untuk komputermu ke dalamnya, lalu tekan Enter:

**macOS, Linux**

```bash
curl -fsSL https://raw.githubusercontent.com/mertturedu/mertvox/main/install.sh | sh
```

**Windows**

```powershell
irm https://raw.githubusercontent.com/mertturedu/mertvox/main/install.ps1 | iex
```

Ini butuh beberapa menit. Python sendiri dan PyTorch yang cocok untuk kartu grafismu ikut terpasang, tanpa hak administrator. [Cara pemasangan lain](../README.md#other-ways-to-install) (halaman berbahasa Inggris).

3. Buka jendela terminal **baru** dan ketik:

```bash
mertvox
```

## Saat pertama dibuka

MertVox memandumu dalam tiga langkah. Ini hanya dilakukan sekali:

1. **Masuk** ke Hugging Face lewat peramban. Akunnya gratis.
2. **Setujui ketentuannya** di halaman yang terbuka: tekan "Agree and access repository".
3. **Unduh** model suara. Sebuah bilah menunjukkan sisa unduhan. Kamu bisa berhenti dengan Ctrl-C; `mertvox setup` melanjutkannya nanti.

![Tampilan awal MertVox di terminal](../docs/studio-start.png)

## Studio

Tulis teks, lalu tekan Enter. MertVox membacanya tiga kali dan memutar bacaan pertama. Setiap bacaan terdengar berbeda: dengarkan dan simpan yang terbaik. Sebuah bilah menunjukkan kemajuan setiap rekaman. Setelah itu setiap rekaman tampil sebagai gelombang suara dengan durasinya, dan jedanya terlihat.

![Tiga rekaman dengan kemajuan dan gelombang suaranya](../docs/studio-reading.png)

| Tombol | Fungsinya |
|---|---|
| `/` | membuka menu perintah: pilih dengan ↑ ↓ dan Enter |
| `↑` | memanggil kembali teks sebelumnya |
| `Space` | memutar suara di daftar `/voice` |
| `Ctrl-C` | menghentikan pembacaan; dua kali: menutup studio |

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
| `/setup` | mengambil model suara: masuk, ketentuan, unduhan |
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
| `zelya` | bahasa Inggris, suara wanita muda yang cerah dan lincah |
| `nerisa` | bahasa Inggris, suara wanita yang tenang dan jernih |
| `velmira` | bahasa Inggris, suara wanita yang stabil dengan aksen Britania |
| `corvan` | bahasa Inggris, suara pria yang dalam dan tegas |
| `kaelor` | bahasa Inggris, suara pria yang lembut dan hangat |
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
| `ACCESS NEEDED` | Ketik `/setup` di studio atau jalankan `mertvox setup`. |
| `NO CONNECTION` | Periksa koneksi internet dan coba lagi. Unduhan yang terhenti akan dilanjutkan. |
| `out of memory` | Tutup program besar lainnya dan coba lagi. |
| `command not found: mertvox` | Buka jendela terminal baru. Jika tidak membantu, jalankan lagi baris pemasangan. |
| `the end may be broken` | Bacaan ini jauh lebih panjang daripada yang lain. Buat yang baru dengan `/again`. |
| hal lain | Jalankan `mertvox doctor`: ia menemukan masalahnya dan memberi tahu cara mengatasinya. |

## Memperbarui dan menghapus

Untuk memperbarui, jalankan lagi baris pemasangan. Untuk menghapus MertVox:

```bash
uv tool uninstall mertvox
```

Model suara ada di folder `~/.cache/huggingface`. Hapus folder `models--mertturedu--mertvox` di dalam `hub` untuk mendapatkan kembali ruangnya.

## Perlu diketahui

Mutunya berubah dari bacaan ke bacaan dan belum setara dengan suara komersial terbaik. Suara bahasa Turki dinilai oleh satu pendengar. Bahasa lainnya belum dinilai oleh penutur asli.

Suara ini dibuat oleh AI: beri tahu pendengarmu, dan jangan meniru orang sungguhan tanpa izin.

Sumber dan lisensi: [NOTICE](../NOTICE) · [LICENSE](../LICENSE)
