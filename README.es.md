# Codex Account Switcher (`cx`)

[简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · **Español** · [Português (Brasil)](README.pt-BR.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Türkçe](README.tr.md) · [ภาษาไทย](README.th.md) · [Bahasa Indonesia](README.id.md) · [Arquitectura](docs/ARCHITECTURE.md)

<p>
  <a href="https://ai.6659993.xyz/"><img src="https://img.shields.io/badge/Tokenhub%20FREE-Foro-ff9900?style=flat-square" alt="Foro Tokenhub FREE"></a>
  <a href="https://panxunying.github.io/ai-coding-welfare/es/"><img src="https://img.shields.io/badge/Directorio-AI%20Coding%20Free%20Credits-22d3ee?style=flat-square" alt="Directorio de créditos gratuitos para AI Coding"></a>
  <a href="https://github.com/panxunying/ai-coding-welfare/blob/main/README.es.md"><img src="https://img.shields.io/badge/Repo%20Principal-ai--coding--welfare-7c5cff?style=flat-square" alt="Repositorio ai-coding-welfare"></a>
  <a href="https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.es.md"><img src="https://img.shields.io/badge/Extensi%C3%B3n-Auto%20Check--in-10b981?style=flat-square" alt="Extensión Auto Check-in"></a>
  <a href="I18N.md"><img src="https://img.shields.io/badge/i18n-16%20Languages-f59e0b?style=flat-square" alt="16 idiomas"></a>
</p>

Gestor local multicuenta sin dependencias, monitor de cuotas en tiempo real y asistente de conmutación automática con reanudación de sesión para **Codex CLI** y **macOS ChatGPT.app (Codex Desktop)**, localizado en **16 idiomas** en línea con el [**Directorio de créditos gratuitos para AI Coding**](https://github.com/panxunying/ai-coding-welfare/blob/main/README.es.md) (简体中文 / 繁體中文 / English / Español / Português (Brasil) / Deutsch / Français / 日本語 / 한국어 / हिन्दी / العربية / Русский / Українська / Türkçe / ภาษาไทย / Bahasa Indonesia).

Sin proxy inverso local, sin volver a firmar aplicaciones y sin dependencias externas de Python (biblioteca estándar pura de Python 3): autentica cada cuenta de ChatGPT Plus / Team / Business una sola vez mediante OAuth oficial, supervisa **cuotas de 5h / 7d y cuentas atrás de reinicio en tiempo real**, cambia de slot con un comando o conmuta automáticamente y continúa tu conversación interrumpida cuando un slot alcance su límite de uso.

---

## Aspectos destacados

- **CLI sin dependencias (`cx`)**: Biblioteca estándar pura de Python 3 + `curl` del sistema. Funciona de inmediato sin tocar tu proxy ni tu configuración personalizada de API.
- **Panel de cuotas 5h / 7d en vivo**: Consulta todos los slots en paralelo a través del endpoint oficial de uso; `cx watch` ofrece un panel con cuenta atrás segundo a segundo, actualización con una tecla y cambio rápido de slot.
- **Guardado sin pérdidas de `refresh_token`**: Antes de cambiar, `cx` cierra `ChatGPT.app` de forma segura (salvo que pases `-n`), escribe de vuelta cualquier `refresh_token` rotado desde `~/.codex/auth.json` en su slot correspondiente e instala de forma atómica el slot destino.
- **OAuth aislado en incógnito (`cx add` / `cx login`)**: Inicia el `codex app-server` oficial dentro de un `CODEX_HOME` temporal y abre una ventana de incógnito: sin interferencias con tu `ChatGPT.app` en ejecución ni con las cookies de tu navegador habitual.
- **Asistente RFC 6238 TOTP (2FA) integrado**: Guarda opcionalmente credenciales y secretos TOTP en archivos locales con permisos `0600`; pulsa `e` / `p` / `t` durante el inicio de sesión para copiar correo, contraseña (nunca mostrada en pantalla) o códigos 2FA en vivo de 6 dígitos al portapapeles.
- **Conmutación automática por cuota + reanudación en la misma sesión**:
  - **CLI (`cx exec`)**: Envuelve `codex exec`; al alcanzar un límite de uso o tasa, elige automáticamente el slot con mayor margen, cambia credenciales y reanuda exactamente el mismo `thread_id`.
  - **Puente para macOS `ChatGPT.app` (Opcional)**: Se acopla a `ChatGPT.app` mediante la variable de entorno oficial `CODEX_CLI_PATH` usando un puente JSON-RPC transparente por stdio. Detecta `usageLimitExceeded` / `rateLimitExceeded` verificado, cambia al mejor slot disponible, reinicia la app e inyecta un turno de continuación directamente en el **mismo `threadId`**.

---

## Ejemplo de salida

```text
$ cx --lang es
   Slot Plan  Uso 5h     Reinicio 5h          Uso 7d        Correo
------------------------------------------------------------------------------------------------
   1    plus  0%         Cuota intacta        34% (12/19)   alice@example.com
   2    plus  0%         Cuota intacta        16% (12/19)   bob@example.com
   3    plus  100% Lleno 14:28 (en 2h15m)     22% (12/19)   charlie@example.com
*  4    team  18%        16:40 (en 4h27m)     12% (12/20)   team-dev@example.com
------------------------------------------------------------------------------------------------
Activo: Slot 4 | Disponibles 3/4 | ChatGPT.app: Activo
```

---

## Requisitos

- **Python 3.11+** (también funciona con 3.10; la comprobación de `config.toml` usa `tomllib` de la biblioteca estándar en 3.11+)
- **Codex CLI** (`codex` en el `PATH`, o `/Applications/ChatGPT.app` en macOS)
- `curl` (lee `HTTPS_PROXY`/`ALL_PROXY`, además del proxy del sistema de macOS vía `scutil --proxy`)
- **Sistemas compatibles**:
  - **macOS**: Soporte completo para Codex CLI + cambio de cuenta en `ChatGPT.app`, notificaciones de escritorio y puente JSON-RPC de conmutación automática
  - **Linux**: Soporte completo para cambio de cuenta en Codex CLI, consultas de cuota en vivo, `cx watch`, `cx add`, `cx exec` y TOTP (`wl-copy` / `xclip` / `xsel`)

---

## Instalación

```bash
git clone https://github.com/panxunying/codex-account-switcher.git
cd codex-account-switcher

# 1. Instalar la CLI y los binarios del puente en ~/.local/bin
./install.sh

# 2. (Opcional, solo macOS) Registrar el LaunchAgent CODEX_CLI_PATH para conmutación automática en ChatGPT.app
./install.sh --enable-desktop-bridge
```

Asegúrate de que `~/.local/bin` esté en tu `PATH`:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

Desinstalación (conserva tus slots guardados en `~/.codex/accounts/`):

```bash
./uninstall.sh
```

---

## Inicio rápido

### 1. Registrar cuentas (una sola vez por cuenta)

```bash
# Guardar tu ~/.codex/auth.json actual (con sesión iniciada) como slot 1:
cx save 1

# Añadir más cuentas (inicia OAuth aislado en ventana de incógnito):
cx add bob@example.com
cx add
```

### 2. Consultar cuotas y cambiar de slot

```bash
cx                 # Cuotas en vivo de 5h/7d y horas de reinicio en paralelo
cx -o              # Vista instantánea del estado sin conexión
cx watch           # Panel TUI con cuenta atrás de 1s ([r] actualizar, [b] mejor, [1-9] cambiar, [q] salir)
cx best            # Elegir automáticamente el slot con menor uso de 5h (y luego 7d)
cx 2               # Cambiar al slot 2 (guardar token anterior + reiniciar ChatGPT.app)
cx 2 -n            # Cambiar solo ~/.codex/auth.json (sin reiniciar ChatGPT.app)
cx next            # Rotar al siguiente slot listo
```

### 3. Conmutación automática y reanudación en la misma sesión

#### Modo CLI (macOS y Linux)

```bash
cx exec "Ejecuta la suite de pruebas y corrige todos los tests fallidos"
```

#### Modo escritorio en macOS (`ChatGPT.app`)

```bash
./install.sh --enable-desktop-bridge
cx auto on
cx auto reload
cx auto status
```

También puedes lanzar un cambio y reanudación manual en la última conversación de escritorio:

```bash
cx resume               # Elegir el mejor slot y reanudar el último hilo de escritorio
cx resume 2             # Cambiar al slot 2 y reanudar
```

---

## Soporte multilingüe (16 idiomas)

Alineado con el alcance de 16 idiomas de [`ai-coding-welfare`](https://github.com/panxunying/ai-coding-welfare/blob/main/README.es.md) y [`anyrouter-auto-checkin`](https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.es.md) (consulta [I18N.md](I18N.md)):

```bash
cx lang es              # Guardar español como idioma predeterminado de la CLI (~/.codex/accounts/lang)
cx lang auto            # Seguir el idioma del sistema (LC_ALL / LC_MESSAGES / LANG)
cx --lang fr            # Usar otro idioma en un solo comando (o definir CX_LANG=es)
```

---

## Seguridad y privacidad

- **Almacenamiento estrictamente local**: Todos los slots, credenciales y registros permanecen en local dentro de `~/.codex/accounts/` (directorio `0700`, archivos `0600`) con escrituras atómicas (`mkstemp` + `fsync` + `os.replace`) y bloqueo `flock`.
- **Sin servidores de terceros**: Las llamadas de red se dirigen exclusivamente a endpoints oficiales de OpenAI (`https://chatgpt.com/backend-api/wham/usage` y el OAuth oficial de `codex app-server`).
- **Nunca subas credenciales a Git**: Mantén `~/.codex/accounts/` y `auth.json` fuera de repositorios Git. `.gitignore` bloquea por defecto los nombres habituales de archivos de credenciales.
- **Sin interferencias**: Si `~/.codex/config.toml` define un `model_provider` personalizado (distinto de `openai`), la conmutación automática de escritorio se desactiva automáticamente.

---

## Ejecutar pruebas

Todas las pruebas se ejecutan en directorios temporales aislados con datos sintéticos y nunca tocan tu `~/.codex/` real:

```bash
python3 -m unittest discover -s tests -v
```

---

## Licencia

[MIT](LICENSE)
