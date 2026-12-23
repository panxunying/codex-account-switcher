# Codex Account Switcher (`cx`)

[简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **हिन्दी** · [العربية](README.ar.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Türkçe](README.tr.md) · [ภาษาไทย](README.th.md) · [Bahasa Indonesia](README.id.md) · [Architecture](docs/ARCHITECTURE.md)

<p>
  <a href="https://ai.6659993.xyz/"><img src="https://img.shields.io/badge/Tokenhub%20FREE-%E0%A4%AB%E0%A4%BC%E0%A5%8B%E0%A4%B0%E0%A4%AE-ff9900?style=flat-square" alt="Tokenhub FREE फ़ोरम"></a>
  <a href="https://panxunying.github.io/ai-coding-welfare/hi/"><img src="https://img.shields.io/badge/Directory-AI%20Coding%20Free%20Credits-22d3ee?style=flat-square" alt="AI Coding Free Credits Directory"></a>
  <a href="https://github.com/panxunying/ai-coding-welfare/blob/main/README.hi.md"><img src="https://img.shields.io/badge/Companion%20Repo-ai--coding--welfare-7c5cff?style=flat-square" alt="ai-coding-welfare repository"></a>
  <a href="https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.hi.md"><img src="https://img.shields.io/badge/Companion%20Ext-Auto%20Check--in-10b981?style=flat-square" alt="Auto Check-in Extension"></a>
  <a href="I18N.md"><img src="https://img.shields.io/badge/i18n-16%20Languages-f59e0b?style=flat-square" alt="16 Languages"></a>
</p>

**Codex CLI** और **macOS ChatGPT.app (Codex Desktop)** के लिए शून्य-निर्भरता स्थानीय बहु-खाता स्विचर, लाइव कोटा मॉनिटर और स्वचालित फ़ेलओवर/सत्र-पुनरारंभ टूल, जो [**AI Coding Free Credits Directory**](https://github.com/panxunying/ai-coding-welfare/blob/main/README.hi.md) के अनुरूप **16 भाषाओं** (简体中文 / 繁體中文 / English / Español / Português (Brasil) / Deutsch / Français / 日本語 / 한국어 / हिन्दी / العربية / Русский / Українська / Türkçe / ภาษาไทย / Bahasa Indonesia) का समर्थन करता है।

कोई लोकल रिवर्स प्रॉक्सी नहीं, कोई ऐप री-साइनिंग नहीं, और कोई तृतीय-पक्ष Python निर्भरता नहीं (शुद्ध Python 3 मानक लाइब्रेरी): प्रत्येक ChatGPT Plus / Team / Business खाते को आधिकारिक OAuth से एक बार जोड़ें, वास्तविक समय में **5h / 7d कोटा व रीसेट काउंटडाउन** देखें, एक कमांड में स्लॉट बदलें, या सीमा पूरी होने पर स्वतः नए खाते पर जाकर **उसी सत्र** में कार्य जारी रखें।

---

## प्रमुख विशेषताएँ

- **शून्य-निर्भरता CLI (`cx`)**: शुद्ध Python 3 मानक लाइब्रेरी + सिस्टम `curl`। आपकी प्रॉक्सी या कस्टम API सेटिंग को बदले बिना सीधे काम करता है।
- **लाइव 5h / 7d कोटा डैशबोर्ड**: सभी स्लॉट का आधिकारिक कोटा समानांतर रूप से लाता है; `cx watch` हर सेकंड अपडेट होने वाला काउंटडाउन बोर्ड देता है जिसमें एक कुंजी से रिफ्रेश और स्विच किया जा सकता है।
- **सुरक्षित `refresh_token` राइट-बैक**: स्लॉट बदलने से पहले `ChatGPT.app` को सुरक्षित रूप से बंद करता है (जब तक `-n` न दिया हो), `~/.codex/auth.json` का नवीनतम `refresh_token` मूल स्लॉट में वापस सहेजता है, और फिर लक्षित स्लॉट को एटॉमिक रूप से लिखता है।
- **पृथक इनकॉग्निटो OAuth (`cx add` / `cx login`)**: अस्थायी `CODEX_HOME` में आधिकारिक `codex app-server` चलाकर इनकॉग्निटो ब्राउज़र विंडो खोलता है — चलते हुए `ChatGPT.app` या सामान्य ब्राउज़र कुकीज़ में कोई हस्तक्षेप नहीं।
- **अंतर्निहित RFC 6238 TOTP (2FA) सहायक**: स्थानीय `0600` अनुमति वाली फ़ाइल में ईमेल/पासवर्ड/2FA कुंजी वैकल्पिक रूप से सहेजें; लॉगिन के दौरान `e` / `p` / `t` दबाकर सीधे क्लिपबोर्ड पर कॉपी करें।
- **कोटा समाप्त होने पर ऑटो-फ़ेलओवर + समान सत्र में पुनरारंभ**:
  - **CLI (`cx exec`)**: `codex exec` को रैप करता है; उपयोग सीमा आने पर सबसे अधिक कोटा वाले स्लॉट पर स्विच कर उसी `thread_id` से कार्य आगे बढ़ाता है।
  - **macOS `ChatGPT.app` ब्रिज (वैकल्पिक)**: आधिकारिक `CODEX_CLI_PATH` के माध्यम से हल्का JSON-RPC ब्रिज जोड़ता है, सीमा त्रुटि की पुष्टि होने पर सर्वोत्तम स्लॉट चुनकर ऐप रीस्टार्ट करता है और **उसी `threadId`** में कार्य स्वतः जारी रखता है।

---

## आउटपुट उदाहरण

```text
$ cx --lang hi
   स्लॉट प्लान  5h उपयोग 5h रीसेट समय        7d उपयोग      ईमेल
------------------------------------------------------------------------------------------------
   1     plus  0%       पूर्ण (निष्क्रिय)   34% (12/19)   alice@example.com
   2     plus  0%       पूर्ण (निष्क्रिय)   16% (12/19)   bob@example.com
   3     plus  100% पूर्ण 14:28 (2h15m में) 22% (12/19)   charlie@example.com
*  4     team  18%      16:40 (4h27m में)   12% (12/20)   team-dev@example.com
------------------------------------------------------------------------------------------------
सक्रिय: स्लॉट 4 | उपलब्ध 3/4 | ChatGPT.app: चालू
```

---

## आवश्यकताएँ

- **Python 3.11+** (Python 3.10 भी चलता है; 3.11+ में `config.toml` जाँच हेतु `tomllib` उपयोग होता है)
- **Codex CLI** (`PATH` में `codex`, या macOS पर `/Applications/ChatGPT.app`)
- `curl` (`HTTPS_PROXY`/`ALL_PROXY` तथा macOS सिस्टम प्रॉक्सी स्वतः पढ़ता है)
- **ऑपरेटिंग सिस्टम**:
  - **macOS**: Codex CLI + `ChatGPT.app` स्विचिंग, डेस्कटॉप सूचनाएँ और JSON-RPC ऑटो-फ़ेलओवर ब्रिज का पूर्ण समर्थन
  - **Linux**: Codex CLI स्विचिंग, लाइव कोटा जाँच, `cx watch`, `cx add`, `cx exec` व TOTP (`wl-copy` / `xclip` / `xsel`) का समर्थन

---

## स्थापना

```bash
git clone https://github.com/panxunying/codex-account-switcher.git
cd codex-account-switcher

# 1. ~/.local/bin में CLI और ब्रिज स्थापित करें
./install.sh

# 2. (वैकल्पिक, केवल macOS) ChatGPT.app ऑटो-फ़ेलओवर हेतु LaunchAgent पंजीकृत करें
./install.sh --enable-desktop-bridge
```

सुनिश्चित करें कि `~/.local/bin` आपके `PATH` में हो:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

हटाने के लिए (`~/.codex/accounts/` में सहेजे गए स्लॉट सुरक्षित रहते हैं):

```bash
./uninstall.sh
```

---

## त्वरित शुरुआत

### 1. खाते जोड़ें (प्रत्येक खाते के लिए एक बार)

```bash
# वर्तमान लॉग-इन ~/.codex/auth.json को स्लॉट 1 में सहेजें:
cx save 1

# नए खाते जोड़ें (पृथक इनकॉग्निटो OAuth खोलता है):
cx add bob@example.com
cx add
```

### 2. कोटा देखें और स्लॉट बदलें

```bash
cx                 # सभी स्लॉट का लाइव 5h/7d कोटा और रीसेट समय देखें
cx -o              # ऑफ़लाइन स्थानीय स्थिति तुरंत देखें
cx watch           # लाइव 1-सेकंड काउंटडाउन डैशबोर्ड ([r] रिफ्रेश, [b] सर्वोत्तम, [1-9] स्विच, [q] बाहर)
cx best            # सबसे कम 5h (फिर 7d) उपयोग वाले स्लॉट पर स्वतः स्विच करें
cx 2               # स्लॉट 2 पर स्विच करें (टोकन बैकअप + ChatGPT.app रीस्टार्ट)
cx 2 -n            # केवल ~/.codex/auth.json बदलें (ChatGPT.app रीस्टार्ट न करें)
cx next            # अगले तैयार स्लॉट पर जाएँ
```

### 3. ऑटो-फ़ेलओवर व समान सत्र में पुनरारंभ

#### CLI मोड (macOS व Linux)

```bash
cx exec "सभी विफल यूनिट टेस्ट ठीक करें"
```

#### macOS डेस्कटॉप मोड (`ChatGPT.app`)

```bash
./install.sh --enable-desktop-bridge
cx auto on
cx auto reload
cx auto status
```

आप मैन्युअल रूप से स्लॉट बदलकर नवीनतम डेस्कटॉप सत्र भी जारी रख सकते हैं:

```bash
cx resume               # सर्वोत्तम स्लॉट चुनें और नवीनतम सत्र जारी रखें
cx resume 2             # स्लॉट 2 पर जाएँ और सत्र जारी रखें
```

---

## बहु-भाषा समर्थन

[`ai-coding-welfare`](https://github.com/panxunying/ai-coding-welfare/blob/main/README.hi.md) और [`anyrouter-auto-checkin`](https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.hi.md) के समान 16 भाषाओं का समर्थन (विवरण: [I18N.md](I18N.md)):

```bash
cx lang hi              # डिफ़ॉल्ट CLI भाषा हिन्दी सेट करें (~/.codex/accounts/lang)
cx lang auto            # सिस्टम लोकेल (LC_ALL / LC_MESSAGES / LANG) स्वतः पहचानें
cx --lang en            # केवल एक कमांड के लिए भाषा बदलें (या CX_LANG=hi सेट करें)
```

---

## सुरक्षा और गोपनीयता

- **केवल स्थानीय संग्रहण**: सभी स्लॉट, क्रेडेंशियल और लॉग केवल `~/.codex/accounts/` (`0700` फ़ोल्डर, `0600` फ़ाइलें) में एटॉमिक राइट और `flock` लॉक के साथ रहते हैं।
- **कोई तृतीय-पक्ष सर्वर नहीं**: नेटवर्क अनुरोध केवल आधिकारिक OpenAI एंडपॉइंट (`https://chatgpt.com/backend-api/wham/usage` व आधिकारिक `codex app-server` OAuth) को भेजे जाते हैं।
- **क्रेडेंशियल कमिट न करें**: `~/.codex/accounts/` और `auth.json` को Git रिपॉज़िटरी से बाहर रखें।
- **कस्टम प्रोवाइडर से टकराव नहीं**: यदि `~/.codex/config.toml` में `openai` के अलावा कोई `model_provider` सेट है, तो डेस्कटॉप ऑटो-फ़ेलओवर स्वतः निष्क्रिय रहता है।

---

## परीक्षण चलाएँ

```bash
python3 -m unittest discover -s tests -v
```

---

## लाइसेंस

[MIT](LICENSE)
