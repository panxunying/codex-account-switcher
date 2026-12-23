# Codex Account Switcher (`cx`)

[简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · **Deutsch** · [Français](README.fr.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Türkçe](README.tr.md) · [ภาษาไทย](README.th.md) · [Bahasa Indonesia](README.id.md) · [Architecture](docs/ARCHITECTURE.md)

<p>
  <a href="https://ai.6659993.xyz/"><img src="https://img.shields.io/badge/Tokenhub%20FREE-Forum-ff9900?style=flat-square" alt="Tokenhub FREE Forum"></a>
  <a href="https://panxunying.github.io/ai-coding-welfare/de/"><img src="https://img.shields.io/badge/Directory-AI%20Coding%20Free%20Credits-22d3ee?style=flat-square" alt="AI Coding Free Credits Directory"></a>
  <a href="https://github.com/panxunying/ai-coding-welfare/blob/main/README.de.md"><img src="https://img.shields.io/badge/Companion%20Repo-ai--coding--welfare-7c5cff?style=flat-square" alt="ai-coding-welfare repository"></a>
  <a href="https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.de.md"><img src="https://img.shields.io/badge/Companion%20Ext-Auto%20Check--in-10b981?style=flat-square" alt="Auto Check-in Extension"></a>
  <a href="I18N.md"><img src="https://img.shields.io/badge/i18n-16%20Languages-f59e0b?style=flat-square" alt="16 Languages"></a>
</p>

Abhängigkeitsfreier lokaler Multi-Account-Umschalter, Live-Kontingent-Monitor und automatischer Failover-/Sitzungsfortsetzungs-Assistent für **Codex CLI** und **macOS ChatGPT.app (Codex Desktop)** — lokalisiert in **16 Sprachen** passend zum [**AI Coding Free Credits Directory**](https://github.com/panxunying/ai-coding-welfare/blob/main/README.de.md) (简体中文 / 繁體中文 / English / Español / Português (Brasil) / Deutsch / Français / 日本語 / 한국어 / हिन्दी / العربية / Русский / Українська / Türkçe / ภาษาไทย / Bahasa Indonesia).

Kein lokaler Reverse-Proxy, kein Neu-Signieren von Apps und keine externen Python-Abhängigkeiten (reine Python-3-Standardbibliothek): Melde jedes ChatGPT Plus / Team / Business-Konto einmalig per offiziellem OAuth an, überwache **5h-/7d-Kontingente und Reset-Countdowns in Echtzeit**, wechsle Slots mit einem Befehl oder schalte bei erreichtem Limit automatisch um und arbeite im **selben Thread** weiter.

---

## Hauptfunktionen

- **Abhängigkeitsfreie CLI (`cx`)**: Reine Python-3-Standardbibliothek + System-`curl`. Funktioniert sofort, ohne Proxy- oder API-Konfigurationen zu verändern.
- **Live-5h-/7d-Kontingent-Dashboard**: Fragt alle Slots parallel über den offiziellen Usage-Endpunkt ab; `cx watch` bietet ein sekundengenaues Countdown-Board mit Ein-Tasten-Aktualisierung und Slot-Wechsel.
- **Verlustfreies `refresh_token`-Zurückschreiben**: Beendet `ChatGPT.app` vor dem Wechsel sicher (sofern `-n` nicht gesetzt ist), schreibt ein rotiertes `refresh_token` aus `~/.codex/auth.json` zurück in seinen Slot und installiert den Ziel-Slot atomar.
- **Isoliertes Inkognito-OAuth (`cx add` / `cx login`)**: Startet den offiziellen `codex app-server` in einem temporären `CODEX_HOME` und öffnet ein Inkognito-Fenster — ohne laufende `ChatGPT.app`-Sitzungen oder reguläre Browser-Cookies zu beeinflussen.
- **Integrierter RFC-6238-TOTP-(2FA)-Helfer**: Speichert optional Zugangsdaten/2FA-Schlüssel lokal mit `0600`-Rechten; während der Anmeldung kopieren `e` / `p` / `t` E-Mail, Passwort (ohne Echo) oder den 6-stelligen Live-Code in die Zwischenablage.
- **Automatisches Failover + Fortsetzung im selben Thread**:
  - **CLI (`cx exec`)**: Kapselt `codex exec`; bei Nutzungslimit wird automatisch der Slot mit dem größten Spielraum gewählt und dieselbe `thread_id` fortgesetzt.
  - **macOS `ChatGPT.app`-Bridge (Optional)**: Klinkt sich über die offizielle Umgebungsvariable `CODEX_CLI_PATH` als transparente JSON-RPC-Bridge ein, prüft echte Limit-Erschöpfung, wechselt zum besten Slot, startet die App neu und führt direkt dieselbe `threadId` fort.

---

## Beispielausgabe

```text
$ cx --lang de
   Slot Tarif 5h Gen.   5h Reset             7d Gen.       E-Mail
------------------------------------------------------------------------------------------------
   1    plus  0%        Voll (bereit)        34% (12/19)   alice@example.com
   2    plus  0%        Voll (bereit)        16% (12/19)   bob@example.com
   3    plus  100% Voll 14:28 (in 2h15m)     22% (12/19)   charlie@example.com
*  4    team  18%       16:40 (in 4h27m)     12% (12/20)   team-dev@example.com
------------------------------------------------------------------------------------------------
Aktiv: Slot 4 | Verfügbar 3/4 | ChatGPT.app: Aktiv
```

---

## Voraussetzungen

- **Python 3.11+** (3.10 funktioniert ebenfalls; `config.toml`-Prüfungen nutzen `tomllib` ab 3.11+)
- **Codex CLI** (`codex` im `PATH` oder `/Applications/ChatGPT.app` unter macOS)
- `curl` (liest `HTTPS_PROXY`/`ALL_PROXY` sowie den macOS-Systemproxy via `scutil --proxy`)
- **Unterstützte Systeme**:
  - **macOS**: Volle Unterstützung für Codex CLI + `ChatGPT.app`-Wechsel, Systembenachrichtigungen und JSON-RPC-Auto-Failover-Bridge
  - **Linux**: Volle Unterstützung für Codex CLI, Live-Kontingentabfragen, `cx watch`, `cx add`, `cx exec` und TOTP (`wl-copy` / `xclip` / `xsel`)

---

## Installation

```bash
git clone https://github.com/panxunying/codex-account-switcher.git
cd codex-account-switcher

# 1. CLI und Bridge-Dateien in ~/.local/bin installieren
./install.sh

# 2. (Optional, nur macOS) CODEX_CLI_PATH-LaunchAgent für ChatGPT.app-Auto-Failover registrieren
./install.sh --enable-desktop-bridge
```

Stelle sicher, dass `~/.local/bin` in deinem `PATH` liegt:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

Deinstallation (gespeicherte Slots unter `~/.codex/accounts/` bleiben erhalten):

```bash
./uninstall.sh
```

---

## Schnellstart

### 1. Konten einrichten (einmal pro Konto)

```bash
# Aktuell angemeldete ~/.codex/auth.json als Slot 1 speichern:
cx save 1

# Weitere Konten hinzufügen (startet isoliertes Inkognito-OAuth):
cx add bob@example.com
cx add
```

### 2. Kontingente prüfen & Slots wechseln

```bash
cx                 # Parallele Live-Abfrage der 5h-/7d-Kontingente und Reset-Zeiten
cx -o              # Sofortige Offline-Statusansicht
cx watch           # Live-1s-Countdown-Board ([r] Aktual., [b] Bester, [1-9] Wechsel, [q] Beenden)
cx best            # Automatisch zum Slot mit niedrigster 5h- (dann 7d-) Auslastung wechseln
cx 2               # Zu Slot 2 wechseln (altes Token sichern + ChatGPT.app neu starten)
cx 2 -n            # Nur ~/.codex/auth.json wechseln (ChatGPT.app nicht neu starten)
cx next            # Zum nächsten bereiten Slot rotieren
```

### 3. Automatisches Failover & Fortsetzung im selben Thread

#### CLI-Modus (macOS & Linux)

```bash
cx exec "Alle fehlgeschlagenen Unit-Tests beheben"
```

#### macOS Desktop-Modus (`ChatGPT.app`)

```bash
./install.sh --enable-desktop-bridge
cx auto on
cx auto reload
cx auto status
```

Manueller Wechsel mit automatischer Fortsetzung des letzten Desktop-Gesprächs:

```bash
cx resume               # Besten Slot wählen und letzten Thread fortsetzen
cx resume 2             # Zu Slot 2 wechseln und fortsetzen
```

---

## Mehrsprachigkeit (16 Sprachen)

Passend zur 16-Sprachen-Lokalisierung von [`ai-coding-welfare`](https://github.com/panxunying/ai-coding-welfare/blob/main/README.de.md) und [`anyrouter-auto-checkin`](https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.de.md) (Details in [I18N.md](I18N.md)):

```bash
cx lang de              # Deutsch dauerhaft als CLI-Sprache speichern (~/.codex/accounts/lang)
cx lang auto            # Systemsprache automatisch erkennen (LC_ALL / LC_MESSAGES / LANG)
cx --lang en            # Sprache für einen einzelnen Aufruf überschreiben (oder CX_LANG=de)
```

---

## Sicherheit & Datenschutz

- **Rein lokale Speicherung**: Alle Slots, Zugangsdaten und Protokolle bleiben ausschließlich lokal in `~/.codex/accounts/` (`0700`-Verzeichnis, `0600`-Dateien) mit atomarem Schreiben und `flock`-Sperre.
- **Keine Drittserver**: Netzwerkaufrufe gehen ausschließlich an offizielle OpenAI-Endpunkte (`https://chatgpt.com/backend-api/wham/usage` und offizielles `codex app-server` OAuth).
- **Zugangsdaten niemals committen**: Halte `~/.codex/accounts/` und `auth.json` außerhalb von Git-Repositories.
- **Keine Störung benutzerdefinierter Provider**: Ist in `~/.codex/config.toml` ein anderer `model_provider` als `openai` gesetzt, bleibt das Desktop-Auto-Failover automatisch inaktiv.

---

## Tests ausführen

```bash
python3 -m unittest discover -s tests -v
```

---

## Lizenz

[MIT](LICENSE)
