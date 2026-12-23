# Codex Account Switcher (`cx`)

[简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Türkçe](README.tr.md) · [ภาษาไทย](README.th.md) · **Bahasa Indonesia** · [Arsitektur](docs/ARCHITECTURE.md)

<p>
  <a href="https://ai.6659993.xyz/"><img src="https://img.shields.io/badge/Tokenhub%20FREE-Forum-ff9900?style=flat-square" alt="Forum Tokenhub FREE"></a>
  <a href="https://panxunying.github.io/ai-coding-welfare/id/"><img src="https://img.shields.io/badge/Directory-AI%20Coding%20Free%20Credits-22d3ee?style=flat-square" alt="Direktori Kredit Gratis AI Coding"></a>
  <a href="https://github.com/panxunying/ai-coding-welfare/blob/main/README.id.md"><img src="https://img.shields.io/badge/Companion%20Repo-ai--coding--welfare-7c5cff?style=flat-square" alt="Repositori ai-coding-welfare"></a>
  <a href="https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.id.md"><img src="https://img.shields.io/badge/Companion%20Ext-Auto%20Check--in-10b981?style=flat-square" alt="Ekstensi Check-in Otomatis"></a>
  <a href="I18N.md"><img src="https://img.shields.io/badge/i18n-16%20Languages-f59e0b?style=flat-square" alt="16 Bahasa"></a>
</p>

