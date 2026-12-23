# Codex Account Switcher (`cx`)

[简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [Español](README.es.md) · **Português (Brasil)** · [Deutsch](README.de.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Türkçe](README.tr.md) · [ภาษาไทย](README.th.md) · [Bahasa Indonesia](README.id.md) · [Architecture](docs/ARCHITECTURE.md)

<p>
  <a href="https://ai.6659993.xyz/"><img src="https://img.shields.io/badge/Tokenhub%20FREE-F%C3%B3rum-ff9900?style=flat-square" alt="Fórum Tokenhub FREE"></a>
  <a href="https://panxunying.github.io/ai-coding-welfare/pt-BR/"><img src="https://img.shields.io/badge/Directory-AI%20Coding%20Free%20Credits-22d3ee?style=flat-square" alt="AI Coding Free Credits Directory"></a>
  <a href="https://github.com/panxunying/ai-coding-welfare/blob/main/README.pt-BR.md"><img src="https://img.shields.io/badge/Companion%20Repo-ai--coding--welfare-7c5cff?style=flat-square" alt="ai-coding-welfare repository"></a>
  <a href="https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.pt-BR.md"><img src="https://img.shields.io/badge/Companion%20Ext-Auto%20Check--in-10b981?style=flat-square" alt="Auto Check-in Extension"></a>
  <a href="I18N.md"><img src="https://img.shields.io/badge/i18n-16%20Languages-f59e0b?style=flat-square" alt="16 Languages"></a>
</p>

Alternador local multi-contas sem dependências, monitor de cotas em tempo real e assistente de failover/retomada automática de sessão para **Codex CLI** e **macOS ChatGPT.app (Codex Desktop)**, com suporte a **16 idiomas** alinhado ao [**AI Coding Free Credits Directory**](https://github.com/panxunying/ai-coding-welfare/blob/main/README.pt-BR.md) (简体中文 / 繁體中文 / English / Español / Português (Brasil) / Deutsch / Français / 日本語 / 한국어 / हिन्दी / العربية / Русский / Українська / Türkçe / ภาษาไทย / Bahasa Indonesia).

Sem proxy reverso local, sem reassinar aplicativos e sem dependências Python de terceiros (apenas biblioteca padrão do Python 3): autentique cada conta ChatGPT Plus / Team / Business uma única vez via OAuth oficial, acompanhe as **cotas de 5h / 7d e contagens regressivas em tempo real**, troque de slot com um comando ou faça failover automático continuando exatamente na **mesma conversa** quando o limite acabar.

---

## Principais Recursos

- **CLI sem dependências (`cx`)**: Biblioteca padrão do Python 3 + `curl` do sistema. Funciona direto sem alterar seu proxy ou configurações de API customizadas.
- **Painel ao Vivo de Cotas 5h / 7d**: Consulta todos os slots em paralelo no endpoint oficial de uso; `cx watch` exibe um painel com contagem regressiva a cada segundo e atalhos de uma tecla para atualizar e alternar slots.
- **Gravação sem perdas de `refresh_token`**: Antes de trocar, encerra o `ChatGPT.app` com segurança (a menos que `-n` seja passado), salva de volta o `refresh_token` mais recente do `~/.codex/auth.json` no slot original e grava o slot de destino de forma atômica.
- **OAuth em Janela Anônima Isolada (`cx add` / `cx login`)**: Inicia o `codex app-server` oficial dentro de um `CODEX_HOME` temporário e abre uma janela anônima — sem afetar seu `ChatGPT.app` atual nem os cookies do navegador normal.
- **Assistente TOTP (2FA) RFC 6238 integrado**: Armazene opcionalmente e-mail/senha/segredo 2FA em arquivo local com permissão `0600`; pressione `e` / `p` / `t` durante o login para copiar direto para a área de transferência.
- **Failover Automático + Retomada na Mesma Sessão**:
  - **CLI (`cx exec`)**: Envolve `codex exec`; ao atingir limite de uso/taxa, escolhe automaticamente o slot com maior folga, troca as credenciais e retoma o mesmo `thread_id`.
  - **Ponte macOS `ChatGPT.app` (Opcional)**: Conecta-se via variável oficial `CODEX_CLI_PATH` usando uma ponte JSON-RPC transparente; ao confirmar esgotamento da cota, troca para o melhor slot, reinicia o app e injeta a continuação diretamente no **mesmo `threadId`**.

---

## Exemplo de Saída

```text
$ cx --lang pt-BR
   Slot Plano Uso 5h     Reset 5h             Uso 7d        E-mail
------------------------------------------------------------------------------------------------
   1    plus  0%         Cheio (livre)        34% (12/19)   alice@example.com
   2    plus  0%         Cheio (livre)        16% (12/19)   bob@example.com
   3    plus  100% Cheio 14:28 (em 2h15m)     22% (12/19)   charlie@example.com
*  4    team  18%        16:40 (em 4h27m)     12% (12/20)   team-dev@example.com
------------------------------------------------------------------------------------------------
Ativo: Slot 4 | Disponíveis 3/4 | ChatGPT.app: Em execução
```

---

## Requisitos

- **Python 3.11+** (3.10 também funciona; verificações em `config.toml` usam `tomllib` no 3.11+)
- **Codex CLI** (`codex` no `PATH` ou `/Applications/ChatGPT.app` no macOS)
- `curl` (lê `HTTPS_PROXY`/`ALL_PROXY` e o proxy do sistema no macOS via `scutil --proxy`)
- **Sistemas suportados**:
  - **macOS**: Suporte completo ao Codex CLI + troca do `ChatGPT.app`, notificações do sistema e ponte JSON-RPC de failover automático
  - **Linux**: Suporte completo para Codex CLI, consulta de cotas ao vivo, `cx watch`, `cx add`, `cx exec` e TOTP (`wl-copy` / `xclip` / `xsel`)

---

## Instalação

```bash
git clone https://github.com/panxunying/codex-account-switcher.git
cd codex-account-switcher

# 1. Instalar a CLI e os scripts em ~/.local/bin
./install.sh

# 2. (Opcional, apenas macOS) Registrar LaunchAgent CODEX_CLI_PATH para failover no ChatGPT.app
./install.sh --enable-desktop-bridge
```

Garanta que `~/.local/bin` esteja no seu `PATH`:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

Para desinstalar (mantém os slots salvos em `~/.codex/accounts/`):

```bash
./uninstall.sh
```

---

## Início Rápido

### 1. Cadastrar Contas (uma vez por conta)

```bash
# Salvar o ~/.codex/auth.json já conectado como slot 1:
cx save 1

# Adicionar mais contas (abre OAuth isolado em janela anônima):
cx add bob@example.com
cx add
```

### 2. Ver Cotas e Trocar de Slot

```bash
cx                 # Consultar cotas 5h/7d ao vivo e horários de reset em paralelo
cx -o              # Visualização offline instantânea
cx watch           # Painel ao vivo 1s ([r] atualizar, [b] melhor, [1-9] trocar, [q] sair)
cx best            # Escolher automaticamente o slot com menor uso em 5h (desempate 7d)
cx 2               # Trocar para o slot 2 (salva token antigo + reinicia ChatGPT.app)
cx 2 -n            # Trocar apenas ~/.codex/auth.json (sem reiniciar ChatGPT.app)
cx next            # Rotacionar para o próximo slot pronto
```

### 3. Failover Automático e Retomada na Mesma Sessão

#### Modo CLI (macOS e Linux)

```bash
cx exec "Corrija todos os testes unitários falhando"
```

#### Modo Desktop macOS (`ChatGPT.app`)

```bash
./install.sh --enable-desktop-bridge
cx auto on
cx auto reload
cx auto status
```

Também é possível trocar manualmente e continuar a conversa desktop mais recente:

```bash
cx resume               # Escolher o melhor slot e retomar a última conversa
cx resume 2             # Trocar para o slot 2 e retomar
```

---

## Suporte a 16 Idiomas

Alinhado ao escopo de 16 idiomas de [`ai-coding-welfare`](https://github.com/panxunying/ai-coding-welfare/blob/main/README.pt-BR.md) e [`anyrouter-auto-checkin`](https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.pt-BR.md) (detalhes em [I18N.md](I18N.md)):

```bash
cx lang pt-BR           # Definir Português (Brasil) como idioma padrão (~/.codex/accounts/lang)
cx lang auto            # Seguir o idioma do sistema (LC_ALL / LC_MESSAGES / LANG)
cx --lang en            # Sobrescrever o idioma em um comando (ou definir CX_LANG=pt-BR)
```

---

## Segurança e Privacidade

- **Armazenamento 100% local**: Slots, credenciais e logs ficam exclusivamente em `~/.codex/accounts/` (diretório `0700`, arquivos `0600`) com gravação atômica (`mkstemp` + `fsync` + `os.replace`) e bloqueio `flock`.
- **Sem servidores de terceiros**: Chamadas de rede vão somente aos endpoints oficiais da OpenAI (`https://chatgpt.com/backend-api/wham/usage` e `codex app-server` OAuth oficial).
- **Nunca faça commit de credenciais**: Mantenha `~/.codex/accounts/` e `auth.json` fora de repositórios Git.
- **Sem interferência**: Se `~/.codex/config.toml` definir um `model_provider` customizado (diferente de `openai`), o failover automático desktop é ignorado automaticamente.

---

## Testes

```bash
python3 -m unittest discover -s tests -v
```

---

## Licença

[MIT](LICENSE)
