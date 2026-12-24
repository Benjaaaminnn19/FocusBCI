# FocusBCI + Focus Vision — Prototipo Frontend (IDEA-003)

Interfaz visual e interactiva **100 % local y sin red**, creada por **Gemini** dentro de la separación de roles del repositorio:

- **Gemini**: diseño visual y frontend (`experiments/IDEA-003/frontend/`)
- **Claude**: lógica, algoritmos, backend, esquema de sesión y tests (`src/`, `tests/`)
- **Codex**: investigación, literatura y protocolos

No se modificó nada en `src/`, `tests/`, `models/`, `data/sessions/` ni `CLAUDE.md`.

## Cómo abrirlo

Abre `experiments/IDEA-003/frontend/index.html` directamente en tu navegador:

```sh
open experiments/IDEA-003/frontend/index.html
```

- **CSP estricta sin red**: `default-src 'none'; connect-src 'none'`. Cero CDNs, fuentes externas ni peticiones HTTP.
- **Carga local de sesiones**: usa **Abrir .jsonl local** o arrastra y suelta un archivo `focusbci.session.v1` sobre el área de trabajo. Se parsea solo en memoria del navegador con validación rápida de líneas y tipos.
- **Sesión por defecto**: muestra agregados reales documentados de la Sesión 2 (`1018` frames, `6` `F` aceptadas, `29` `F` rechazadas, `29.93 fps`, `0.112 ms` mediana). Las posiciones individuales de los puntos en la demo están rotuladas como ilustrativas.

## Selector superior: FocusBCI / Focus Vision

La barra lateral incluye un selector superior (`.brand-switcher`) para alternar entre dos plataformas dentro del mismo `index.html`:

### FocusBCI
- **Explorador**: modos `Orbital 3D`, `Río temporal` y `Retícula` sobre dos ojos binoculares translúcidos con paralaje sincronizado, scrubber de reproducción y cursor temporal en el sparkline.
- **HUD Lente**: simulación binocular AR con glassmorfismo, filtro refractario de `500 ms`, pulso visual en los iris al pulsar `F`, alternar cajas ilustrativas y modo pantalla completa (`Expandir` / `Esc`).
- **Eventos**: tabla filtrable y buscador sincronizado (`⌘K`).
- **Comparar A/B**: compara la sesión activa contra una segunda sesión `.jsonl` local calculando deltas (`B − A`) solo en memoria.
- **Detector / Hoja de ruta / Ideas / Privacidad**: métricas sintéticas del probe `YOLOX-S` (`56.9–57.8 ms` mediana, `398 MiB` RSS), niveles de verificación (`1`–`4`) y políticas locales.

### Focus Vision (7 módulos integrados)
- **Panel principal**: resumen consolidado del estado real frente a los módulos simulados.
- **Visión y objetos**: maqueta de detección `YOLOX-S` (referencia ilustrativa; cámara real pendiente; clase `person` siempre excluida).
- **Eye Tracking**: wireframe ocular conceptual (**SIMULADO**, sin eye-tracker real).
- **Interfaz EEG**: modelo cortical holográfico en SVG/CSS (relieve de 3 capas, pedestal cian, controles de zoom `+ / − / ⊙` y selector de lóbulos `Frontal`, `Parietal`, `Temporal`, `Occipital`) junto a ondas espectrales animadas (`γ`, `β`, `α`, `δ`, `θ`). Rotulado explícitamente como **SIMULADO · SIN HARDWARE EEG**.
- **Asistente IA**: interfaz local offline sin API conectada (**SIMULADO**).
- **Simulador de lente**: acceso directo al `HUD Lente` binocular existente (sin duplicar código).
- **Investigación e integración**: guía de unificación gradual entre FocusBCI y Focus Vision.

## Contratos de integración futura (para Claude)

Para sesiones de **FocusBCI**:

```js
window.FocusBCI_loadSession({
  title: "Título de la sesión",
  sourceTag: "Origen del dato",
  isIllustrative: false,
  duration_s: 33.95,
  counts: { frames: 1018, accepted: 6, rejected: 29, detections: 0 },
  timing: {
    loop_fps: 29.93,
    latency_median_ms: 0.112,
    resolution: "1920×1080",
    refractory_ms: 500
  },
  waiting: [["Título", "Subtítulo"]],
  integrity: [["Título", "Subtítulo"]],
  events: [
    {
      id: "id-unico",
      kind: "frame" | "accepted" | "rejected" | "detection",
      t_s: 18.387,
      frame_index: 550,
      label: "Pulsaste F (aceptada)",
      detail: "Descripción breve",
      verification: "Fase 2 · Nivel 4 verificado"
    }
  ]
});
```

Para módulos en vivo de **Focus Vision**:

```js
window.FocusVision_loadModuleData("cv", {
  fps: 29.9,
  detections: [
    { label: "taza", score: 0.88, box: [x, y, w, h] }
  ]
});
// Regla fija: nunca enviar la clase "person"
```

## Reglas de honestidad científica y privacidad

- Todo módulo sin hardware o backend (`Eye Tracking`, `EEG`, `Asistente IA`) se rotula explícitamente como **`SIMULADO`**.
- El modelo cerebral holográfico de `Interfaz EEG` es únicamente una referencia visual de diseño, no datos neuronales reales.
- `"Pulsaste F"` se mantiene siempre como proxy motor manual, nunca detección de pensamientos.
- La clase `person` siempre queda excluida y ningún dato se guarda ni se transmite fuera del equipo.

## Archivos

- `index.html`: estructura, selector `FocusBCI` / `Focus Vision` y vistas.
- `styles.css`: estilos oscuros de FocusBCI, ojos binoculares, `HUD Lente`, drag-and-drop y `Comparar A/B`.
- `app.js`: lógica visual, canvas orbital/río/retícula, parseo `.jsonl`, comparador A/B y sincronización de vistas.
- `focus-vision.css`: estilos deep navy, glassmorfismo controlado y cerebro holográfico.
- `focus-vision.js`: los 7 módulos de Focus Vision, ondas EEG animadas, controles de lóbulos y contrato `FocusVision_loadModuleData`.