Pengalih multi-akun lokal tanpa dependensi, pemantau kuota langsung, dan asisten failover otomatis/pelanjutan sesi untuk **Codex CLI** dan **macOS ChatGPT.app (Codex Desktop)**, tersedia dalam **16 bahasa** selaras dengan [**Direktori Kredit Gratis AI Coding**](https://github.com/panxunying/ai-coding-welfare/blob/main/README.id.md) (简体中文 / 繁體中文 / English / Español / Português (Brasil) / Deutsch / Français / 日本語 / 한국어 / हिन्दी / العربية / Русский / Українська / Türkçe / ภาษาไทย / Bahasa Indonesia).

Tanpa reverse proxy lokal, tanpa penandatanganan ulang aplikasi, dan tanpa dependensi Python pihak ketiga (murni pustaka standar Python 3): autentikasikan setiap akun ChatGPT Plus / Team / Business satu kali via OAuth resmi, pantau **kuota 5 jam / 7 hari (5j / 7h) & hitung mundur reset** secara langsung, ganti slot dalam satu perintah, atau lakukan failover otomatis dan lanjutkan percakapan yang terhenti ketika sebuah slot mencapai batas pemakaiannya.

---

## Fitur Utama

- **CLI Tanpa Dependensi (`cx`)**: Murni stdlib Python 3 + `curl` sistem. Langsung bekerja tanpa mengubah pengaturan proksi atau API kustom Anda.
- **Dasbor Kuota Langsung 5j / 7h**: Mengambil data semua slot secara paralel melalui endpoint penggunaan resmi; `cx watch` menyediakan dasbor hitung mundur tiap detik dengan penyegaran & pergantian slot satu tombol.
- **Penulisan Balik `refresh_token` Tanpa Kehilangan**: Sebelum beralih, `cx` menutup `ChatGPT.app` dengan aman (kecuali `-n` diberikan), menulis balik `refresh_token` terbaru yang telah dirotasi dari `~/.codex/auth.json` ke slot asalnya, lalu memasang slot target secara atomik.
- **OAuth Terisolasi di Jendela Samaran (`cx add` / `cx login`)**: Menjalankan `codex app-server` resmi di dalam `CODEX_HOME` sementara dan membuka jendela browser samaran—tanpa mengganggu `ChatGPT.app` yang sedang berjalan atau cookie browser normal Anda.
- **Asisten RFC 6238 TOTP (2FA) Bawaan**: Secara opsional menyimpan kredensial/rahasia TOTP dalam file lokal berizin `0600`; tekan `e` / `p` / `t` saat login untuk menyalin email, kata sandi (tidak pernah ditampilkan), atau kode 2FA 6 digit langsung ke papan klip.
- **Failover Kuota Otomatis + Lanjutkan Sesi yang Sama**:
  - **CLI (`cx exec`)**: Membungkus `codex exec`; saat menyentuh batas pemakaian/laju, otomatis memilih slot dengan sisa kuota terbanyak, mengganti kredensial, dan melanjutkan `thread_id` yang sama persis.
  - **Bridge macOS `ChatGPT.app` (Opsional)**: Terhubung ke `ChatGPT.app` melalui variabel lingkungan resmi `CODEX_CLI_PATH` memakai bridge JSON-RPC stdio transparan. Mendeteksi `usageLimitExceeded` / `rateLimitExceeded` terverifikasi, beralih ke slot terbaik yang tersedia, memulai ulang aplikasi, lalu menyisipkan giliran lanjutan langsung ke **`threadId` yang sama**.

---

## Contoh Keluaran

```text
$ cx --lang id
   Slot Paket Pakai 5j   Reset 5j             Pakai 7h      Email
------------------------------------------------------------------------------------------------
   1    plus  0%         Kuota utuh           34% (12/19)   alice@example.com
   2    plus  0%         Kuota utuh           16% (12/19)   bob@example.com
   3    plus  100% Penuh 14:28 (dalam 2j15m)  22% (12/19)   charlie@example.com
*  4    team  18%        16:40 (dalam 4j27m)  12% (12/20)   team-dev@example.com
------------------------------------------------------------------------------------------------
Aktif: Slot 4 | Tersedia 3/4 | ChatGPT.app: Berjalan
```

---

## Persyaratan

- **Python 3.11+** (3.10 juga didukung; pemeriksaan `config.toml` memakai stdlib `tomllib` pada 3.11+)
- **Codex CLI** (`codex` di `PATH`, atau `/Applications/ChatGPT.app` di macOS)
- `curl` (membaca `HTTPS_PROXY`/`ALL_PROXY`, serta proksi sistem macOS via `scutil --proxy`)
- **Dukungan OS**:
  - **macOS**: Dukungan penuh untuk pergantian Codex CLI + `ChatGPT.app`, notifikasi desktop, dan bridge failover otomatis JSON-RPC
  - **Linux**: Dukungan penuh untuk pergantian Codex CLI, kueri kuota langsung, `cx watch`, `cx add`, `cx exec`, dan TOTP (`wl-copy` / `xclip` / `xsel`)

---

## Pemasangan

```bash
git clone https://github.com/panxunying/codex-account-switcher.git
cd codex-account-switcher

# 1. Pasang biner CLI dan bridge ke ~/.local/bin
./install.sh

# 2. (Opsional, khusus macOS) Daftarkan LaunchAgent CODEX_CLI_PATH untuk failover otomatis ChatGPT.app
./install.sh --enable-desktop-bridge
```

Pastikan `~/.local/bin` ada di dalam `PATH` Anda:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

Copot pemasangan (tetap mempertahankan slot akun tersimpan di `~/.codex/accounts/`):

```bash
./uninstall.sh
```

---

## Mulai Cepat

### 1. Daftarkan Akun (Sekali per Akun)

```bash
# Simpan akun yang sedang login (~/.codex/auth.json) sebagai slot 1:
cx save 1

# Tambahkan akun lain (membuka OAuth terisolasi di jendela samaran):
cx add bob@example.com
cx add
```

### 2. Periksa Kuota & Ganti Slot

```bash
cx                 # Kuota langsung 5j/7h & waktu reset secara paralel
cx -o              # Tampilan status offline instan
cx watch           # TUI hitung mundur 1 detik ([r] segarkan, [b] terbaik, [1-9] ganti, [q] keluar)
cx best            # Pilih otomatis slot dengan pemakaian 5j (lalu 7h) terendah
cx 2               # Beralih ke slot 2 (tulis balik token lama + mulai ulang ChatGPT.app)
cx 2 -n            # Ganti ~/.codex/auth.json saja (jangan mulai ulang ChatGPT.app)
cx next            # Pindah ke slot siap berikutnya
```

### 3. Failover Otomatis & Lanjutkan Sesi yang Sama

#### Mode CLI (macOS & Linux)

```bash
cx exec "Jalankan suite pengujian dan perbaiki semua tes yang gagal"
```

#### Mode Desktop macOS (`ChatGPT.app`)

```bash
./install.sh --enable-desktop-bridge
cx auto on
cx auto reload
cx auto status
```

Anda juga dapat mengganti slot dan melanjutkan percakapan desktop terbaru secara manual:

```bash
cx resume               # Pilih slot terbaik dan lanjutkan utas desktop terbaru
cx resume 2             # Beralih ke slot 2 dan lanjutkan
```

---

## Dukungan Multi-Bahasa

Selaras dengan cakupan 16 bahasa di [`ai-coding-welfare`](https://github.com/panxunying/ai-coding-welfare/blob/main/README.id.md) dan [`anyrouter-auto-checkin`](https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.id.md) (lihat [I18N.md](I18N.md)):

```bash
cx lang id              # Simpan Bahasa Indonesia sebagai bahasa CLI default (~/.codex/accounts/lang)
cx lang auto            # Ikuti variabel locale sistem (LC_ALL / LC_MESSAGES / LANG)
cx --lang en            # Timpa bahasa untuk satu perintah saja (atau atur CX_LANG=id)
```

---

## Keamanan & Privasi

- **Penyimpanan khusus lokal**: Semua slot, kredensial, dan log tetap sepenuhnya lokal di `~/.codex/accounts/` (direktori `0700`, file `0600`) dengan penulisan atomik (`mkstemp` + `fsync` + `os.replace`) dan penguncian `flock`.
- **Tanpa server pihak ketiga**: Panggilan jaringan hanya menuju endpoint resmi OpenAI (`https://chatgpt.com/backend-api/wham/usage` dan OAuth `codex app-server` resmi).
- **Jangan pernah commit kredensial**: Simpan `~/.codex/accounts/` dan `auth.json` di luar repositori git. `.gitignore` memblokir nama file kredensial umum secara default.
- **Tanpa gangguan**: Jika `~/.codex/config.toml` mengatur `model_provider` kustom (selain `openai`), failover otomatis desktop akan menonaktifkan diri secara otomatis.

---

## Menjalankan Pengujian

Semua pengujian berjalan di direktori sementara terisolasi menggunakan data tiruan dan tidak pernah menyentuh `~/.codex/` asli Anda:

```bash
python3 -m unittest discover -s tests -v
```

---

## Lisensi

[MIT](LICENSE)
