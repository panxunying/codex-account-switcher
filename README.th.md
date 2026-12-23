# Codex Account Switcher (`cx`)

[简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Türkçe](README.tr.md) · **ภาษาไทย** · [Bahasa Indonesia](README.id.md) · [สถาปัตยกรรมระบบ](docs/ARCHITECTURE.md)

<p>
  <a href="https://ai.6659993.xyz/"><img src="https://img.shields.io/badge/Tokenhub%20FREE-%E0%B8%9F%E0%B8%AD%E0%B8%A3%E0%B8%B1%E0%B8%A1-ff9900?style=flat-square" alt="ฟอรัม Tokenhub FREE"></a>
  <a href="https://panxunying.github.io/ai-coding-welfare/th/"><img src="https://img.shields.io/badge/Directory-AI%20Coding%20Free%20Credits-22d3ee?style=flat-square" alt="รวมแหล่งเครดิตฟรีสำหรับ AI Coding"></a>
  <a href="https://github.com/panxunying/ai-coding-welfare/blob/main/README.th.md"><img src="https://img.shields.io/badge/Companion%20Repo-ai--coding--welfare-7c5cff?style=flat-square" alt="คลังข้อมูล ai-coding-welfare"></a>
  <a href="https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.th.md"><img src="https://img.shields.io/badge/Companion%20Ext-Auto%20Check--in-10b981?style=flat-square" alt="ส่วนขยายเช็กอินอัตโนมัติ"></a>
  <a href="I18N.md"><img src="https://img.shields.io/badge/i18n-16%20Languages-f59e0b?style=flat-square" alt="16 ภาษา"></a>
</p>

