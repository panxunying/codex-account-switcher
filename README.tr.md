# Codex Account Switcher (`cx`)

[简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · **Türkçe** · [ภาษาไทย](README.th.md) · [Bahasa Indonesia](README.id.md) · [Mimari](docs/ARCHITECTURE.md)

<p>
  <a href="https://ai.6659993.xyz/"><img src="https://img.shields.io/badge/Tokenhub%20FREE-Forum-ff9900?style=flat-square" alt="Tokenhub FREE Forumu"></a>
  <a href="https://panxunying.github.io/ai-coding-welfare/tr/"><img src="https://img.shields.io/badge/Directory-AI%20Coding%20Free%20Credits-22d3ee?style=flat-square" alt="AI Coding Ücretsiz Kredi Dizini"></a>
  <a href="https://github.com/panxunying/ai-coding-welfare/blob/main/README.tr.md"><img src="https://img.shields.io/badge/Companion%20Repo-ai--coding--welfare-7c5cff?style=flat-square" alt="ai-coding-welfare deposu"></a>
  <a href="https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.tr.md"><img src="https://img.shields.io/badge/Companion%20Ext-Auto%20Check--in-10b981?style=flat-square" alt="Otomatik Check-in Eklentisi"></a>
  <a href="I18N.md"><img src="https://img.shields.io/badge/i18n-16%20Languages-f59e0b?style=flat-square" alt="16 Dil"></a>
</p>

**Codex CLI** ve **macOS ChatGPT.app (Codex Desktop)** için sıfır bağımlılıklı yerel çoklu hesap değiştirici, canlı kota izleyicisi ve otomatik geçiş/oturum devam ettirme yardımcısıdır; [**AI Coding Ücretsiz Kredi Dizini**](https://github.com/panxunying/ai-coding-welfare/blob/main/README.tr.md) ile uyumlu **16 dilde** yerelleştirilmiştir (简体中文 / 繁體中文 / English / Español / Português (Brasil) / Deutsch / Français / 日本語 / 한국어 / हिन्दी / العربية / Русский / Українська / Türkçe / ภาษาไทย / Bahasa Indonesia).

Yerel ters proxy yok, uygulamayı yeniden imzalama yok ve üçüncü taraf Python bağımlılığı yok (saf Python 3 standart kütüphanesi): her ChatGPT Plus / Team / Business hesabını resmî OAuth ile bir kez doğrulayın, gerçek zamanlı **5sa / 7g kotalarını ve sıfırlama geri sayımlarını** izleyin, tek komutla yuva değiştirin ya da bir yuva kullanım sınırına ulaştığında otomatik olarak başka hesaba geçip kesintiye uğrayan sohbetinizi sürdürün.

---

## Öne Çıkan Özellikler

- **Bağımlılıksız CLI (`cx`)**: Saf Python 3 standart kütüphanesi + sistem `curl` aracı. Proxy veya özel API kurulumunuzu değiştirmeden doğrudan çalışır.
- **Canlı 5sa / 7g Kota Paneli**: Tüm yuvaları resmî kullanım uç noktası üzerinden paralel olarak sorgular; `cx watch` tek tuşla yenileme ve yuva geçişi sunan, her saniye güncellenen canlı bir geri sayım paneli sağlar.
- **Kayıpsız `refresh_token` Geri Yazımı**: Geçiş yapmadan önce `cx`, `ChatGPT.app` uygulamasını güvenle kapatır (`-n` verilmedikçe), `~/.codex/auth.json` içindeki yenilenmiş `refresh_token` değerini ait olduğu yuvaya geri yazar ve hedef yuvayı atomik olarak kurar.
- **Gizli Pencerede İzole OAuth (`cx add` / `cx login`)**: Geçici bir `CODEX_HOME` içinde resmî `codex app-server` başlatır ve gizli tarayıcı penceresi açar—çalışan `ChatGPT.app` uygulamanızla veya normal tarayıcı çerezlerinizle sıfır çakışma.
- **Yerleşik RFC 6238 TOTP (2FA) Yardımcısı**: İsteğe bağlı olarak giriş bilgilerini/TOTP gizli anahtarlarını `0600` korumalı yerel dosyalarda saklar; giriş sırasında `e` / `p` / `t` tuşlarına basarak e-postayı, parolayı (ekrana yazdırılmadan) veya canlı 6 haneli 2FA kodunu panoya kopyalayın.
- **Otomatik Kota Geçişi + Aynı Oturumda Devam**:
  - **CLI (`cx exec`)**: `codex exec` komutunu sarmalar; kullanım/hız sınırına ulaşıldığında en fazla boş kotaya sahip yuvayı otomatik seçer, kimlik bilgilerini değiştirir ve aynı `thread_id` üzerinde devam eder.
  - **macOS `ChatGPT.app` Köprüsü (İsteğe Bağlı)**: Şeffaf bir stdio JSON-RPC köprüsü kullanarak resmî `CODEX_CLI_PATH` ortam değişkeni üzerinden `ChatGPT.app`'e bağlanır. `usageLimitExceeded` / doğrulanmış `rateLimitExceeded` durumunu algılar, en iyi kullanılabilir yuvaya geçer, uygulamayı yeniden başlatır ve **aynı `threadId`** içine doğrudan bir devam turu ekler.

---

## Örnek Çıktı

```text
$ cx --lang tr
   Yuva Plan  5sa Kullanım 5sa Sıfırlama            7g Kullanım   E-posta
------------------------------------------------------------------------------------------------
   1    plus  0%           Tam kota (boşta)         34% (12/19)   alice@example.com
   2    plus  0%           Tam kota (boşta)         16% (12/19)   bob@example.com
   3    plus  %100 Dolu    14:28 (2 sa 15 dk sonra) 22% (12/19)   charlie@example.com
*  4    team  18%          16:40 (4 sa 27 dk sonra) 12% (12/20)   team-dev@example.com
------------------------------------------------------------------------------------------------
Aktif: Yuva 4 | Kullanılabilir 3/4 | ChatGPT.app: Çalışıyor
```

---

## Gereksinimler

- **Python 3.11+** (3.10 da çalışır; `config.toml` kontrolleri 3.11+ üzerinde standart kütüphanedeki `tomllib` modülünü kullanır)
- **Codex CLI** (`PATH` üzerinde `codex` veya macOS `/Applications/ChatGPT.app`)
- `curl` (`HTTPS_PROXY`/`ALL_PROXY` değişkenlerini ve `scutil --proxy` üzerinden macOS sistem proxy'sini okur)
- **İşletim sistemi desteği**:
  - **macOS**: Codex CLI + `ChatGPT.app` geçişi, masaüstü bildirimleri ve JSON-RPC otomatik geçiş köprüsü için tam destek
  - **Linux**: Codex CLI geçişi, canlı kota sorguları, `cx watch`, `cx add`, `cx exec` ve TOTP (`wl-copy` / `xclip` / `xsel`) için tam destek

---

## Kurulum

```bash
git clone https://github.com/panxunying/codex-account-switcher.git
cd codex-account-switcher

# 1. CLI ve köprü ikili dosyalarını ~/.local/bin içine kur
./install.sh

# 2. (İsteğe bağlı, yalnızca macOS) ChatGPT.app otomatik geçişi için CODEX_CLI_PATH LaunchAgent'ı kaydet
./install.sh --enable-desktop-bridge
```

`~/.local/bin` dizininin `PATH` içinde olduğundan emin olun:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

Kaldırma (`~/.codex/accounts/` altındaki kayıtlı hesap yuvalarını korur):

```bash
./uninstall.sh
```

---

## Hızlı Başlangıç

### 1. Hesapları Kaydetme (Hesap Başına Tek Seferlik)

```bash
# Şu anda oturumu açık olan ~/.codex/auth.json dosyasını Yuva 1 olarak kaydet:
cx save 1

# Yeni hesaplar ekle (gizli pencerede izole OAuth başlatır):
cx add bob@example.com
cx add
```

### 2. Kotaları İnceleme ve Yuva Değiştirme

```bash
cx                 # Paralel canlı 5sa/7g kotası ve sıfırlama saatleri
cx -o              # Anlık çevrimdışı durum görünümü
cx watch           # Her saniye güncellenen canlı geri sayım arayüzü ([r] yenile, [b] en iyi, [1-9] geç, [q] çık)
cx best            # En düşük 5sa (ardından 7g) kullanımına sahip yuvayı otomatik seç
cx 2               # Yuva 2'ye geç (eski token'ı geri yaz + ChatGPT.app'i yeniden başlat)
cx 2 -n            # Yalnızca ~/.codex/auth.json dosyasını değiştir (ChatGPT.app yeniden başlatılmaz)
cx next            # Sıradaki hazır yuvaya geç
```

### 3. Otomatik Geçiş ve Aynı Oturumda Devam

#### CLI Modu (macOS ve Linux)

```bash
cx exec "Test paketini çalıştır ve başarısız olan tüm testleri düzelt"
```

#### macOS Masaüstü Modu (`ChatGPT.app`)

```bash
./install.sh --enable-desktop-bridge
cx auto on
cx auto reload
cx auto status
```

Son masaüstü sohbeti için geçiş ve devam işlemini elle de başlatabilirsiniz:

```bash
cx resume               # En iyi yuvayı seç ve son masaüstü konuşmasına devam et
cx resume 2             # Yuva 2'ye geç ve devam et
```

---

## Çoklu Dil Desteği

[`ai-coding-welfare`](https://github.com/panxunying/ai-coding-welfare/blob/main/README.tr.md) ve [`anyrouter-auto-checkin`](https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.tr.md) projelerinin 16 dilli kapsamıyla uyumludur (bkz. [I18N.md](I18N.md)):

```bash
cx lang tr              # Varsayılan CLI dili olarak Türkçeyi kaydet (~/.codex/accounts/lang)
cx lang auto            # Sistem dil ortam değişkenlerini izle (LC_ALL / LC_MESSAGES / LANG)
cx --lang ja            # Tek bir komut için dili geçersiz kıl (veya CX_LANG=de ayarla)
```

---

## Güvenlik ve Gizlilik

- **Yalnızca yerel depolama**: Tüm yuvalar, kimlik bilgileri ve günlükler `~/.codex/accounts/` altında (`0700` dizin, `0600` dosyalar) atomik yazım (`mkstemp` + `fsync` + `os.replace`) ve `flock` kilitlemesiyle kesinlikle yerel kalır.
- **Üçüncü taraf sunucu yok**: Ağ çağrıları yalnızca resmî OpenAI uç noktalarına gider (`https://chatgpt.com/backend-api/wham/usage` ve resmî `codex app-server` OAuth).
- **Kimlik bilgilerini asla commit etmeyin**: `~/.codex/accounts/` ve `auth.json` dosyalarını git depolarının dışında tutun. `.gitignore` yaygın kimlik bilgisi dosya adlarını varsayılan olarak engeller.
- **Çakışmasız çalışma**: `~/.codex/config.toml` özel bir `model_provider` (`openai` dışında herhangi bir değer) tanımlıyorsa masaüstü otomatik geçişi otomatik olarak devre dışı kalır.

---

## Testleri Çalıştırma

Tüm testler sentetik test verileriyle izole geçici dizinlerde çalışır ve gerçek `~/.codex/` dizininize asla dokunmaz:

```bash
python3 -m unittest discover -s tests -v
```

---

## Lisans

[MIT](LICENSE)
