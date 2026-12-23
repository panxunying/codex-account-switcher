# Codex Account Switcher (`cx`)

[简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Deutsch](README.de.md) · **Français** · [日本語](README.ja.md) · [한국어](README.ko.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Türkçe](README.tr.md) · [ภาษาไทย](README.th.md) · [Bahasa Indonesia](README.id.md) · [Architecture](docs/ARCHITECTURE.md)

<p>
  <a href="https://ai.6659993.xyz/"><img src="https://img.shields.io/badge/Tokenhub%20FREE-Forum-ff9900?style=flat-square" alt="Forum Tokenhub FREE"></a>
  <a href="https://panxunying.github.io/ai-coding-welfare/fr/"><img src="https://img.shields.io/badge/R%C3%A9pertoire-AI%20Coding%20Free%20Credits-22d3ee?style=flat-square" alt="Répertoire de crédits gratuits pour AI Coding"></a>
  <a href="https://github.com/panxunying/ai-coding-welfare/blob/main/README.fr.md"><img src="https://img.shields.io/badge/D%C3%A9p%C3%B4t%20Principal-ai--coding--welfare-7c5cff?style=flat-square" alt="Dépôt ai-coding-welfare"></a>
  <a href="https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.fr.md"><img src="https://img.shields.io/badge/Extension-Auto%20Check--in-10b981?style=flat-square" alt="Extension Auto Check-in"></a>
  <a href="I18N.md"><img src="https://img.shields.io/badge/i18n-16%20Languages-f59e0b?style=flat-square" alt="16 langues"></a>
</p>

