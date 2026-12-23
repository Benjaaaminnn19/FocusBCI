# GEMINI.md — Alcance Visual / Frontend (FocusBCI)

Este documento define el rol de **Gemini** dentro del repositorio **FocusBCI**, siguiendo la separación de responsabilidades acordada para el proyecto.

## División de roles del equipo

- **Gemini (yo):** interfaz visual y prototipos frontend únicamente (`experiments/IDEA-003/frontend/`).
- **Claude:** lógica, algoritmos, pruebas y backend (`src/`, `tests/`, scripts de verificación).
- **Codex:** investigación y revisión bibliográfica.

## Límites estrictos para Gemini

- No editar `src/`, `tests/`, `models/`, `data/sessions/`, `CLAUDE.md`, `README.md`, `IDEAS_BACKLOG.md` ni `RESEARCH_PLAN.md` sin autorización explícita.
- No leer archivos `.jsonl` crudos dentro de `data/sessions/` (solo se muestran agregados documentados o sesiones que el usuario abra manualmente en memoria desde el navegador).
- Todo el frontend funciona **100% local / offline** con Content Security Policy estricta (`default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'none';`), sin CDNs ni dependencias externas.
- Fidelidad científica y de privacidad:
  - Nunca mostrar ni simular imaginería de cerebro/neuronas.
  - Mantener siempre la tecla `F` etiquetada como proxy motor manual (*"Pulsaste F"*), nunca como detección de pensamientos.
  - Excluir siempre la clase `person`.
  - No inventar métricas cognitivas (como *"Atención: 95%"*).
  - Reflejar los niveles reales de verificación (1 código · 2 tests · 3 dispositivo · 4 usuario).

## Avance actual (Prototipo Frontend v2)

Ubicación: `experiments/IDEA-003/frontend/`

- `index.html`: estructura en español con 7 vistas (`Explorador`, `HUD Lente`, `Eventos`, `Detector`, `Hoja de ruta`, `Ideas`, `Privacidad`), barra lateral de navegación, panel inspector derecho y selector de archivo `.jsonl` local.
- `styles.css`: tema oscuro minimalista (`#000000`) con acentos ámbar/cian/coral/esmeralda. Incluye el diseño **HUD Lente** con glassmorfismo AR, arcos ópticos semi-circulares laterales/superiores/inferiores, curvatura 3D en las columnas laterales (`perspective` + `rotateY`) y viñeta ocular radial sin recortes ni superposiciones.
- `app.js`:
  - 3 modos de visualización en canvas (`Orbital 3D`, `Río temporal`, `Retícula`).
  - Reproductor / scrubber de línea de tiempo (`0.5× / 1× / 2× / 4×`).
  - Controles de brillo, tamaño, filtros y enlaces refractarios.
  - Gráfico sparkline de densidad de eventos `F`.
  - Simulador interactivo de tecla `F` con ventana refractaria de `500 ms` en `HUD Lente`.
  - Parseo local en memoria de `.jsonl` (`focusbci.session.v1`) y contrato expuesto para backend: `window.FocusBCI_loadSession(sessionObj)`.
- `README.md`: notas técnicas y contrato de integración para Claude.
