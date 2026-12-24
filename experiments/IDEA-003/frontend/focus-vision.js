/* Focus Vision — Módulo visual integrado (7 pantallas + contrato para Claude)
 *
 * REGLAS ESTRICTAS:
 * - Solo visual y maquetas offline dentro de experiments/IDEA-003/frontend/.
 * - Los módulos sin hardware/backend (Eye Tracking, EEG, Asistente IA) están
 *   claramente rotulados como SIMULADOS.
 * - El cerebro holográfico en Interfaz EEG es únicamente referencia visual (no datos reales).
 * - La clase `person` siempre queda excluida en Visión y objetos.
 * - Contrato futuro para backend: window.FocusVision_loadModuleData(moduleId, payload)
 */

(function () {
  "use strict";

  const TABS = [
    ["overview", "Panel principal"],
    ["cv", "Visión y objetos"],
    ["eye", "Eye Tracking"],
    ["eeg", "Interfaz EEG"],
    ["assistant", "Asistente IA"],
    ["lens", "Simulador de lente"],
    ["research", "Investigación e integración"],
  ];

  const BANDS = [
    { id: "gamma", sym: "γ", name: "Gamma", range: "30–40 Hz", hz: 35.1, color: "#22d3ee" },
    { id: "beta", sym: "β", name: "Beta", range: "13–35 Hz", hz: 26.1, color: "#3b82f6" },
    { id: "alpha", sym: "α", name: "Alpha", range: "8–13 Hz", hz: 9.1, color: "#34d399" },
    { id: "delta", sym: "δ", name: "Delta", range: "0.5–4 Hz", hz: 2.2, color: "#8b5cf6" },
    { id: "theta", sym: "θ", name: "Theta", range: "4–8 Hz", hz: 4.2, color: "#60a5fa" },
  ];

  const state = {
    activeTab: "overview",
    eegPhase: 0,
    eegPaused: false,
    messages: [
      {
        role: "ai",
        text: "Maqueta offline del asistente cognitivo. Hoy no existe backend ni API conectada; cuando Claude conecte el servicio local, aquí podrás consultar resúmenes de sesiones FocusBCI y notas de Codex.",
      },
    ],
    moduleData: {
      cv: null,
      eye: null,
      eeg: null,
      assistant: null,
    },
  };

  let rootEl = null;
  let waveCanvas = null;
  let waveCtx = null;

  function buildHTML() {
    return `
      <div class="fv-shell">
        <header class="fv-header">
          <div class="fv-title-wrap">
            <h2 class="fv-title">FOCUS <span>VISION</span></h2>
            <div class="fv-subtitle">PLATAFORMA VISUAL DE I+D · PROTOTIPO MODULAR INTEGRADO</div>
          </div>
          <div class="fv-pill-row">
            <span class="fv-badge emerald">100 % local · Sin red</span>
            <span class="fv-badge amber">Módulos 3–5: SIMULADOS</span>
            <span class="fv-badge cyan">Contrato: FocusVision_loadModuleData</span>
          </div>
        </header>

        <nav class="fv-subnav" id="fv-subnav" aria-label="Módulos de Focus Vision">
          ${TABS.map(([id, label]) => `<button type="button" class="fv-tab${id === state.activeTab ? " active" : ""}" data-fv-tab="${id}">${label}</button>`).join("")}
        </nav>

        <!-- 1. Panel principal -->
        <section class="fv-panel active" data-fv-panel="overview">
          <div class="fv-kpi-grid">
            <div class="fv-card">
              <div class="fv-eyebrow">Visión (YOLOX-S)</div>
              <div class="fv-kpi-val">56.9 ms</div>
              <div class="fv-kpi-note">Mediana sintética · Nivel 3a · <code>person</code> excluida</div>
            </div>
            <div class="fv-card">
              <div class="fv-eyebrow">Sesión 2 (real)</div>
              <div class="fv-kpi-val">29.93 fps</div>
              <div class="fv-kpi-note">1018 frames · 6 F acept. · 29 rech.</div>
            </div>
            <div class="fv-card">
              <div class="fv-eyebrow">Eye Tracking</div>
              <div class="fv-kpi-val">Simulado</div>
              <div class="fv-kpi-note">Sin hardware · Retícula actual fija al centro</div>
            </div>
            <div class="fv-card">
              <div class="fv-eyebrow">Interfaz EEG</div>
              <div class="fv-kpi-val">En espera</div>
              <div class="fv-kpi-note">Sin sensor EEG conectado aún</div>
            </div>
          </div>

          <div class="fv-split-even">
            <div class="fv-card">
              <div class="fv-card-head">
                <span class="fv-eyebrow">Estado real por módulo</span>
                <span class="fv-badge cyan">FocusBCI ↔ Focus Vision</span>
              </div>
              <div class="fv-roadmap-step">
                <div><strong>1. Main Vision Dashboard</strong><small>Agrega estados reales de Fase 1–3 y placeholders futuros</small></div>
                <span class="fv-badge emerald">UI lista</span>
              </div>
              <div class="fv-roadmap-step">
                <div><strong>2. Visión y objetos</strong><small>Probe YOLOX-S verificado (35.8 MB, SHA-256). Cámara real pendiente</small></div>
                <span class="fv-badge cyan">Nivel 3a</span>
              </div>
              <div class="fv-roadmap-step">
                <div><strong>3. Eye Tracking y atención</strong><small>Maqueta inspirada en telemetría ocular (Core Signals)</small></div>
                <span class="fv-badge amber">Simulado</span>
              </div>
              <div class="fv-roadmap-step">
                <div><strong>4. Interfaz EEG</strong><small>Ondas de prueba + cerebro holográfico ilustrativo</small></div>
                <span class="fv-badge amber">Simulado</span>
              </div>
              <div class="fv-roadmap-step">
                <div><strong>5. Asistente cognitivo IA</strong><small>Interfaz local offline sin modelo conectado</small></div>
                <span class="fv-badge amber">Simulado</span>
              </div>
              <div class="fv-roadmap-step">
                <div><strong>6. Simulador de lente inteligente</strong><small>Reutiliza el HUD Lente binocular existente</small></div>
                <span class="fv-badge emerald">Integrado</span>
              </div>
              <div class="fv-roadmap-step">
                <div><strong>7. Investigación y experimentos</strong><small>Sincronizado con Hoja de ruta, Ideas y Comparar A/B</small></div>
                <span class="fv-badge emerald">UI lista</span>
              </div>
            </div>

            <div class="fv-card">
              <div class="fv-card-head">
                <span class="fv-eyebrow">Cómo se unirán con el backend</span>
                <span class="fv-badge violet">Para Claude / Codex</span>
              </div>
              <div class="fv-insight-card">
                <div class="fv-insight-title">1 · Contrato frontend ya expuesto</div>
                <div class="fv-insight-text">Claude puede inyectar datos reales módulo por módulo llamando a <code>window.FocusVision_loadModuleData(moduleId, payload)</code> con <code>moduleId</code> en <code>"cv" | "eye" | "eeg" | "assistant"</code>.</div>
              </div>
              <div class="fv-insight-card">
                <div class="fv-insight-title">2 · Reutilizar sesión local sin duplicar</div>
                <div class="fv-insight-text">Los módulos <em>Panel principal</em>, <em>Simulador de lente</em> e <em>Investigación</em> viven dentro del mismo <code>index.html</code> que <strong>Explorador</strong> y <strong>Comparar A/B</strong>.</div>
              </div>
              <div class="fv-insight-card">
                <div class="fv-insight-title">3 · Integración gradual por fases</div>
                <div class="fv-insight-text">Fase 3b/4 reemplaza el stage simulado de <strong>Visión</strong> por eventos reales del JSONL; hardware futuro conectará <strong>Eye Tracking</strong> y <strong>EEG</strong> sin cambiar el diseño.</div>
              </div>
            </div>
          </div>
        </section>

        <!-- 2. Visión y objetos (estilo AETHEL) -->
        <section class="fv-panel" data-fv-panel="cv">
          <div class="fv-split">
            <div class="fv-card">
              <div class="fv-card-head">
                <span class="fv-eyebrow">Escena de referencia · Detección de objetos</span>
                <span class="fv-badge amber">Cajas ilustrativas · Cámara real pendiente</span>
              </div>
              <div class="fv-cv-stage">
                <div class="fv-cv-meta-tl">YOLOX-S · 1920×1080 → 640×640 · clase <code>person</code> excluida</div>
                <div class="fv-bbox cyan" style="left:16%;top:30%;width:19%;height:32%;">
                  <span class="fv-bbox-tag">taza · sim. [0.88]</span>
                </div>
                <div class="fv-bbox violet" style="left:46%;top:22%;width:24%;height:29%;">
                  <span class="fv-bbox-tag">monitor · sim. [0.91]</span>
                </div>
                <div class="fv-bbox amber" style="left:58%;top:57%;width:26%;height:24%;">
                  <span class="fv-bbox-tag">teclado · sim. [0.84]</span>
                </div>
                <div class="fv-cv-meta-br">Probe sintético: 56.9–57.8 ms · 398 MiB RSS</div>
              </div>
            </div>

            <div class="fv-card">
              <div class="fv-card-head">
                <span class="fv-eyebrow">Conteo y registro reciente</span>
                <span class="fv-badge cyan">Simulado</span>
              </div>
              <div class="fv-bar-row">
                <div class="fv-bar-head"><span>Objetos de escritorio</span><span>3</span></div>
                <div class="fv-bar-track"><div class="fv-bar-fill" style="width:72%"></div></div>
              </div>
              <div class="fv-bar-row">
                <div class="fv-bar-head"><span>Clase <code>person</code></span><span>excluida (0)</span></div>
                <div class="fv-bar-track"><div class="fv-bar-fill violet" style="width:0%"></div></div>
              </div>
              <div class="fv-bar-row">
                <div class="fv-bar-head"><span>Uso memoria modelo</span><span>398 MiB</span></div>
                <div class="fv-bar-track"><div class="fv-bar-fill amber" style="width:44%"></div></div>
              </div>
              <div class="fv-feed" id="fv-cv-feed">
                <div class="fv-feed-item"><span>taza · referencia ilustrativa</span><span class="fv-feed-time">00:18.4</span></div>
                <div class="fv-feed-item"><span>monitor · referencia ilustrativa</span><span class="fv-feed-time">00:21.1</span></div>
                <div class="fv-feed-item"><span>teclado · referencia ilustrativa</span><span class="fv-feed-time">00:25.4</span></div>
                <div class="fv-feed-item"><span>person · filtrada por privacidad</span><span class="fv-feed-time">bloqueada</span></div>
              </div>
            </div>
          </div>
        </section>

        <!-- 3. Eye Tracking y atención (estilo Core Signals) -->
        <section class="fv-panel" data-fv-panel="eye">
          <div class="fv-split">
            <div class="fv-card">
              <div class="fv-card-head">
                <span class="fv-eyebrow">Telemetría ocular wireframe</span>
                <span class="fv-badge amber">SIMULADO · Sin eye-tracker real</span>
              </div>
              <svg class="fv-eye-svg" viewBox="0 0 640 300" aria-label="Wireframe ocular ilustrativo">
                <g fill="none" stroke="rgba(125,211,252,0.5)" stroke-width="1.3">
                  <path d="M90 100 V60 H130 M510 60 H550 V100 M550 200 V240 H510 M130 240 H90 V200" stroke="#7dd3fc" stroke-width="2.4" />
                  <path d="M180 44 Q320 14 460 44" stroke-dasharray="3 4" />
                  <path d="M150 142 Q220 104 290 142 Q220 180 150 142 Z" stroke="#38bdf8" />
                  <circle cx="220" cy="142" r="22" stroke="#22d3ee" />
                  <circle cx="220" cy="142" r="7" fill="#e0f2fe" />
                  <path d="M350 142 Q420 104 490 142 Q420 180 350 142 Z" stroke="#38bdf8" />
                  <circle cx="420" cy="142" r="22" stroke="#22d3ee" />
                  <circle cx="420" cy="142" r="7" fill="#e0f2fe" />
                  <path d="M152 114 Q220 92 288 114" stroke-dasharray="2 5" />
                  <path d="M352 114 Q420 92 488 114" stroke-dasharray="2 5" />
                  <line x1="112" y1="68" x2="112" y2="232" stroke="rgba(56,189,248,0.28)" />
                </g>
                <text x="320" y="272" text-anchor="middle" fill="#7dd3fc" font-family="ui-monospace, monospace" font-size="11">MAQUETA CONCEPTUAL · HOY FOCUS BCI USA RETÍCULA FIJA + TECLA F</text>
              </svg>
            </div>
            <div class="fv-card">
              <div class="fv-card-head">
                <span class="fv-eyebrow">Core signals (futuro)</span>
                <span class="fv-badge amber">Sin sensor</span>
              </div>
              <div class="fv-signal-list">
                <div class="fv-signal-row"><span class="fv-signal-left"><span class="fv-signal-dot"></span>Seguimiento ocular</span><span class="fv-badge">No iniciado</span></div>
                <div class="fv-signal-row"><span class="fv-signal-left"><span class="fv-signal-dot"></span>Apertura ocular</span><span class="fv-badge">No iniciado</span></div>
                <div class="fv-signal-row"><span class="fv-signal-left"><span class="fv-signal-dot"></span>Pose de cabeza</span><span class="fv-badge">No iniciado</span></div>
                <div class="fv-signal-row"><span class="fv-signal-left"><span class="fv-signal-dot"></span>Presencia</span><span class="fv-badge">Bloqueado (<code>person</code>)</span></div>
                <div class="fv-signal-row"><span class="fv-signal-left"><span class="fv-signal-dot"></span>Proxy motor tecla F</span><span class="fv-badge emerald">Activo (Fase 2)</span></div>
              </div>
            </div>
          </div>
        </section>

        <!-- 4. Interfaz neuronal / EEG (estilo BrainMed+ con cerebro holográfico de cristal) -->
        <section class="fv-panel" data-fv-panel="eeg">
          <div class="fv-eeg-split">
            <div class="fv-card">
              <div class="fv-card-head">
                <span class="fv-eyebrow">Modelo cortical holográfico</span>
                <span class="fv-badge amber">SIMULADO · Referencia visual</span>
              </div>
              <div class="fv-brain-stage" id="fv-brain-stage">
                <div class="fv-brain-tools" aria-label="Controles de zoom del modelo">
                  <button type="button" class="fv-brain-tool" id="fv-brain-zoom-in" title="Acercar">+</button>
                  <button type="button" class="fv-brain-tool" id="fv-brain-zoom-out" title="Alejar">−</button>
                  <button type="button" class="fv-brain-tool" id="fv-brain-reset" title="Centrar">⊙</button>
                </div>
                <div class="fv-lobe-bar" aria-label="Región cortical simulada">
                  <button type="button" class="fv-lobe-btn active" data-lobe="frontal">Frontal</button>
                  <button type="button" class="fv-lobe-btn" data-lobe="parietal">Parietal</button>
                  <button type="button" class="fv-lobe-btn" data-lobe="temporal">Temporal</button>
                  <button type="button" class="fv-lobe-btn" data-lobe="occipital">Occipital</button>
                </div>
                <div class="fv-brain-viewport" id="fv-brain-viewport">
                  <svg class="fv-brain-svg" viewBox="0 0 420 290" role="img" aria-label="Cerebro holográfico translúcido con relieve cortical y foco simulado">
                    <defs>
                      <!-- Volumen principal de cristal oscuro -->
                      <radialGradient id="fv-glass-body" cx="38%" cy="30%" r="74%">
                        <stop offset="0%" stop-color="rgba(220, 236, 255, 0.36)" />
                        <stop offset="30%" stop-color="rgba(105, 132, 168, 0.24)" />
                        <stop offset="68%" stop-color="rgba(24, 34, 54, 0.62)" />
                        <stop offset="100%" stop-color="rgba(6, 10, 20, 0.88)" />
                      </radialGradient>
                      <!-- Tinte cálido por rebote del foco frontal -->
                      <radialGradient id="fv-warm-scatter" cx="72%" cy="46%" r="55%">
                        <stop offset="0%" stop-color="rgba(251, 113, 133, 0.42)" />
                        <stop offset="45%" stop-color="rgba(225, 29, 72, 0.16)" />
                        <stop offset="100%" stop-color="rgba(225, 29, 72, 0)" />
                      </radialGradient>
                      <!-- Borde Fresnel de vidrio -->
                      <linearGradient id="fv-fresnel-rim" x1="0%" y1="0%" x2="100%" y2="85%">
                        <stop offset="0%" stop-color="rgba(248, 252, 255, 0.96)" />
                        <stop offset="34%" stop-color="rgba(186, 230, 253, 0.68)" />
                        <stop offset="68%" stop-color="rgba(148, 163, 184, 0.42)" />
                        <stop offset="100%" stop-color="rgba(251, 113, 133, 0.9)" />
                      </linearGradient>
                      <!-- Foco cortical volumétrico (estilo BrainMed+) -->
                      <radialGradient id="fv-hot-outer" cx="50%" cy="50%" r="50%">
                        <stop offset="0%" stop-color="rgba(255, 241, 242, 0.98)" />
                        <stop offset="22%" stop-color="rgba(255, 76, 120, 0.9)" />
                        <stop offset="52%" stop-color="rgba(225, 29, 72, 0.56)" />
                        <stop offset="78%" stop-color="rgba(159, 18, 57, 0.2)" />
                        <stop offset="100%" stop-color="rgba(159, 18, 57, 0)" />
                      </radialGradient>
                      <radialGradient id="fv-pedestal-glow" cx="50%" cy="50%" r="50%">
                        <stop offset="0%" stop-color="rgba(34, 211, 238, 0.28)" />
                        <stop offset="60%" stop-color="rgba(34, 211, 238, 0.08)" />
                        <stop offset="100%" stop-color="rgba(34, 211, 238, 0)" />
                      </radialGradient>
                      <linearGradient id="fv-stem-grad" x1="0%" y1="0%" x2="100%" y2="0%">
                        <stop offset="0%" stop-color="rgba(186, 230, 253, 0.55)" />
                        <stop offset="42%" stop-color="rgba(30, 48, 76, 0.52)" />
                        <stop offset="100%" stop-color="rgba(240, 249, 255, 0.72)" />
                      </linearGradient>

                      <filter id="fv-blur-soft" x="-40%" y="-40%" width="180%" height="180%">
                        <feGaussianBlur stdDeviation="14" />
                      </filter>
                      <filter id="fv-blur-core" x="-40%" y="-40%" width="180%" height="180%">
                        <feGaussianBlur stdDeviation="6" />
                      </filter>
                      <filter id="fv-rim-glow" x="-15%" y="-15%" width="130%" height="130%">
                        <feGaussianBlur stdDeviation="2.6" result="b" />
                        <feMerge>
                          <feMergeNode in="b" />
                          <feMergeNode in="SourceGraphic" />
                        </feMerge>
                      </filter>

                      <!-- Silueta anatómica con ondas de giros en el perímetro -->
                      <path id="fv-cortex-shape" d="
                        M 192 42
                        C 175 38, 155 42, 142 52
                        C 126 50, 108 60, 101 76
                        C 85 82, 74 99, 77 117
                        C 66 131, 69 152, 82 164
                        C 81 178, 92 192, 109 194
                        C 122 204, 142 204, 157 195
                        C 169 204, 190 205, 206 196
                        C 220 206, 242 207, 258 197
                        C 276 202, 296 194, 305 178
                        C 320 173, 330 157, 328 140
                        C 338 124, 335 103, 322 90
                        C 319 72, 305 56, 286 52
                        C 272 39, 250 36, 232 42
                        C 218 35, 204 36, 192 42 Z" />

                      <clipPath id="fv-cortex-clip">
                        <use href="#fv-cortex-shape" />
                      </clipPath>

                      <!-- Red densa de surcos y giros para dar relieve 3D de cristal -->
                      <g id="fv-gyri-network">
                        <!-- Fisura de Silvio -->
                        <path d="M 140 156 C 174 150, 208 142, 240 124 C 258 114, 272 108, 288 106" />
                        <!-- Surco central -->
                        <path d="M 206 44 C 202 68, 194 92, 198 118 C 201 130, 198 140, 192 148" />
                        <!-- Lóbulo frontal -->
                        <path d="M 232 44 C 224 62, 242 74, 258 66 C 272 59, 280 72, 268 86" />
                        <path d="M 252 80 C 266 72, 288 78, 292 94 C 296 108, 282 118, 268 112" />
                        <path d="M 278 60 C 298 62, 314 78, 308 98 C 304 110, 318 118, 324 106" />
                        <path d="M 294 114 C 310 112, 325 124, 320 142 C 314 156, 298 158, 288 146" />
                        <path d="M 258 134 C 274 126, 292 134, 290 152 C 288 166, 270 174, 256 164" />
                        <path d="M 236 90 C 224 98, 224 114, 238 120" />
                        <path d="M 244 168 C 260 174, 276 184, 294 176" />
                        <!-- Lóbulo parietal -->
                        <path d="M 164 48 C 154 66, 170 82, 184 74 C 196 68, 194 52, 182 48" />
                        <path d="M 134 64 C 144 76, 138 96, 122 96 C 108 96, 102 82, 110 70" />
                        <path d="M 156 90 C 172 82, 188 94, 182 112 C 176 126, 156 128, 146 116" />
                        <path d="M 122 108 C 138 104, 148 118, 140 134 C 132 146, 114 148, 104 136" />
                        <!-- Lóbulo occipital -->
                        <path d="M 96 92 C 88 108, 96 124, 110 122" />
                        <path d="M 80 126 C 92 122, 104 136, 98 152 C 92 164, 78 164, 74 152" />
                        <path d="M 94 166 C 108 158, 124 166, 126 180 C 128 190, 116 196, 104 190" />
                        <!-- Lóbulo temporal -->
                        <path d="M 138 168 C 156 158, 178 160, 188 174 C 196 184, 184 198, 168 194" />
                        <path d="M 190 156 C 210 148, 232 152, 238 168 C 244 180, 230 194, 212 190" />
                        <path d="M 148 182 C 164 176, 178 182, 186 192" />
                        <path d="M 206 168 C 218 162, 230 168, 234 180" />
                        <!-- Micro-surcos secundarios -->
                        <path d="M 218 58 C 214 74, 224 88, 236 84" />
                        <path d="M 176 118 C 186 128, 182 142, 170 146" />
                        <path d="M 264 96 C 276 92, 286 98, 284 108" />
                        <path d="M 304 142 C 312 148, 314 162, 304 170" />
                        <path d="M 118 148 C 128 142, 138 148, 138 160" />
                      </g>
                    </defs>

                    <!-- Resplandor atmosférico de fondo -->
                    <g class="fv-brain-hotspot-group" id="fv-hotspot-bg" style="transform: translate(0px, 0px);">
                      <ellipse cx="272" cy="126" rx="92" ry="76" fill="url(#fv-hot-outer)" opacity="0.5" filter="url(#fv-blur-soft)" />
                    </g>

                    <!-- Pedestal holográfico cian -->
                    <g class="fv-brain-ring">
                      <ellipse cx="210" cy="248" rx="134" ry="20" fill="url(#fv-pedestal-glow)" />
                      <ellipse cx="210" cy="248" rx="122" ry="16" fill="none" stroke="#22d3ee" stroke-width="1.35" opacity="0.92" />
                      <ellipse cx="210" cy="248" rx="98" ry="11.5" fill="none" stroke="rgba(125, 211, 252, 0.36)" stroke-width="0.9" stroke-dasharray="3 6" />
                      <ellipse cx="210" cy="248" rx="54" ry="6" fill="none" stroke="rgba(34, 211, 238, 0.45)" stroke-width="0.8" />
                      <g stroke="rgba(125, 211, 252, 0.52)" stroke-width="1">
                        <line x1="88" y1="248" x2="78" y2="248" />
                        <line x1="332" y1="248" x2="342" y2="248" />
                        <line x1="210" y1="264" x2="210" y2="270" />
                      </g>
                    </g>

                    <!-- Tronco encefálico y puente translúcidos -->
                    <path d="M 184 196 C 188 214, 193 230, 197 248 C 203 251, 210 251, 214 248 C 213 229, 219 213, 229 197"
                      fill="url(#fv-stem-grad)" stroke="rgba(224, 242, 254, 0.62)" stroke-width="1.1" stroke-linecap="round" />
                    <path d="M 196 205 C 200 220, 203 233, 205 245" fill="none" stroke="rgba(255, 255, 255, 0.45)" stroke-width="0.9" stroke-linecap="round" />

                    <!-- Cerebelo con folias finas -->
                    <g>
                      <path d="M 114 186 C 106 204, 120 223, 146 221 C 166 219, 178 208, 181 195 C 160 190, 134 186, 114 186 Z"
                        fill="rgba(48, 72, 108, 0.45)" stroke="rgba(224, 242, 254, 0.62)" stroke-width="1.15" />
                      <g fill="none" stroke="rgba(226, 244, 255, 0.48)" stroke-width="0.85" stroke-linecap="round">
                        <path d="M 116 194 Q 144 199 177 193" />
                        <path d="M 114 200 Q 144 205 175 199" />
                        <path d="M 117 206 Q 145 211 171 205" />
                        <path d="M 122 212 Q 146 216 166 211" />
                        <path d="M 131 217 Q 148 220 159 217" />
                      </g>
                    </g>

                    <!-- Masa cerebral de cristal -->
                    <use href="#fv-cortex-shape" fill="url(#fv-glass-body)" />
                    <use href="#fv-cortex-shape" fill="url(#fv-warm-scatter)" />

                    <!-- Foco cortical interno recortado -->
                    <g clip-path="url(#fv-cortex-clip)">
                      <g class="fv-brain-hotspot-group" id="fv-hotspot-inner" style="transform: translate(0px, 0px);">
                        <ellipse class="fv-brain-hotspot" cx="272" cy="126" rx="74" ry="62" fill="url(#fv-hot-outer)" filter="url(#fv-blur-soft)" />
                        <circle class="fv-brain-wave-ring" cx="272" cy="126" r="28" fill="none" stroke="rgba(255, 190, 206, 0.72)" stroke-width="1.4" />
                        <circle class="fv-brain-hotspot" cx="272" cy="126" r="18" fill="rgba(255, 238, 242, 0.88)" filter="url(#fv-blur-core)" />
                      </g>

                      <!-- Relieve 3D de surcos y giros (3 capas: sombra, masa, cresta especular) -->
                      <use href="#fv-gyri-network" fill="none" stroke="rgba(3, 8, 18, 0.72)" stroke-width="5.6" stroke-linecap="round" stroke-linejoin="round" transform="translate(1.4, 2)" />
                      <use href="#fv-gyri-network" fill="none" stroke="rgba(165, 205, 240, 0.42)" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" />
                      <use href="#fv-gyri-network" fill="none" stroke="rgba(248, 252, 255, 0.78)" stroke-width="0.9" stroke-linecap="round" stroke-linejoin="round" transform="translate(-0.9, -1)" />

                      <!-- Destellos sinápticos sutiles -->
                      <g fill="#f0f9ff">
                        <circle class="fv-brain-spark" cx="152" cy="78" r="1.4" />
                        <circle class="fv-brain-spark s2" cx="222" cy="96" r="1.6" />
                        <circle class="fv-brain-spark s3" cx="288" cy="118" r="1.8" fill="#ffe4e6" />
                        <circle class="fv-brain-spark s4" cx="182" cy="148" r="1.3" />
                        <circle class="fv-brain-spark s2" cx="256" cy="148" r="1.5" fill="#fecdd3" />
                        <circle class="fv-brain-spark s3" cx="118" cy="126" r="1.2" />
                      </g>
                    </g>

                    <!-- Borde Fresnel iluminado -->
                    <use href="#fv-cortex-shape" fill="none" stroke="url(#fv-fresnel-rim)" stroke-width="1.65" filter="url(#fv-rim-glow)" />

                    <!-- Reflexiones especulares superiores de vidrio -->
                    <g fill="none" stroke="rgba(255, 255, 255, 0.62)" stroke-linecap="round">
                      <path d="M 148 56 C 174 42, 212 39, 242 46" stroke-width="1.6" opacity="0.82" />
                      <path d="M 98 84 C 106 70, 120 60, 134 57" stroke-width="1.2" opacity="0.55" />
                      <path d="M 272 52 C 292 56, 306 68, 314 82" stroke-width="1.2" opacity="0.52" />
                    </g>
                  </svg>
                </div>
                <div class="fv-brain-caption" id="fv-brain-caption">SIMULADO · LÓBULO FRONTAL · SIN HARDWARE EEG</div>
              </div>
            </div>

            <div class="fv-card">
              <div class="fv-card-head">
                <span class="fv-eyebrow">Bandas espectrales (señal sintética de diseño)</span>
                <div class="fv-pill-row">
                  <button type="button" class="fv-btn" id="fv-eeg-toggle">Pausar onda</button>
                </div>
              </div>
              <canvas class="fv-wave-canvas" id="fv-wave-canvas" aria-label="Ondas espectrales simuladas"></canvas>
            </div>
          </div>

          <div class="fv-band-grid">
            ${BANDS.map((b) => `
              <div class="fv-band-card">
                <div class="fv-band-top">
                  <span class="fv-band-sym">${b.sym} · ${b.name}</span>
                  <span class="fv-band-range">${b.range}</span>
                </div>
                <div class="fv-band-hz">${b.hz} Hz <small style="color:#607697;font-size:10px;">(demo)</small></div>
              </div>
            `).join("")}
          </div>
        </section>

        <!-- 5. Asistente cognitivo IA (maqueta offline estilo LIFEGRAPH) -->
        <section class="fv-panel" data-fv-panel="assistant">
          <div class="fv-split">
            <div class="fv-card">
              <div class="fv-card-head">
                <span class="fv-eyebrow">Asistente cognitivo (solo interfaz local)</span>
                <span class="fv-badge amber">SIMULADO · Sin API</span>
              </div>
              <div class="fv-chat-box" id="fv-chat-box"></div>
              <form class="fv-chat-form" id="fv-chat-form">
                <input class="fv-chat-input" id="fv-chat-input" type="text" placeholder="Escribe una consulta de prueba (respuesta offline)..." autocomplete="off" />
                <button class="fv-btn" type="submit">Enviar</button>
              </form>
            </div>
            <div class="fv-card">
              <div class="fv-card-head">
                <span class="fv-eyebrow">Insights de ejemplo (placeholder)</span>
                <span class="fv-badge violet">Mock</span>
              </div>
              <div class="fv-insight-card">
                <div class="fv-insight-title">SESIÓN 2 · DATO REAL</div>
                <div class="fv-insight-text">6 de 35 pulsaciones F fueron aceptadas; el resto cayó dentro de la ventana refractaria de 500 ms.</div>
              </div>
              <div class="fv-insight-card">
                <div class="fv-insight-title">FASE 3 · DATO REAL</div>
                <div class="fv-insight-text">El probe sintético de YOLOX-S corre en 56.9–57.8 ms mediana (n=20) usando CPU.</div>
              </div>
            </div>
          </div>
        </section>

        <!-- 6. Simulador de lente inteligente -->
        <section class="fv-panel" data-fv-panel="lens">
          <div class="fv-card">
            <div class="fv-card-head">
              <span class="fv-eyebrow">Simulador de lente inteligente binocular</span>
              <span class="fv-badge emerald">Ya integrado</span>
            </div>
            <p style="margin:0 0 12px;color:#cbd5e1;font-size:12.5px;line-height:1.5;">
              En lugar de duplicar el simulador, Focus Vision se conecta directamente con la vista <strong>HUD Lente</strong> ya construida (glassmorfismo AR, par binocular de ojos transparentes, regla refractaria de 500 ms y pantalla completa).
            </p>
            <button type="button" class="fv-btn" id="fv-open-hud-btn">Abrir HUD Lente ahora</button>
          </div>
        </section>

        <!-- 7. Investigación e integración futura -->
        <section class="fv-panel" data-fv-panel="research">
          <div class="fv-split-even">
            <div class="fv-card">
              <div class="fv-card-head">
                <span class="fv-eyebrow">Unificación futura: FocusBCI + Focus Vision</span>
                <span class="fv-badge cyan">Arquitectura modular</span>
              </div>
              <div class="fv-roadmap-step">
                <div><strong>1. Capa visual (Gemini)</strong><small><code>focus-vision.css</code> + <code>focus-vision.js</code> viven aislados dentro de <code>experiments/IDEA-003/frontend/</code>.</small></div>
                <span class="fv-badge emerald">Actual</span>
              </div>
              <div class="fv-roadmap-step">
                <div><strong>2. Datos reales Fase 3–4 (Claude)</strong><small>Conectar salida JSONL / WebSocket local a <code>window.FocusVision_loadModuleData("cv", data)</code>.</small></div>
                <span class="fv-badge cyan">Siguiente</span>
              </div>
              <div class="fv-roadmap-step">
                <div><strong>3. Protocolos y métricas (Codex)</strong><small>Congelar protocolo v1.0, umbrales y revisión ética antes de pruebas piloto.</small></div>
                <span class="fv-badge">Pendiente</span>
              </div>
            </div>
            <div class="fv-card">
              <div class="fv-card-head">
                <span class="fv-eyebrow">Contrato mínimo de integración</span>
                <span class="fv-badge violet">API JS local</span>
              </div>
              <pre style="margin:0;padding:11px 12px;border-radius:8px;background:rgba(3,8,18,0.92);border:1px solid rgba(56,189,248,0.2);color:#bae6fd;font-size:11px;overflow-x:auto;">window.FocusVision_loadModuleData("cv", {
  fps: 29.9,
  detections: [
    { label: "taza", score: 0.88, box: [x,y,w,h] }
  ]
});
// Regla fija: nunca enviar la clase "person"</pre>
            </div>
          </div>
        </section>
      </div>
    `;
  }

  function renderChat() {
    const box = document.getElementById("fv-chat-box");
    if (!box) return;
    box.innerHTML = state.messages
      .map((m) => `<div class="fv-msg${m.role === "user" ? " user" : ""}">${m.text}</div>`)
      .join("");
    box.scrollTop = box.scrollHeight;
  }

  function drawEegWaves() {
    if (!waveCanvas || !waveCtx) return;
    const rect = waveCanvas.getBoundingClientRect();
    const w = rect.width;
    const h = 280;
    if (w < 20) return;

    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (waveCanvas.width !== Math.floor(w * dpr) || waveCanvas.height !== Math.floor(h * dpr)) {
      waveCanvas.width = Math.floor(w * dpr);
      waveCanvas.height = Math.floor(h * dpr);
      waveCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    waveCtx.clearRect(0, 0, w, h);
    const padL = 74;
    const rowH = h / BANDS.length;

    BANDS.forEach((b, idx) => {
      const cy = rowH * idx + rowH * 0.5;
      waveCtx.strokeStyle = "rgba(56, 189, 248, 0.1)";
      waveCtx.beginPath();
      waveCtx.moveTo(padL, cy);
      waveCtx.lineTo(w - 14, cy);
      waveCtx.stroke();

      waveCtx.fillStyle = b.color;
      waveCtx.font = '10px "SF Mono", ui-monospace, Menlo, monospace';
      waveCtx.textAlign = "left";
      waveCtx.fillText(b.name.toUpperCase(), 12, cy + 3);

      waveCtx.beginPath();
      waveCtx.strokeStyle = b.color;
      waveCtx.lineWidth = 1.6;
      const freq = 0.045 + (BANDS.length - idx) * 0.025;
      const amp = 9 + (idx % 2) * 3;
      for (let x = padL; x <= w - 14; x += 4) {
        const t = x * freq + state.eegPhase * (1.2 + (BANDS.length - idx) * 0.45);
        const y = cy + Math.sin(t) * amp * 0.72 + Math.cos(t * 2.13) * amp * 0.28;
        if (x === padL) waveCtx.moveTo(x, y);
        else waveCtx.lineTo(x, y);
      }
      waveCtx.stroke();
    });
  }

  function switchTab(tabId) {
    state.activeTab = tabId;
    if (!rootEl) return;
    rootEl.querySelectorAll(".fv-tab").forEach((b) => {
      b.classList.toggle("active", b.dataset.fvTab === tabId);
    });
    rootEl.querySelectorAll(".fv-panel").forEach((p) => {
      p.classList.toggle("active", p.dataset.fvPanel === tabId);
    });
    if (tabId === "eeg") drawEegWaves();
  }

  function tickWaves() {
    if (state.activeTab === "eeg" && !state.eegPaused && rootEl?.classList.contains("active")) {
      state.eegPhase += 0.05;
      drawEegWaves();
    }
    requestAnimationFrame(tickWaves);
  }

  function loadModuleData(moduleId, payload) {
    if (!moduleId) return;
    state.moduleData[moduleId] = payload;
    if (moduleId === "cv" && payload && Array.isArray(payload.detections)) {
      const feed = document.getElementById("fv-cv-feed");
      if (feed) {
        const safe = payload.detections.filter((d) => String(d.label || "").toLowerCase() !== "person");
        feed.innerHTML = safe
          .slice(0, 12)
          .map((d) => `<div class="fv-feed-item"><span>${d.label} · ${Math.round((d.score || 0) * 100)}%</span><span class="fv-feed-time">backend</span></div>`)
          .join("");
      }
    }
  }
  window.FocusVision_loadModuleData = loadModuleData;

  function init() {
    rootEl = document.getElementById("view-focus-vision");
    if (!rootEl) return;
    rootEl.innerHTML = buildHTML();
    waveCanvas = document.getElementById("fv-wave-canvas");
    waveCtx = waveCanvas ? waveCanvas.getContext("2d") : null;

    rootEl.querySelectorAll(".fv-tab").forEach((btn) => {
      btn.addEventListener("click", () => switchTab(btn.dataset.fvTab));
    });

    const eegToggle = document.getElementById("fv-eeg-toggle");
    if (eegToggle) {
      eegToggle.addEventListener("click", () => {
        state.eegPaused = !state.eegPaused;
        eegToggle.textContent = state.eegPaused ? "Reanudar onda" : "Pausar onda";
      });
    }

    // Controles interactivos del cerebro holográfico (zoom + foco por lóbulo simulado)
    let brainZoom = 1;
    const brainViewport = document.getElementById("fv-brain-viewport");
    const brainCaption = document.getElementById("fv-brain-caption");
    const hotspotBg = document.getElementById("fv-hotspot-bg");
    const hotspotInner = document.getElementById("fv-hotspot-inner");
    const LOBE_MAP = {
      frontal: { dx: 0, dy: 0, label: "LÓBULO FRONTAL" },
      parietal: { dx: -82, dy: -40, label: "LÓBULO PARIETAL" },
      temporal: { dx: -68, dy: 38, label: "LÓBULO TEMPORAL" },
      occipital: { dx: -158, dy: 10, label: "LÓBULO OCCIPITAL" },
    };

    const applyBrainZoom = () => {
      if (brainViewport) brainViewport.style.transform = `scale(${brainZoom.toFixed(2)})`;
    };
    const zoomInBtn = document.getElementById("fv-brain-zoom-in");
    const zoomOutBtn = document.getElementById("fv-brain-zoom-out");
    const zoomResetBtn = document.getElementById("fv-brain-reset");
    if (zoomInBtn) zoomInBtn.addEventListener("click", () => { brainZoom = Math.min(1.38, brainZoom + 0.12); applyBrainZoom(); });
    if (zoomOutBtn) zoomOutBtn.addEventListener("click", () => { brainZoom = Math.max(0.76, brainZoom - 0.12); applyBrainZoom(); });
    if (zoomResetBtn) zoomResetBtn.addEventListener("click", () => { brainZoom = 1; applyBrainZoom(); });

    rootEl.querySelectorAll(".fv-lobe-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const key = btn.dataset.lobe;
        const pos = LOBE_MAP[key] || LOBE_MAP.frontal;
        rootEl.querySelectorAll(".fv-lobe-btn").forEach((b) => b.classList.toggle("active", b === btn));
        const tf = `translate(${pos.dx}px, ${pos.dy}px)`;
        if (hotspotBg) hotspotBg.style.transform = tf;
        if (hotspotInner) hotspotInner.style.transform = tf;
        if (brainCaption) brainCaption.textContent = `SIMULADO · ${pos.label} · SIN HARDWARE EEG`;
      });
    });

    const openHudBtn = document.getElementById("fv-open-hud-btn");
    if (openHudBtn) {
      openHudBtn.addEventListener("click", () => {
        const hudNav = document.querySelector('#nav-list .nav-item[data-view="hud"]');
        if (hudNav) hudNav.click();
      });
    }

    const form = document.getElementById("fv-chat-form");
    const input = document.getElementById("fv-chat-input");
    if (form && input) {
      form.addEventListener("submit", (e) => {
        e.preventDefault();
        const q = input.value.trim();
        if (!q) return;
        state.messages.push({ role: "user", text: q });
        state.messages.push({
          role: "ai",
          text: "Respuesta simulada offline: este módulo aún no está conectado a un backend de IA. Cuando Claude integre el servicio local, responderá con datos reales de tus sesiones FocusBCI.",
        });
        input.value = "";
        renderChat();
      });
    }

    renderChat();
    window.FocusVision_onShow = () => {
      if (state.activeTab === "eeg") drawEegWaves();
    };
    window.addEventListener("resize", () => {
      if (state.activeTab === "eeg") drawEegWaves();
    });
    requestAnimationFrame(tickWaves);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