Gestionnaire local multicompte sans dépendance, moniteur de quotas en temps réel et assistant de bascule automatique avec reprise de session pour **Codex CLI** et **macOS ChatGPT.app (Codex Desktop)**, localisé en **16 langues** en cohérence avec le [**Répertoire de crédits gratuits pour AI Coding**](https://github.com/panxunying/ai-coding-welfare/blob/main/README.fr.md) (简体中文 / 繁體中文 / English / Español / Português (Brasil) / Deutsch / Français / 日本語 / 한국어 / हिन्दी / العربية / Русский / Українська / Türkçe / ภาษาไทย / Bahasa Indonesia).

Sans proxy inverse local, sans re-signature d'application et sans dépendance Python tierce (bibliothèque standard Python 3 pure) : authentifiez chaque compte ChatGPT Plus / Team / Business une seule fois via OAuth officiel, suivez vos **quotas 5h / 7j et comptes à rebours de réinitialisation en direct**, changez de slot en une commande ou basculez automatiquement et reprenez votre conversation interrompue dès qu'un slot atteint sa limite d'utilisation.

---

## Points forts

- **CLI sans dépendance (`cx`)** : bibliothèque standard Python 3 pure + `curl` système. Prêt à l'emploi sans modifier votre proxy ni votre configuration API personnalisée.
- **Tableau de bord en direct des quotas 5h / 7j** : interroge tous les slots en parallèle via l'endpoint officiel d'usage ; `cx watch` offre un compte à rebours seconde par seconde avec actualisation et changement de slot en une touche.
- **Réécriture sans perte de `refresh_token`** : avant de basculer, `cx` ferme proprement `ChatGPT.app` (sauf avec `-n`), réécrit tout `refresh_token` renouvelé de `~/.codex/auth.json` vers son slot d'origine et installe le slot cible de manière atomique.
- **OAuth isolé en navigation privée (`cx add` / `cx login`)** : lance le `codex app-server` officiel dans un `CODEX_HOME` temporaire et ouvre une fenêtre privée — aucune interférence avec votre `ChatGPT.app` en cours d'exécution ni avec les cookies de votre navigateur habituel.
- **Assistant RFC 6238 TOTP (2FA) intégré** : stocke optionnellement identifiants et secrets TOTP dans des fichiers locaux protégés en `0600` ; appuyez sur `e` / `p` / `t` pendant la connexion pour copier e-mail, mot de passe (jamais affiché) ou code 2FA à 6 chiffres dans le presse-papiers.
- **Bascule automatique sur quota + reprise dans la même session** :
  - **CLI (`cx exec`)** : encapsule `codex exec` ; dès qu'une limite d'usage ou de débit survient, sélectionne automatiquement le slot disposant de la plus grande marge, bascule les identifiants et reprend exactement le même `thread_id`.
  - **Pont macOS `ChatGPT.app` (Optionnel)** : s'intègre à `ChatGPT.app` via la variable d'environnement officielle `CODEX_CLI_PATH` grâce à un pont JSON-RPC stdio transparent. Détecte `usageLimitExceeded` / `rateLimitExceeded` vérifié, bascule sur le meilleur slot disponible, redémarre l'app et injecte un tour de continuation directement dans le **même `threadId`**.

---

## Exemple de sortie

```text
$ cx --lang fr
   Slot Offre Util. 5h   Reset 5h             Util. 7j      E-mail
------------------------------------------------------------------------------------------------
   1    plus  0%         Quota intact         34% (12/19)   alice@example.com
   2    plus  0%         Quota intact         16% (12/19)   bob@example.com
   3    plus  100% Plein 14:28 (dans 2h15m)   22% (12/19)   charlie@example.com
*  4    team  18%        16:40 (dans 4h27m)   12% (12/20)   team-dev@example.com
------------------------------------------------------------------------------------------------
Actif : Slot 4 | Disponibles 3/4 | ChatGPT.app : Actif
```

---

## Prérequis

- **Python 3.11+** (3.10 fonctionne aussi ; la vérification de `config.toml` utilise `tomllib` de la bibliothèque standard à partir de 3.11)
- **Codex CLI** (`codex` dans le `PATH`, ou `/Applications/ChatGPT.app` sur macOS)
- `curl` (lit `HTTPS_PROXY`/`ALL_PROXY`, ainsi que le proxy système macOS via `scutil --proxy`)
- **Systèmes pris en charge** :
  - **macOS** : prise en charge complète de Codex CLI + bascule `ChatGPT.app`, notifications bureau et pont JSON-RPC de bascule automatique
  - **Linux** : prise en charge complète de la bascule Codex CLI, requêtes de quotas en direct, `cx watch`, `cx add`, `cx exec` et TOTP (`wl-copy` / `xclip` / `xsel`)

---

## Installation

```bash
git clone https://github.com/panxunying/codex-account-switcher.git
cd codex-account-switcher

# 1. Installer la CLI et les binaires du pont dans ~/.local/bin
./install.sh

# 2. (Optionnel, macOS uniquement) Enregistrer le LaunchAgent CODEX_CLI_PATH pour la bascule auto dans ChatGPT.app
./install.sh --enable-desktop-bridge
```

Assurez-vous que `~/.local/bin` figure dans votre `PATH` :

```bash
export PATH="$HOME/.local/bin:$PATH"
```

Désinstallation (conserve vos slots enregistrés dans `~/.codex/accounts/`) :

```bash
./uninstall.sh
```

---

## Démarrage rapide

### 1. Enregistrer les comptes (une fois par compte)

```bash
# Enregistrer le ~/.codex/auth.json actuellement connecté en tant que slot 1 :
cx save 1

# Ajouter d'autres comptes (lance un OAuth isolé en navigation privée) :
cx add bob@example.com
cx add
```

### 2. Inspecter les quotas et changer de slot

```bash
cx                 # Quotas 5h/7j en direct et heures de reset en parallèle
cx -o              # Vue instantanée hors ligne
cx watch           # TUI avec compte à rebours 1s ([r] actualiser, [b] meilleur, [1-9] changer, [q] quitter)
cx best            # Choisir automatiquement le slot avec la plus faible utilisation 5h (puis 7j)
cx 2               # Basculer sur le slot 2 (sauvegarde ancien jeton + redémarrage ChatGPT.app)
cx 2 -n            # Mettre à jour ~/.codex/auth.json seul (sans redémarrer ChatGPT.app)
cx next            # Passer au slot prêt suivant
```

### 3. Bascule automatique et reprise dans la même session

#### Mode CLI (macOS et Linux)

```bash
cx exec "Exécute la suite de tests et corrige tous les tests en échec"
```

#### Mode bureau macOS (`ChatGPT.app`)

```bash
./install.sh --enable-desktop-bridge
cx auto on
cx auto reload
cx auto status
```

Vous pouvez aussi déclencher manuellement une bascule avec reprise sur la dernière conversation bureau :

```bash
cx resume               # Choisir le meilleur slot et reprendre le dernier fil bureau
cx resume 2             # Basculer sur le slot 2 et reprendre
```

---

## Prise en charge multilingue (16 langues)

Alignée sur la couverture en 16 langues de [`ai-coding-welfare`](https://github.com/panxunying/ai-coding-welfare/blob/main/README.fr.md) et [`anyrouter-auto-checkin`](https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.fr.md) (voir [I18N.md](I18N.md)) :

```bash
cx lang fr              # Définir le français comme langue CLI par défaut (~/.codex/accounts/lang)
cx lang auto            # Suivre la locale système (LC_ALL / LC_MESSAGES / LANG)
cx --lang es            # Remplacer la langue pour une commande (ou définir CX_LANG=fr)
```

---

## Sécurité et confidentialité

- **Stockage strictement local** : tous les slots, identifiants et journaux restent exclusivement en local dans `~/.codex/accounts/` (répertoire `0700`, fichiers `0600`) avec écritures atomiques (`mkstemp` + `fsync` + `os.replace`) et verrouillage `flock`.
- **Aucun serveur tiers** : les appels réseau s'adressent exclusivement aux endpoints officiels d'OpenAI (`https://chatgpt.com/backend-api/wham/usage` et OAuth officiel `codex app-server`).
- **Ne publiez jamais vos identifiants** : gardez `~/.codex/accounts/` et `auth.json` hors de tout dépôt Git. `.gitignore` bloque par défaut les noms de fichiers d'identifiants courants.
- **Non-interférence** : si `~/.codex/config.toml` définit un `model_provider` personnalisé (autre que `openai`), la bascule automatique bureau se met automatiquement en retrait.

---

## Exécuter les tests

Tous les tests s'exécutent dans des répertoires temporaires isolés avec des données factices et ne touchent jamais votre vrai `~/.codex/` :

```bash
python3 -m unittest discover -s tests -v
```

---

## Licence

[MIT](LICENSE)
