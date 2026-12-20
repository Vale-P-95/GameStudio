# Blender MCP: installazione, avvio automatico e test

Con il Blender MCP, Claude Code comanda un Blender aperto: esegue codice Python nella scena, legge gli oggetti e fa screenshot e render del viewport.
Verificato il 20/12/2026 su Blender 5.3.1 (Windows 11).

## Come funziona

Ci sono due pezzi, che parlano tra loro su `127.0.0.1:9876`:

| Pezzo | Cos'è | Dove sta |
|---|---|---|
| Add-on **MCP** (Blender Lab, `bl_ext.user_default.mcp` 1.0.0) | Apre dentro Blender un "bridge" socket sulla porta 9876 ed esegue il codice che riceve | `%APPDATA%\Blender Foundation\Blender\5.3\extensions\user_default\mcp`, compilato da `C:\Dev\blender_mcp\addon` |
| Server MCP **blender-mcp** (1.0.2, serverInfo 1.30.0) | Processo stdio avviato da Claude Code con `uvx`. Espone 26 tool (`execute_blender_code`, `get_objects_summary`, `get_screenshot_of_window_as_image`, `render_viewport_to_path`, …) e li inoltra al bridge | Sorgente in `C:\Dev\blender_mcp\mcp` (clone di `projects.blender.org/lab/blender_mcp`) |

Il protocollo del bridge è JSON terminato da un byte `\0`:
`{"type": "execute", "code": "<python>", "strict_json": false}`. Il codice mette la risposta nella variabile `result`, che deve essere un dict.

## Installazione (già fatta su questo PC)

1. Blender 5.1 o successivo.
2. `git clone https://projects.blender.org/lab/blender_mcp.git C:\Dev\blender_mcp`, poi installa l'add-on da `addon/` (Preferenze → Get Extensions → Install from Disk, oppure con il `Makefile`).
3. `uv` installato (`winget install astral-sh.uv`).

## Avvio automatico dell'add-on

L'add-on ha già l'opzione **Auto-start** (attiva, porta 9876). **Però parte solo se Blender ha l'accesso online.** Senza, l'autostart
non fa niente e non mostra errori. L'unico segno è un messaggio nelle preferenze dell'add-on. Il codice controlla `bpy.app.online_access`.

Per attivarlo una volta per tutte: **Modifica → Preferenze → Sistema → Rete → Allow Online Access**, poi salva le preferenze.
Su questo PC l'ho attivato e salvato il 20/12/2026, con lo stesso effetto:

```python
# blender -b --python questo_file.py
import bpy
p = bpy.context.preferences
p.system.use_online_access = True
p.addons['bl_ext.user_default.mcp'].preferences.use_autostart = True
p.is_dirty = True
bpy.ops.wm.save_userpref()
```

Il backup delle preferenze precedenti è in `%APPDATA%\Blender Foundation\Blender\5.3\config\userpref.blend.bak-20261220`.
Per una sola sessione basta anche `blender.exe --online-mode`. Non serve uno script in `scripts\startup`.

## Server MCP in Claude Code

- **Nel repo**: `.mcp.json` definisce il server `blender` con `uvx --from git+https://projects.blender.org/lab/blender_mcp.git#subdirectory=mcp blender-mcp`.
  È disponibile solo quando Claude Code parte da `C:\Dev\GameStudio`.
- **Per l'utente (tutte le cartelle)**: in `C:\Users\valer\.claude.json`, chiave di primo livello `mcpServers`, ho aggiunto:

  ```json
  "blender": { "type": "stdio", "command": "uvx", "args": ["--from", "C:\\Dev\\blender_mcp\\mcp", "blender-mcp"], "env": {} }
  ```

  Usa il clone locale: non dipende dalla rete ed è la stessa versione dell'add-on. Il backup è in `C:\Users\valer\.claude.json.bak-20261220-blender-mcp`.
  Con il comando `claude` disponibile, l'equivalente è
  `claude mcp add --scope user blender -- uvx --from C:\Dev\blender_mcp\mcp blender-mcp`.
  Dentro il repo vince la definizione del `.mcp.json`, che fa la stessa cosa.
- **I tool compaiono solo nelle sessioni di Claude Code avviate dopo la modifica.** Una sessione già aperta non li carica.
- Il primo avvio di `uvx` scarica e compila le dipendenze: circa 95 secondi, più del tempo che Claude Code concede all'avvio di un server.
  Le volte successive bastano 3–10 secondi. Dopo un aggiornamento conviene scaldare la cache con un avvio a vuoto
  (`uvx --from C:\Dev\blender_mcp\mcp blender-mcp --help`).

## Test

1. Apri Blender normalmente e aspetta qualche secondo (l'autostart ha un piccolo ritardo).
2. `Test-NetConnection 127.0.0.1 -Port 9876` deve dare `TcpTestSucceeded : True`. Con `localhost` PowerShell prova prima `::1`, dà un
   avviso e poi riesce su IPv4: il bridge ascolta solo su `127.0.0.1`.
3. Comando di prova sul socket (Python):

   ```python
   import socket, json
   code = ("import bpy\nbpy.ops.mesh.primitive_cube_add()\nn = bpy.context.active_object.name\n"
           "bpy.data.objects.remove(bpy.data.objects[n])\nresult = {'scena': bpy.context.scene.name, 'cubo': n}")
   s = socket.create_connection(("127.0.0.1", 9876))
   s.sendall(json.dumps({"type": "execute", "code": code, "strict_json": False}).encode() + b"\0")
   buf = b""
   while not buf.endswith(b"\0"):
       buf += s.recv(65536)
   print(json.loads(buf[:-1]))
   ```

4. Da Claude Code: il tool `execute_blender_code` del server `blender` deve rispondere con `status: ok`.

Esito del 20/12/2026: porta aperta, cubo creato ed eliminato (sul socket e tramite il server MCP con `tools/call`). Ho chiuso e riaperto
Blender: porta di nuovo aperta, test ripetuto con successo.

## Problemi noti

| Sintomo | Causa | Rimedio |
|---|---|---|
| Porta 9876 chiusa con Blender aperto | Accesso online di Blender disattivato | Attivarlo nelle preferenze, oppure `--online-mode` |
| `Use --command blender_mcp to start the MCP bridge server in background mode` | Con `blender -b` i timer non girano | `blender -b file.blend --command blender_mcp` |
| Tool `blender` assenti in Claude Code | Sessione avviata fuori dal repo prima della configurazione utente, oppure avviata prima della modifica | Riavviare la sessione di Claude Code |
| Il server MCP va in timeout al primo avvio | `uvx` sta ancora compilando le dipendenze | Avvio a vuoto per scaldare la cache, poi riavviare la sessione |
| `The result variable must be a dict` | Il codice ha messo in `result` un valore che non è un dict | `result = {"chiave": valore}` |
| Screenshot del viewport con lo schermo bloccato | Funziona (`bpy.ops.screen.screenshot` dal bridge) | Nessuno |
