# mis-skills-claude

Skills propias para Claude Code.

| Skill | Para qué sirve |
|---|---|
| [openverse](skills/openverse/SKILL.md) | Busca y descarga imágenes y audio con licencia libre (efectos de sonido, música, fotos) de [Openverse](https://openverse.org), con el crédito listo para copiar |

## Instalar

**Linux / macOS / nube**

```bash
git clone --depth 1 https://github.com/aleminilla25/mis-skills-claude.git /tmp/msc && cp -r /tmp/msc/skills/* ~/.claude/skills/ && rm -rf /tmp/msc
```

**Windows (PowerShell)**

```powershell
$T="$env:TEMP\msc"; Remove-Item -Recurse -Force $T -ErrorAction SilentlyContinue
git clone -q --depth 1 https://github.com/aleminilla25/mis-skills-claude.git $T
Copy-Item -Recurse -Force "$T\skills\*" "$HOME\.claude\skills\"; Remove-Item -Recurse -Force $T
```

## Openverse: claves opcionales

Sin registro, Openverse permite pocas búsquedas. Con un registro gratuito en la API
(https://api.openverse.org/v1/#tag/auth) define `OPENVERSE_CLIENT_ID` y `OPENVERSE_CLIENT_SECRET`;
el script pide el token solo. No subas esas claves a este repositorio.