เครื่องมือสลับหลายบัญชีในเครื่องแบบไร้แพ็กเกจเสริม พร้อมมอนิเตอร์โควตาสด และผู้ช่วยสลับบัญชีอัตโนมัติพร้อมดำเนินเซสชันเดิมต่อสำหรับ **Codex CLI** และ **macOS ChatGPT.app (Codex Desktop)** รองรับ **16 ภาษา** ตรงกับ [**รวมแหล่งเครดิตฟรีสำหรับ AI Coding**](https://github.com/panxunying/ai-coding-welfare/blob/main/README.th.md) (简体中文 / 繁體中文 / English / Español / Português (Brasil) / Deutsch / Français / 日本語 / 한국어 / हिन्दी / العربية / Русский / Українська / Türkçe / ภาษาไทย / Bahasa Indonesia)

ไม่ต้องตั้งรีเวิร์สพร็อกซีในเครื่อง ไม่ต้องเซ็นแอปใหม่ และไม่ต้องติดตั้งแพ็กเกจ Python เสริม (ใช้ไลบรารีมาตรฐานของ Python 3 ล้วนๆ): ยืนยันตัวตนบัญชี ChatGPT Plus / Team / Business แต่ละบัญชีเพียงครั้งเดียวผ่าน OAuth ทางการ ติดตาม **โควตา 5 ชม. / 7 วัน และเวลานับถอยหลังรีเซ็ต** แบบเรียลไทม์ สลับสล็อตได้ด้วยคำสั่งเดียว หรือให้ระบบสลับบัญชีอัตโนมัติและดำเนินบทสนทนาที่ค้างไว้ต่อทันทีเมื่อสล็อตใดใช้โควตาเต็ม

---

## จุดเด่น

- **CLI ไร้แพ็กเกจเสริม (`cx`)**: ใช้ Python 3 stdlib ล้วน + `curl` ของระบบ ใช้งานได้ทันทีโดยไม่ต้องแก้การตั้งค่าพร็อกซีหรือ API กำหนดเองของคุณ
- **แดชบอร์ดโควตาสด 5 ชม. / 7 วัน**: ดึงข้อมูลทุกสล็อตพร้อมกันผ่านเอนด์พอยต์การใช้งานทางการ พร้อม `cx watch` แสดงแดชบอร์ดนับถอยหลังรายวินาที รีเฟรชและสลับสล็อตได้ด้วยปุ่มเดียว
- **เขียนคืน `refresh_token` แบบไม่สูญหาย**: ก่อนสลับ `cx` จะปิด `ChatGPT.app` อย่างปลอดภัย (เว้นแต่ใส่ `-n`) เขียน `refresh_token` ล่าสุดที่ถูกหมุนเวียนจาก `~/.codex/auth.json` กลับเข้าสู่สล็อตเดิม แล้วติดตั้งสล็อตเป้าหมายแบบอะตอมมิก
- **OAuth แบบแยกส่วนในโหมดไม่ระบุตัวตน (`cx add` / `cx login`)**: รัน `codex app-server` ทางการภายใน `CODEX_HOME` ชั่วคราวและเปิดหน้าต่างเบราว์เซอร์ไม่ระบุตัวตน — ไม่รบกวน `ChatGPT.app` ที่กำลังเปิดอยู่หรือคุกกี้เบราว์เซอร์ปกติของคุณ
- **ตัวช่วย RFC 6238 TOTP (2FA) ในตัว**: เลือกเก็บรหัสผ่าน/รหัสลับ TOTP ไว้ในไฟล์ในเครื่องที่ตั้งสิทธิ์ `0600` ได้ กด `e` / `p` / `t` ระหว่างล็อกอินเพื่อคัดลอกอีเมล รหัสผ่าน (ไม่แสดงบนหน้าจอ) หรือรหัส 2FA 6 หลักแบบสดลงคลิปบอร์ด
- **สลับบัญชีอัตโนมัติเมื่อโควตาเต็ม + ดำเนินเซสชันเดิมต่อ**:
  - **CLI (`cx exec`)**: ครอบคำสั่ง `codex exec` เมื่อชนลิมิตการใช้งาน/อัตราคำขอ จะเลือกสล็อตที่เหลือโควตามากที่สุด สลับข้อมูลยืนยันตัวตน และดำเนินงานต่อใน `thread_id` เดิมทันที
  - **บริดจ์ macOS `ChatGPT.app` (ตัวเลือกเสริม)**: เชื่อมต่อเข้ากับ `ChatGPT.app` ผ่านตัวแปรสภาพแวดล้อมทางการ `CODEX_CLI_PATH` ด้วยบริดจ์ JSON-RPC แบบโปร่งใสผ่าน stdio ตรวจจับ `usageLimitExceeded` / `rateLimitExceeded` ที่ยืนยันแล้ว สลับไปยังสล็อตที่ดีที่สุด รีสตาร์ตแอป และส่งข้อความดำเนินงานต่อเข้าสู่ **`threadId` เดิม** โดยตรง

---

## ตัวอย่างผลลัพธ์

```text
$ cx --lang th
   สล็อต แพ็กเกจ ใช้ไป (5 ชม.) รีเซ็ต (5 ชม.)            ใช้ไป (7 วัน)   อีเมล
------------------------------------------------------------------------------------------------
   1    plus   0%           เหลือเต็ม (ยังไม่ใช้)        34% (12/19)   alice@example.com
   2    plus   0%           เหลือเต็ม (ยังไม่ใช้)        16% (12/19)   bob@example.com
   3    plus   100% เต็ม     14:28 (อีก 2 ชม. 15 นาที) 22% (12/19)   charlie@example.com
*  4    team   18%          16:40 (อีก 4 ชม. 27 นาที) 12% (12/20)   team-dev@example.com
------------------------------------------------------------------------------------------------
ใช้งานอยู่: สล็อต 4 | พร้อมใช้ 3/4 | ChatGPT.app: กำลังทำงาน
```

---

## ความต้องการของระบบ

- **Python 3.11+** (รองรับ 3.10 ด้วย; การตรวจสอบ `config.toml` ใช้ `tomllib` ใน stdlib บน 3.11+)
- **Codex CLI** (`codex` ใน `PATH` หรือ `/Applications/ChatGPT.app` บน macOS)
- `curl` (รองรับ `HTTPS_PROXY`/`ALL_PROXY` รวมถึงพร็อกซีระบบ macOS ผ่าน `scutil --proxy`)
- **ระบบปฏิบัติการที่รองรับ**:
  - **macOS**: รองรับครบถ้วนทั้งการสลับ Codex CLI + `ChatGPT.app`, การแจ้งเตือนเดสก์ท็อป และบริดจ์ JSON-RPC สลับบัญชีอัตโนมัติ
  - **Linux**: รองรับครบถ้วนทั้งการสลับ Codex CLI, ตรวจโควตาสด, `cx watch`, `cx add`, `cx exec` และ TOTP (`wl-copy` / `xclip` / `xsel`)

---

## การติดตั้ง

```bash
git clone https://github.com/panxunying/codex-account-switcher.git
cd codex-account-switcher

# 1. ติดตั้งไบนารี CLI และบริดจ์ไปยัง ~/.local/bin
./install.sh

# 2. (ไม่บังคับ, เฉพาะ macOS) ลงทะเบียน LaunchAgent สำหรับ CODEX_CLI_PATH เพื่อสลับบัญชีอัตโนมัติใน ChatGPT.app
./install.sh --enable-desktop-bridge
```

ตรวจสอบให้แน่ใจว่า `~/.local/bin` อยู่ใน `PATH` ของคุณ:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

การถอนการติดตั้ง (ยังคงเก็บสล็อตบัญชีที่บันทึกไว้ใน `~/.codex/accounts/`):

```bash
./uninstall.sh
```

---

## เริ่มต้นใช้งานด่วน

### 1. ลงทะเบียนบัญชี (ทำครั้งเดียวต่อบัญชี)

```bash
# บันทึก ~/.codex/auth.json ที่เข้าสู่ระบบอยู่เป็นสล็อต 1:
cx save 1

# เพิ่มบัญชีอื่น (เปิดหน้าต่าง OAuth โหมดไม่ระบุตัวตนแบบแยกส่วน):
cx add bob@example.com
cx add
```

### 2. ตรวจสอบโควตาและสลับสล็อต

```bash
cx                 # ดึงโควตาสด 5 ชม./7 วัน และเวลารีเซ็ตของทุกสล็อตพร้อมกัน
cx -o              # ดูสถานะออฟไลน์ในเครื่องทันที
cx watch           # แดชบอร์ด TUI นับถอยหลังทุก 1 วิ ([r] รีเฟรช, [b] ดีที่สุด, [1-9] สลับ, [q] ออก)
cx best            # เลือกสล็อตที่ใช้โควตา 5 ชม. (รองลงมา 7 วัน) น้อยที่สุดอัตโนมัติ
cx 2               # สลับไปยังสล็อต 2 (เขียนโทเคนเดิมกลับ + รีสตาร์ต ChatGPT.app)
cx 2 -n            # สลับเฉพาะ ~/.codex/auth.json (ไม่รีสตาร์ต ChatGPT.app)
cx next            # หมุนเวียนไปยังสล็อตถัดไปที่พร้อมใช้งาน
```

### 3. สลับบัญชีอัตโนมัติและดำเนินเซสชันเดิมต่อ

#### โหมด CLI (macOS และ Linux)

```bash
cx exec "รันชุดทดสอบและแก้ไขเทสต์ที่ไม่ผ่านทั้งหมด"
```

#### โหมดเดสก์ท็อป macOS (`ChatGPT.app`)

```bash
./install.sh --enable-desktop-bridge
cx auto on
cx auto reload
cx auto status
```

คุณยังสามารถสั่งสลับบัญชีและดำเนินบทสนทนาเดสก์ท็อปล่าสุดต่อด้วยตนเองได้:

```bash
cx resume               # เลือกสล็อตที่ดีที่สุดและดำเนินเธรดเดสก์ท็อปล่าสุดต่อ
cx resume 2             # สลับไปยังสล็อต 2 แล้วดำเนินงานต่อ
```

---

## การรองรับหลายภาษา

รองรับครบทั้ง 16 ภาษาเช่นเดียวกับ [`ai-coding-welfare`](https://github.com/panxunying/ai-coding-welfare/blob/main/README.th.md) และ [`anyrouter-auto-checkin`](https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.th.md) (ดูรายละเอียดที่ [I18N.md](I18N.md)):

```bash
cx lang th              # บันทึกภาษาไทยเป็นภาษา CLI เริ่มต้น (~/.codex/accounts/lang)
cx lang auto            # ใช้ตามภาษาของระบบ (LC_ALL / LC_MESSAGES / LANG)
cx --lang en            # เปลี่ยนภาษาเฉพาะคำสั่งเดียว (หรือตั้งค่า CX_LANG=th)
```

---

## ความปลอดภัยและความเป็นส่วนตัว

- **จัดเก็บเฉพาะในเครื่อง**: สล็อต ข้อมูลยืนยันตัวตน และบันทึกทั้งหมดเก็บอยู่ใน `~/.codex/accounts/` บนเครื่องของคุณเท่านั้น (ไดเรกทอรี `0700`, ไฟล์ `0600`) พร้อมการเขียนแบบอะตอมมิก (`mkstemp` + `fsync` + `os.replace`) และการล็อกไฟล์ด้วย `flock`
- **ไม่ผ่านเซิร์ฟเวอร์บุคคลที่สาม**: การเชื่อมต่อเครือข่ายส่งตรงไปยังเอนด์พอยต์ทางการของ OpenAI เท่านั้น (`https://chatgpt.com/backend-api/wham/usage` และ OAuth ทางการของ `codex app-server`)
- **ห้ามคอมมิตข้อมูลยืนยันตัวตน**: เก็บ `~/.codex/accounts/` และ `auth.json` ไว้นอกคลัง Git โดย `.gitignore` ป้องกันชื่อไฟล์ข้อมูลลับทั่วไปเป็นค่าเริ่มต้น
- **ไม่รบกวนผู้ให้บริการกำหนดเอง**: หาก `~/.codex/config.toml` ตั้งค่า `model_provider` เป็นค่าอื่นที่ไม่ใช่ `openai` ระบบสลับบัญชีอัตโนมัติบนเดสก์ท็อปจะหยุดทำงานโดยอัตโนมัติ

---

## การรันเทสต์

เทสต์ทั้งหมดทำงานในไดเรกทอรีชั่วคราวแบบแยกส่วนโดยใช้ข้อมูลจำลอง และจะไม่แตะต้อง `~/.codex/` จริงของคุณ:

```bash
python3 -m unittest discover -s tests -v
```

---

## สัญญาอนุญาต

[MIT](LICENSE)
