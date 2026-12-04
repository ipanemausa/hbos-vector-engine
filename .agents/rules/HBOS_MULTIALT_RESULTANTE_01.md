# REGLA PERMANENTE: `HBOS_MULTIALT_RESULTANTE_01` (POLÍTICA MULTI-ALTERNATIVA Y RESULTANTE SUPERIOR)

- **Identificador Canónico:** `HBOS_MULTIALT_RESULTANTE_01` (`v1.0`, `2026-12-03`)
- **Ámbito:** Todos los flujos E/E, scripts PowerShell 7 y rutinas de automatización en `DESKTOP-BUSONST` (`c:\Users\ipane\hbos-deploy\hbos-vector-engine` y `C:\Users\ipane\hbos-deploy\sistema-pc`).

## 1. Directivas Permanentes
1. **Multi-Alternativa por Defecto (`ALT-*`):** Cada fase operativa (`Fase 0` a `Fase 4`) debe mantener habilitadas sus rutas de contingencia, respaldo o aislamiento (`ALT-*`) según el diagnóstico real en vivo, verificando cada paso con capas `DEBUG-0` a `DEBUG-4`. No hace falta re-especificar esta política en prompts futuros.
2. **Síntesis en Resultante Superior:** Al cierre de cada ciclo, todas las alternativas válidas ejecutadas se consolidan mediante `Resolve-HbosResultanteSuperior` (en `hbos_multialt_policy.ps1`, cargado automáticamente desde `hbos_funciones.ps1`), separando con transparencia lo completado (`OK`/`FALLBACK`) de lo bloqueado (`BLOCKED`).
3. **Aislamiento Estricto sin Simulación:** Cualquier paso que dependa de código manual, biometría/Windows Hello, cuenta suspendida (`@hbosquadrant`), elevación Admin o aprobación explícita debe aislarse como `BLOCKED` / pendiente sin simular éxito ni forzar ejecución.
4. **Inmutabilidad de Teclado, Red y Guardias:**
   - Idioma y distribución 100% intactos: `Languages=es-ES,en-US`, `InputMethodOverride=0C0A:00000409`, `Preload1=00000c0a`, `Preload2=00000409`, `Sub0C0A=00000409`, `Toggle=3/3/3`.
   - Entradas y guardias activos: `ctfmon.exe` en ejecución, `TabTip=0`, `osk=0`, `HBOS-Keyboard-Guard` y filtro de RAM cada `3 min` (`HBOS-RAM-Watchdog-Fast` / `kb_ram_watchdog.ps1`: limpieza incondicional de `TabTip`/`osk`, auto-reciclado si `TextInputHost > 400 MB`, purga en caliente `< 2.00 GB` y alerta cancelable de `60 s` `< 1.00 GB`).
   - Superficie de red y servicios: gateway `127.0.0.1:3001` activo y `com.docker.service=Stopped/Manual`.
5. **Cero Secretos y Cero Auto-Publicación:** Prohibido escribir tokens, llaves, contraseñas o cookies en texto plano o logs. Prohibido publicar en redes sin autorización explícita del propietario.
6. **Respaldos y Bóveda:** Todo cambio a scripts o reglas requiere respaldo previo en `C:\Users\ipane\backup_hbos\` y sincronización verificada con `SHA-256` hacia Google Drive (`G:\My Drive\SISTEMA-PC\`), manteniendo cero peso residual innecesario en el repositorio Git local.

## 2. Referencias Canónicas Vinculadas
- Módulo PowerShell: `c:\Users\ipane\hbos-deploy\hbos-vector-engine\hbos_multialt_policy.ps1`
- Cargador de funciones: `c:\Users\ipane\hbos-deploy\hbos-vector-engine\hbos_funciones.ps1`
- Contrato de carriles separados (`ipanemamarketingusa` vs `hbos.quadrant`): `C:\Users\ipane\hbos-deploy\sistema-pc\carriles-cuentas.json`
- Log operativo sin secretos: `C:\Users\ipane\hbos-deploy\sistema-pc\hbos-multialt-policy.log`

## 3. Industrialización y Aprobaciones en Interfaz
1. **Aprobaciones en el mismo punto (1 clic):** Todo permiso pendiente (UAC Administrador, depuración remota de Chrome, reinicio limpio) se dispara mediante lanzadores nativos en un clic (`C:\Users\ipane\hbos-deploy\sistema-pc\centro-aprobaciones.ps1` y `C:\Users\ipane\hbos-deploy\sistema-pc\panel-aprobacion-hbos.ps1`) sin enviar al propietario a navegar menús ni escribir comandos manuales.
2. **Visibilidad en el editor central:** Todo script, regla o reporte generado/modificado se abre automáticamente en el editor central activo (`C:\Users\ipane\AppData\Local\Programs\Antigravity IDE\bin\antigravity-ide.cmd --reuse-window`).
3. **Filtro permanente de RAM y entrada TSF:** `HBOS-RAM-Watchdog-Fast` vigila cada `3 minutos` para evitar que la RAM de 12 GB o `TabTip`/`TextInputHost` vuelvan a trabar la sesión.
