# UiPath Coding Agent Workflow — DOP-2026-001

**Timestamp:** 2026-06-28T14:24:01.055473+00:00

## CLI steps executed

- `C:\Users\Admin\AppData\Roaming\npm\uip.cmd --version` — Check CLI version — **OK**
- `C:\Users\Admin\AppData\Roaming\npm\uip.cmd login status` — Check login session — **OK**
- `C:\Users\Admin\AppData\Roaming\npm\uip.cmd skills list` — List installed skills — **OK**

## Pytest (local validation)

**Result:** FAILED

## Skills repo

https://github.com/UiPath/skills

## Next commands (with login)

```bash
uip login
```
```bash
uip skills install --agent cursor --local
```
```bash
uip skills install --agent codex --local
```
```bash
uip solution pack uipath/solution/DeltaOps.uipx
```
```bash
uip solution publish
```
```bash
uip solution deploy run
```