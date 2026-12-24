/* FocusBCI IDEA-003 — Frontend v2 (Español · Solo visual e interacción)
 *
 * Separación de roles:
 * - Gemini: visual / frontend (`experiments/IDEA-003/frontend/`)
 * - Claude: lógica / algoritmos / backend (`src/`, `tests/`)
 * - Codex: investigación / literatura / protocolos
 *
 * Contrato para Claude: `window.FocusBCI_loadSession(sessionObj)`
 * o carga directa de un archivo `.jsonl` (`focusbci.session.v1`) en memoria local.
 */

(function () {
  "use strict";

  const COLORS = {
    frame: "#6e7787",
    accepted: "#f5a623",
    rejected: "#e05a47",
    detection: "#4fd1c5",
  };

  const KIND_LABELS = {
    frame: "frame",
    accepted: "F aceptada",
    rejected: "F rechazada",
    detection: "detección",
  };

  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0;
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // Totales reales documentados de la Sesión 2 (2026-11-23).
  // Las posiciones individuales de los puntos son ilustrativas hasta abrir un .jsonl real.
  function buildDemoSession() {
    const rand = mulberry32(20261123);
    const durationS = 33.9529;
    const totalFrames = 1018;
    const acceptedCount = 6;
    const rejectedCount = 29;
    const events = [];

    // Densidad visual alta: 1 punto por cada 2 frames (509 puntos reales muestreados)
    for (let i = 0; i < totalFrames; i += 2) {
      const t = (i / totalFrames) * durationS;
      events.push({
        id: `fr-${i}`,
        kind: "frame",
        t_s: Number(t.toFixed(3)),
        frame_index: i,
        label: `Frame #${i}`,
        detail: "Registro de frame muestreado (layout demo; posición ilustrativa).",
        verification: "Fase 2 · Nivel 4 verificado (app)",
      });
    }

    const acceptedTimes = [18.387, 19.72, 21.05, 22.38, 23.72, 25.4];
    acceptedTimes.slice(0, acceptedCount).forEach((t, idx) => {
      events.push({
        id: `acc-${idx}`,
        kind: "accepted",
        t_s: t,
        frame_index: Math.round(t * 29.93),
        latency_ms: Number((0.071 + rand() * (0.139 - 0.071)).toFixed(3)),
        label: "Pulsaste F (aceptada)",
        detail:
          idx === 0
            ? "Primer evento F en 18.387 s (agregado real Sesión 2). Proxy motor manual."
            : "Tiempo ilustrativo dentro de Sesión 2. Proxy motor manual.",
        verification: "Fase 2 · Nivel 4 verificado (contador 6/6)",
      });
    });

    for (let i = 0; i < rejectedCount; i++) {
      const t = 25.48 + i * 0.092;
      events.push({
        id: `rej-${i}`,
        kind: "rejected",
        t_s: Number(t.toFixed(3)),
        frame_index: Math.round(t * 29.93),
        parent_id: "acc-5",
        label: "F rechazada (refractaria)",
        detail: "Descartada (< 500 ms desde el evento F previo). Posición ilustrativa.",
        verification: "Fase 2 · Nivel 3 registrado",
      });
    }

    events.sort((a, b) => a.t_s - b.t_s);

    return {
      title: "Sesión 2 · Resumen",
      sourceTag: "Totales Sesión 2 · posiciones ilustrativas",
      isIllustrative: true,
      duration_s: durationS,
      counts: {
        frames: totalFrames,
        accepted: acceptedCount,
        rejected: rejectedCount,
        detections: 0,
      },
      timing: {
        loop_fps: 29.93,
        latency_median_ms: 0.112,
        resolution: "1920×1080",
        refractory_ms: 500,
      },
      waiting: [
        ["Cámara real Fase 3 (niveles 3b / 4)", "Ejecutar target_selection con --model en Terminal.app"],
        ["Fase 4 (Focus mode) no iniciada", "Asistencias visuales tentativas y métricas"],
        ["Umbrales del protocolo v1.0", "Fijar antes de corridas confirmatorias"],
      ],
      integrity: [
        ["git-ignored · permisos 0600", "Las sesiones permanecen locales en tu Mac"],
        ["YOLOX-S SHA-256 verificado", "35,858,002 bytes comprobados al cargar"],
        ["Sin imágenes guardadas · sin red", "La clase person siempre se excluye"],
      ],
      events,
    };
  }

  function parseLocalJsonl(text, fileName) {
    const rawLines = text.split(/\r?\n/);
    const lines = rawLines.filter((l) => l.trim().length > 0);
    const events = [];
    let frames = 0, accepted = 0, rejected = 0, detections = 0;
    let durationS = 0, firstPoll = null, lastPoll = null;
    let width = null, height = null, refractoryMs = null;
    let lastAcceptedId = null;
    let validLines = 0, invalidLines = 0, unknownTypes = 0;
    let hasSessionStart = false, schemaMatch = false;
    const knownTypes = new Set(["session_start", "session_end", "frame", "focus_key", "selection_commit", "detection", "error"]);
    const latencies = [];

    for (let i = 0; i < lines.length; i++) {
      let rec;
      try {
        rec = JSON.parse(lines[i]);
        if (!rec || typeof rec !== "object" || Array.isArray(rec)) throw new Error("not-object");
      } catch (_e) {
        invalidLines++;
        continue;
      }
      validLines++;
      if (rec.schema === "focusbci.session.v1") schemaMatch = true;
      if (rec.type && !knownTypes.has(rec.type)) unknownTypes++;
      if (typeof rec.t_s === "number" && rec.t_s > durationS) durationS = rec.t_s;

      if (rec.type === "session_start") {
        hasSessionStart = true;
        if (rec.camera?.width && rec.camera?.height) { width = rec.camera.width; height = rec.camera.height; }
        if (typeof rec.config?.refractory_ms === "number") refractoryMs = rec.config.refractory_ms;
      } else if (rec.type === "frame") {
        frames++;
        if (firstPoll === null && typeof rec.t_poll_s === "number") firstPoll = rec.t_poll_s;
        if (typeof rec.t_poll_s === "number") lastPoll = rec.t_poll_s;
        if (frames % 2 === 1) {
          events.push({
            id: `fr-${rec.frame_index ?? frames}`,
            kind: "frame",
            t_s: rec.t_s ?? 0,
            frame_index: rec.frame_index ?? frames,
            label: `Frame #${rec.frame_index ?? frames}`,
            detail: "Registro de frame real desde archivo local.",
            verification: "Archivo local · focusbci.session.v1",
          });
        }
      } else if (rec.type === "focus_key") {
        if (rec.accepted) {
          accepted++;
          lastAcceptedId = `acc-${rec.seq ?? accepted}`;
          events.push({
            id: lastAcceptedId,
            kind: "accepted",
            t_s: rec.t_s ?? 0,
            frame_index: rec.frame_index ?? null,
            label: "Pulsaste F (aceptada)",
            detail: "Proxy motor manual registrado en focusbci.session.v1.",
            verification: "Archivo local · focusbci.session.v1",
          });
        } else {
          rejected++;
          events.push({
            id: `rej-${rec.seq ?? rejected}`,
            kind: "rejected",
            t_s: rec.t_s ?? 0,
            frame_index: rec.frame_index ?? null,
            parent_id: lastAcceptedId,
            label: "F rechazada (refractaria)",
            detail: `Motivo: ${rec.reject_reason || "refractory"}.`,
            verification: "Archivo local · focusbci.session.v1",
          });
        }
      } else if (rec.type === "selection_commit") {
        if (typeof rec.system_latency_s === "number") latencies.push(rec.system_latency_s * 1000);
      } else if (rec.type === "detection") {
        detections++;
        events.push({
          id: `det-${rec.inference_index ?? detections}`,
          kind: "detection",
          t_s: rec.t_s ?? 0,
          frame_index: rec.frame_index ?? null,
          label: `Detección #${rec.inference_index ?? detections}`,
          detail: `Inferencia completada (num_detections: ${rec.num_detections ?? "n/d"}).`,
          verification: "Archivo local · Registro Fase 3",
        });
      }
    }

    const exposure = firstPoll !== null && lastPoll !== null && lastPoll > firstPoll ? lastPoll - firstPoll : durationS;
    const loopFps = exposure > 0 && frames > 1 ? (frames - 1) / exposure : 0;
    latencies.sort((a, b) => a - b);
    const medLat = latencies.length ? latencies[Math.floor(latencies.length / 2)] : null;

    return {
      title: fileName.replace(/\.jsonl$/i, ""),
      sourceTag: `Archivo local: ${fileName} (solo en memoria)`,
      isIllustrative: false,
      duration_s: durationS || 1,
      counts: { frames, accepted, rejected, detections },
      timing: {
        loop_fps: Number(loopFps.toFixed(2)),
        latency_median_ms: medLat !== null ? Number(medLat.toFixed(3)) : null,
        resolution: width && height ? `${width}×${height}` : "n/d",
        refractory_ms: refractoryMs !== null ? refractoryMs : "n/d",
      },
      validation: {
        totalLines: lines.length,
        validLines,
        invalidLines,
        unknownTypes,
        hasSessionStart,
        schemaMatch,
      },
      waiting: [
        ["Cámara real Fase 3 (niveles 3b / 4)", "Confirmar etiquetas y FPS en Terminal.app"],
        ["Fase 4 (Focus mode) no iniciada", "Métricas tentativas"],
        ["Umbrales del protocolo v1.0", "Requeridos antes de pruebas confirmatorias"],
      ],
      integrity: [
        ["Cargado solo en memoria del navegador", "Nada se sube ni se transmite"],
        ["Archivo crudo sigue en disco", "Sin frames ni píxeles en focusbci.session.v1"],
        ["Clase person excluida", "Según política de privacidad de CLAUDE.md"],
      ],
      events,
    };
  }

  const ROADMAP = [
    ["Fase 0 — Entorno e inicialización", "HECHA", "badge-emerald", "Python 3.12.15 arm64, OpenCV 5.1.0.95, NumPy 2.5.5 y estructura del repositorio."],
    ["Fase 1 — Sistema de cámara", "Nivel 4", "badge-emerald", "Video en vivo, FPS medido y salida Q/ESC confirmados (2026-11-22 y reconfirmados el 2026-11-23)."],
    ["Fase 2 — Selección de objetivo", "Nivel 4", "badge-emerald", "Retícula fija, proxy tecla F, filtro refractario y registro JSONL local confirmados (2026-11-23)."],
    ["Fase 3 — Detección de objetos", "Nivel 3a", "badge-amber", "YOLOX-S verificado + 345 tests pasando. Probe sintético: 56.9–57.8 ms mediana. Pendiente cámara real (3b/4)."],
    ["Fase 4 — Focus mode", "No iniciada", "", "Asistencias visuales tentativas sobre el objetivo seleccionado y sus métricas."],
    ["Fase 5 — Experimento piloto", "No iniciada", "", "Requiere protocolo v1.0 congelado, consentimiento informado y revisión ética."],
  ];

  const BACKLOG = [
    ["IDEA-000", "Interfaz de Atención Voluntaria Dirigida", "RESEARCHING", "badge-cyan", "Línea principal. Fases 1–2 hechas, Fase 3 en curso. La tecla F es un proxy motor, no lectura de pensamientos."],
    ["IDEA-001", "Percepción Visual y Neuroplasticidad", "PROPOSED", "", "Solo tareas perceptuales en adultos sanos; sin estimulación cerebral ni afirmaciones clínicas."],
    ["IDEA-002", "Aumento Cognitivo Asistido por IA", "PROPOSED", "", "Conceptos de aprendizaje adaptativo a largo plazo; implantes fuera del alcance del repositorio."],
    ["IDEA-003", "Explorador Interactivo de Sesiones y HUD de Lente", "PROPOSED", "badge-amber", "Este prototipo frontend v2 en español (sin anatomía cerebral, 100 % local)."],
  ];

  const PRIVACY = [
    ["Frontend (Gemini)", "Solo visual", "badge-cyan", "Aislado en experiments/IDEA-003/frontend/. Cero cambios en src/ o tests/."],
    ["Backend (Claude)", "Lógica y algoritmos", "badge-amber", "Dueño de src/, esquema de sesión, pipeline del detector y tests unitarios."],
    ["Investigación (Codex)", "Investigación", "", "Revisión bibliográfica, hipótesis y protocolos."],
    ["Política de red", "Cero peticiones", "badge-emerald", "Content-Security-Policy bloquea conexiones, scripts, fuentes y CDNs externos."],
    ["Datos de sesión", "Solo local", "badge-emerald", "Los .jsonl viven en data/sessions/ (git-ignored, modo 0600) y nunca salen del Mac."],
  ];

  const state = {
    session: buildDemoSession(),
    compareSession: null,
    view: "explorer",
    vizMode: "orbital", // "orbital" | "river" | "radar"
    filters: { frame: true, accepted: true, rejected: true, detection: true },
    searchQuery: "",
    activeBucket: null,
    selectedNodeId: "acc-0",
    hoveredNodeId: null,
    yaw: 0.45,
    pitch: 0.52,
    zoom: 1.0,
    autoRotate: true,
    glow: 0.68,
    nodeSize: 1.0,
    showLinks: true,
    playing: false,
    playhead: 1.0, // 0..1 of session duration
    playSpeed: 1,
    isDragging: false,
    lastPointer: { x: 0, y: 0 },
    projectedNodes: [],
    hud: { lastFTime: -9999, accepted: 0, rejected: 0, refractoryMs: 500 },
  };

  // Referencias DOM
  const canvas = document.getElementById("orbital-canvas");
  const ctx = canvas.getContext("2d");
  const sparkCanvas = document.getElementById("sparkline-canvas");
  const sparkCtx = sparkCanvas.getContext("2d");
  const canvasStage = document.getElementById("canvas-stage");
  const tooltip = document.getElementById("node-tooltip");
  const canvasStats = document.getElementById("canvas-stats");
  const timelineGrid = document.getElementById("timeline-grid");
  const filterStrip = document.getElementById("filter-strip");
  const scrubRange = document.getElementById("scrub-range");
  const scrubCurrent = document.getElementById("scrub-current");
  const scrubTotal = document.getElementById("scrub-total");
  const playBtn = document.getElementById("play-btn");
  const playIcon = document.getElementById("play-icon");
  const speedBtn = document.getElementById("speed-btn");

  function fmtSec(s) {
    const m = Math.floor(s / 60);
    const r = Math.floor(s % 60);
    return `${String(m).padStart(2, "0")}:${String(r).padStart(2, "0")}`;
  }
  function fmtSecDec(s) {
    const m = Math.floor(s / 60);
    const r = (s % 60).toFixed(1).padStart(4, "0");
    return `${String(m).padStart(2, "0")}:${r}`;
  }

  function hexToRgba(hex, alpha) {
    const n = parseInt(hex.replace("#", ""), 16);
    return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${alpha})`;
  }

  function roundRect(c, x, y, w, h, r) {
    c.beginPath();
    c.moveTo(x + r, y);
    c.arcTo(x + w, y, x + w, y + h, r);
    c.arcTo(x + w, y + h, x, y + h, r);
    c.arcTo(x, y + h, x, y, r);
    c.arcTo(x, y, x + w, y, r);
    c.closePath();
  }

  function computeBuckets(session) {
    const size = 5;
    const total = Math.max(1, Math.ceil(session.duration_s / size));
    const buckets = [];
    for (let i = 0; i < total; i++) {
      const start = i * size;
      const end = Math.min(session.duration_s, (i + 1) * size);
      let frames = 0, accepted = 0, rejected = 0, detections = 0;
      for (const ev of session.events) {
        if (ev.t_s >= start && (i === total - 1 ? ev.t_s <= end : ev.t_s < end)) {
          if (ev.kind === "frame") frames += 2;
          else if (ev.kind === "accepted") accepted++;
          else if (ev.kind === "rejected") rejected++;
          else if (ev.kind === "detection") detections++;
        }
      }
      buckets.push({ index: i, start, end, label: `${fmtSec(start)}–${fmtSec(end)}`, frames, accepted, rejected, detections });
    }
    return buckets;
  }

  function buildGeometry(session) {
    const dur = Math.max(1, session.duration_s);
    const rand = mulberry32(4242);
    return session.events.map((ev, idx) => {
      const norm = ev.t_s / dur;
      const angle = norm * Math.PI * 2 - Math.PI / 2;
      let r = 0.72, y = 0;
      if (ev.kind === "frame") {
        r = 0.66 + (rand() - 0.5) * 0.22;
        y = (rand() - 0.5) * 0.14;
      } else if (ev.kind === "accepted") {
        r = 0.48 + (idx % 3) * 0.06;
        y = 0.05 + (rand() - 0.5) * 0.06;
      } else if (ev.kind === "rejected") {
        r = 0.87 + (rand() - 0.5) * 0.09;
        y = -0.05 + (rand() - 0.5) * 0.08;
      } else if (ev.kind === "detection") {
        r = 0.34 + (rand() - 0.5) * 0.09;
        y = 0.1 + (rand() - 0.5) * 0.06;
      }
      // Coordenadas radar sintéticas solo para vista de retícula concéntrica
      const radA = rand() * Math.PI * 2;
      const radR = ev.kind === "accepted" ? 0.06 + rand() * 0.18
        : ev.kind === "rejected" ? 0.24 + rand() * 0.3
        : ev.kind === "detection" ? 0.14 + rand() * 0.24
        : 0.18 + rand() * 0.75;

      return {
        ...ev,
        norm,
        gx: Math.cos(angle) * r,
        gy: y,
        gz: Math.sin(angle) * r,
        rx: Math.cos(radA) * radR,
        ry: Math.sin(radA) * radR,
      };
    });
  }

  function filteredEvents() {
    const q = state.searchQuery.trim().toLowerCase();
    const maxT = state.playhead * state.session.duration_s + 0.001;
    const buckets = computeBuckets(state.session);
    const activeB = state.activeBucket !== null ? buckets[state.activeBucket] : null;
    return state.session._geom.filter((ev) => {
      if (!state.filters[ev.kind]) return false;
      if (ev.t_s > maxT) return false;
      if (activeB) {
        const last = state.activeBucket === buckets.length - 1;
        if (!(ev.t_s >= activeB.start && (last ? ev.t_s <= activeB.end : ev.t_s < activeB.end))) return false;
      }
      if (q) {
        const hay = `${ev.kind} ${KIND_LABELS[ev.kind]} ${ev.label} ${ev.detail} ${ev.t_s}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }

  function resizeCanvas() {
    const rect = canvasStage.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.max(1, Math.floor(rect.width * dpr));
    canvas.height = Math.max(1, Math.floor(rect.height * dpr));
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const sr = sparkCanvas.getBoundingClientRect();
    if (sr.width > 10) {
      sparkCanvas.width = Math.floor(sr.width * dpr);
      sparkCanvas.height = Math.floor(58 * dpr);
      sparkCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
      drawSparkline();
    }
  }

  function project3D(x, y, z, w, h, scale) {
    const cy = Math.cos(state.yaw), sy = Math.sin(state.yaw);
    const cp = Math.cos(state.pitch), sp = Math.sin(state.pitch);
    const x1 = x * cy - z * sy;
    const z1 = x * sy + z * cy;
    const y2 = y * cp - z1 * sp;
    const z2 = y * sp + z1 * cp;
    const persp = 3.2 / (3.2 + z2);
    return { sx: w * 0.5 + x1 * scale * persp, sy: h * 0.5 + y2 * scale * persp, z: z2, p: persp };
  }

  function drawCallout(pt) {
    const rect = canvasStage.getBoundingClientRect();
    const { sx, sy, ev } = pt;
    const dx = sx > rect.width * 0.5 ? -1 : 1;
    const lx = sx + dx * 24;
    const ly = Math.max(40, sy - 26);
    const text = `${ev.label} · ${ev.t_s.toFixed(2)}s`;

    ctx.save();
    ctx.strokeStyle = COLORS[ev.kind] || "#f5a623";
    ctx.lineWidth = 1.1;
    ctx.beginPath();
    ctx.moveTo(sx, sy);
    ctx.lineTo(lx, ly);
    ctx.lineTo(lx + dx * 12, ly);
    ctx.stroke();

    ctx.font = '11px -apple-system, BlinkMacSystemFont, "SF Pro Text", sans-serif';
    const tw = ctx.measureText(text).width;
    const bx = dx > 0 ? lx + 12 : lx - 12 - tw - 16;
    const by = ly - 11;

    ctx.fillStyle = "rgba(9, 10, 14, 0.94)";
    ctx.strokeStyle = hexToRgba(COLORS[ev.kind] || "#f5a623", 0.72);
    roundRect(ctx, bx, by, tw + 16, 22, 5);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = "#f3f4f6";
    ctx.textAlign = "left";
    ctx.fillText(text, bx + 8, by + 14.5);
    ctx.restore();
  }

  function drawOrbital(w, h, items) {
    const scale = Math.min(w, h) * 0.42 * state.zoom;
    const cx = w * 0.5, cy = h * 0.5;

    // Retícula base concéntrica (sin anatomía cerebral)
    ctx.save();
    [0.22, 0.46, 0.72, 0.98].forEach((frac, i) => {
      ctx.beginPath();
      ctx.arc(cx, cy, scale * frac, 0, Math.PI * 2);
      ctx.strokeStyle = i === 1 ? "rgba(79, 209, 197, 0.14)" : "rgba(110, 119, 135, 0.16)";
      ctx.setLineDash(i === 2 ? [3, 6] : []);
      ctx.lineWidth = 1;
      ctx.stroke();
    });
    ctx.setLineDash([]);

    // Ejes de retícula con espacio central
    ctx.strokeStyle = "rgba(110, 119, 135, 0.2)";
    const gap = 16;
    ctx.beginPath();
    ctx.moveTo(cx - scale * 1.05, cy); ctx.lineTo(cx - gap, cy);
    ctx.moveTo(cx + gap, cy); ctx.lineTo(cx + scale * 1.05, cy);
    ctx.moveTo(cx, cy - scale * 1.05); ctx.lineTo(cx, cy - gap);
    ctx.moveTo(cx, cy + gap); ctx.lineTo(cx, cy + scale * 1.05);
    ctx.stroke();

    // Dos anillos 3D inclinados
    [
      { r: 0.72, col: "rgba(245, 166, 35, 0.13)", tilt: 0 },
      { r: 0.88, col: "rgba(79, 209, 197, 0.13)", tilt: 0.16 },
    ].forEach((ring) => {
      ctx.beginPath();
      ctx.strokeStyle = ring.col;
      for (let i = 0; i <= 96; i++) {
        const a = (i / 96) * Math.PI * 2;
        const pt = project3D(Math.cos(a) * ring.r, Math.sin(a) * ring.tilt, Math.sin(a) * ring.r, w, h, scale);
        if (i === 0) ctx.moveTo(pt.sx, pt.sy);
        else ctx.lineTo(pt.sx, pt.sy);
      }
      ctx.stroke();
    });

    // Marcas de grado
    ctx.fillStyle = "rgba(110, 119, 135, 0.75)";
    ctx.font = '10px "SF Mono", ui-monospace, Menlo, monospace';
    ctx.textAlign = "center";
    ctx.fillText("90°", cx, cy - scale * 1.04 - 5);
    ctx.fillText("270°", cx, cy + scale * 1.04 + 13);
    ctx.textAlign = "left"; ctx.fillText("0°", cx + scale * 1.04 + 7, cy + 3);
    ctx.textAlign = "right"; ctx.fillText("180°", cx - scale * 1.04 - 7, cy + 3);
    ctx.restore();

    const byId = new Map();
    const projected = items.map((ev) => {
      const pt = project3D(ev.gx, ev.gy, ev.gz, w, h, scale);
      const item = { ev, ...pt };
      byId.set(ev.id, item);
      return item;
    });

    // Hilos sutiles entre F aceptada y ráfaga refractaria
    if (state.showLinks) {
      ctx.save();
      ctx.strokeStyle = "rgba(224, 90, 71, 0.22)";
      ctx.lineWidth = 0.8;
      for (const item of projected) {
        if (item.ev.parent_id && byId.has(item.ev.parent_id)) {
          const par = byId.get(item.ev.parent_id);
          ctx.beginPath();
          ctx.moveTo(par.sx, par.sy);
          ctx.lineTo(item.sx, item.sy);
          ctx.stroke();
        }
      }
      ctx.restore();
    }

    projected.sort((a, b) => b.z - a.z);
    state.projectedNodes = projected;

    let selectedPt = null;
    for (const item of projected) {
      const { ev, sx, sy, p } = item;
      const isSel = ev.id === state.selectedNodeId;
      const isHov = ev.id === state.hoveredNodeId;

      let r = (ev.kind === "accepted" ? 4.4 : ev.kind === "rejected" ? 2.9 : ev.kind === "detection" ? 3.4 : 1.75) * p * state.nodeSize;
      const alpha = ev.kind === "accepted" ? 0.98 : ev.kind === "rejected" ? 0.82 : ev.kind === "detection" ? 0.9 : 0.42;

      if (ev.kind === "accepted" && state.glow > 0.05) {
        const g = ctx.createRadialGradient(sx, sy, 0, sx, sy, r * 4.2);
        g.addColorStop(0, hexToRgba(COLORS.accepted, 0.45 * state.glow));
        g.addColorStop(1, "rgba(245, 166, 35, 0)");
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(sx, sy, r * 4.2, 0, Math.PI * 2);
        ctx.fill();
      }

      if (isSel || isHov) {
        r += 2;
        ctx.beginPath();
        ctx.arc(sx, sy, r + 5, 0, Math.PI * 2);
        ctx.strokeStyle = hexToRgba(COLORS[ev.kind] || "#f3f4f6", 0.55);
        ctx.lineWidth = 1.25;
        ctx.stroke();
      }

      ctx.beginPath();
      ctx.arc(sx, sy, Math.max(1.1, r), 0, Math.PI * 2);
      ctx.fillStyle = hexToRgba(COLORS[ev.kind], isSel || isHov ? 1 : alpha);
      ctx.fill();

      if (isSel) selectedPt = item;
    }

    if (selectedPt) drawCallout(selectedPt);
  }

  function drawRiver(w, h, items) {
    const padL = 56, padR = 32, padT = 56, padB = 42;
    const innerW = Math.max(80, w - padL - padR);
    const dur = Math.max(1, state.session.duration_s);
    const lanes = {
      accepted: padT + (h - padT - padB) * 0.22,
      rejected: padT + (h - padT - padB) * 0.45,
      detection: padT + (h - padT - padB) * 0.65,
      frame: padT + (h - padT - padB) * 0.84,
    };

    ctx.save();
    ctx.font = '10px "SF Mono", ui-monospace, Menlo, monospace';
    Object.entries(lanes).forEach(([k, ly]) => {
      ctx.strokeStyle = "rgba(110, 119, 135, 0.16)";
      ctx.beginPath();
      ctx.moveTo(padL, ly);
      ctx.lineTo(w - padR, ly);
      ctx.stroke();
      ctx.fillStyle = COLORS[k];
      ctx.textAlign = "left";
      ctx.fillText(KIND_LABELS[k].toUpperCase(), 12, ly + 3);
    });

    // Ticks de tiempo
    const step = dur > 60 ? 10 : 5;
    ctx.fillStyle = "rgba(110, 119, 135, 0.6)";
    ctx.textAlign = "center";
    for (let t = 0; t <= dur; t += step) {
      const x = padL + (t / dur) * innerW;
      ctx.strokeStyle = "rgba(110, 119, 135, 0.1)";
      ctx.beginPath();
      ctx.moveTo(x, padT - 10);
      ctx.lineTo(x, h - padB + 8);
      ctx.stroke();
      ctx.fillText(`${t}s`, x, h - 18);
    }
    ctx.restore();

    const projected = items.map((ev) => {
      const sx = padL + (ev.t_s / dur) * innerW;
      const jitter = ((ev.frame_index ?? 0) % 7 - 3) * (ev.kind === "frame" ? 3.5 : 2.2);
      const sy = lanes[ev.kind] + jitter;
      return { ev, sx, sy, z: 0, p: 1 };
    });
    state.projectedNodes = projected;

    let selectedPt = null;
    for (const item of projected) {
      const { ev, sx, sy } = item;
      const isSel = ev.id === state.selectedNodeId;
      const r = (ev.kind === "accepted" ? 5 : ev.kind === "rejected" ? 3.2 : 2.2) * state.nodeSize;
      ctx.beginPath();
      ctx.arc(sx, sy, isSel ? r + 2 : r, 0, Math.PI * 2);
      ctx.fillStyle = hexToRgba(COLORS[ev.kind], ev.kind === "frame" ? 0.5 : 0.92);
      ctx.fill();
      if (isSel) selectedPt = item;
    }
    if (selectedPt) drawCallout(selectedPt);
  }

  function drawRadar(w, h, items) {
    const cx = w * 0.5, cy = h * 0.5;
    const scale = Math.min(w, h) * 0.41 * state.zoom;

    ctx.save();
    [0.2, 0.45, 0.7, 1.0].forEach((f, i) => {
      ctx.beginPath();
      ctx.arc(cx, cy, scale * f, 0, Math.PI * 2);
      ctx.strokeStyle = i === 0 ? "rgba(245, 166, 35, 0.45)" : "rgba(110, 119, 135, 0.2)";
      ctx.stroke();
    });
    // Caja ROI 20%
    const side = scale * 0.4;
    ctx.strokeStyle = "rgba(245, 166, 35, 0.35)";
    ctx.strokeRect(cx - side * 0.5, cy - side * 0.5, side, side);
    ctx.fillStyle = "rgba(245, 166, 35, 0.65)";
    ctx.font = '10px "SF Mono", ui-monospace, Menlo, monospace';
    ctx.textAlign = "center";
    ctx.fillText("ROI 20% (centro)", cx, cy - side * 0.5 - 6);
    ctx.restore();

    const projected = items.map((ev) => ({
      ev,
      sx: cx + ev.rx * scale,
      sy: cy + ev.ry * scale,
      z: 0,
      p: 1,
    }));
    state.projectedNodes = projected;

    let selectedPt = null;
    for (const item of projected) {
      const { ev, sx, sy } = item;
      const isSel = ev.id === state.selectedNodeId;
      const r = (ev.kind === "accepted" ? 4.8 : ev.kind === "rejected" ? 3 : 2) * state.nodeSize;
      ctx.beginPath();
      ctx.arc(sx, sy, isSel ? r + 2 : r, 0, Math.PI * 2);
      ctx.fillStyle = hexToRgba(COLORS[ev.kind], ev.kind === "frame" ? 0.38 : 0.92);
      ctx.fill();
      if (isSel) selectedPt = item;
    }
    if (selectedPt) drawCallout(selectedPt);
  }

  function drawMain() {
    const rect = canvasStage.getBoundingClientRect();
    const w = rect.width, h = rect.height;
    if (w < 10 || h < 10) return;
    ctx.clearRect(0, 0, w, h);
    const items = filteredEvents();

    if (state.vizMode === "orbital") drawOrbital(w, h, items);
    else if (state.vizMode === "river") drawRiver(w, h, items);
    else drawRadar(w, h, items);

    canvasStats.textContent =
      `${state.vizMode === "orbital" ? (state.autoRotate ? "Órbita activa" : "Pausado") : state.vizMode.toUpperCase()} · ${items.length} nodos`;
  }

  function drawSparkline() {
    const rect = sparkCanvas.getBoundingClientRect();
    const w = rect.width, h = 58;
    if (w < 20) return;
    sparkCtx.clearRect(0, 0, w, h);

    const bins = 24;
    const acc = new Array(bins).fill(0);
    const rej = new Array(bins).fill(0);
    const dur = Math.max(1, state.session.duration_s);
    for (const ev of state.session.events) {
      const bi = Math.min(bins - 1, Math.floor((ev.t_s / dur) * bins));
      if (ev.kind === "accepted") acc[bi]++;
      else if (ev.kind === "rejected") rej[bi]++;
    }
    const maxVal = Math.max(1, ...acc.map((v, i) => v + rej[i]));
    const bw = (w - 16) / bins;

    for (let i = 0; i < bins; i++) {
      const x = 8 + i * bw;
      const rh = (rej[i] / maxVal) * (h - 14);
      const ah = (acc[i] / maxVal) * (h - 14);
      if (rh > 0) {
        sparkCtx.fillStyle = hexToRgba(COLORS.rejected, 0.72);
        sparkCtx.fillRect(x + 1, h - 6 - rh, Math.max(2, bw - 2), rh);
      }
      if (ah > 0) {
        sparkCtx.fillStyle = COLORS.accepted;
        sparkCtx.fillRect(x + 1, h - 6 - rh - ah, Math.max(2, bw - 2), ah);
      }
    }

    // Cursor temporal (playhead) sincronizado con el scrubber
    const px = 8 + Math.max(0, Math.min(1, state.playhead)) * (w - 16);
    sparkCtx.save();
    sparkCtx.strokeStyle = "rgba(245, 166, 35, 0.9)";
    sparkCtx.lineWidth = 1.5;
    sparkCtx.beginPath();
    sparkCtx.moveTo(px, 4);
    sparkCtx.lineTo(px, h - 4);
    sparkCtx.stroke();
    sparkCtx.fillStyle = COLORS.accepted;
    sparkCtx.beginPath();
    sparkCtx.arc(px, 6, 2.5, 0, Math.PI * 2);
    sparkCtx.fill();
    sparkCtx.restore();
  }

  function scrubFromSparkline(clientX) {
    const rect = sparkCanvas.getBoundingClientRect();
    const inner = Math.max(1, rect.width - 16);
    const frac = Math.max(0, Math.min(1, (clientX - rect.left - 8) / inner));
    state.playing = false;
    setPlayIcon();
    state.playhead = frac;
    scrubRange.value = String(Math.round(frac * 1000));
    scrubCurrent.textContent = fmtSecDec(frac * state.session.duration_s);
    drawSparkline();
  }
  let sparkDragging = false;
  sparkCanvas.addEventListener("pointerdown", (e) => {
    sparkDragging = true;
    scrubFromSparkline(e.clientX);
  });
  window.addEventListener("pointermove", (e) => {
    if (sparkDragging) scrubFromSparkline(e.clientX);
  });
  window.addEventListener("pointerup", () => { sparkDragging = false; });

  function renderTimeline() {
    const buckets = computeBuckets(state.session);
    timelineGrid.innerHTML = "";
    buckets.forEach((b) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "bucket-row" + (state.activeBucket === b.index ? " active" : "");
      const dotClass = b.accepted > 0 ? "dot-amber" : b.rejected > 0 ? "dot-coral" : "dot-slate";
      btn.innerHTML = `
        <span class="bucket-label"><span class="dot ${dotClass}"></span>${b.label}</span>
        <span class="bucket-counts">${b.frames}${b.accepted ? ` · <span class="c-acc">${b.accepted}</span>` : ""}${b.rejected ? ` · <span class="c-rej">${b.rejected}</span>` : ""}</span>
      `;
      btn.addEventListener("click", () => {
        state.activeBucket = state.activeBucket === b.index ? null : b.index;
        renderTimeline();
        renderEventsList();
      });
      timelineGrid.appendChild(btn);
    });
  }

  function renderInspector() {
    const s = state.session;
    document.getElementById("inspector-title").textContent = s.title;
    document.getElementById("data-source-tag").textContent = s.sourceTag;
    scrubTotal.textContent = fmtSecDec(s.duration_s);

    const totalF = s.counts.accepted + s.counts.rejected;
    const pct = totalF > 0 ? Math.round((s.counts.accepted / totalF) * 100) : 0;
    document.getElementById("hero-value").textContent = `${pct}%`;
    document.getElementById("hero-sub").textContent = `de pulsaciones F aceptadas (${s.counts.accepted} de ${totalF})`;

    const totalBar = Math.max(1, totalF + s.counts.detections);
    const bar = document.getElementById("stacked-bar");
    bar.innerHTML = "";
    if (s.counts.accepted > 0) bar.innerHTML += `<span class="stacked-seg" style="width:${(s.counts.accepted / totalBar) * 100}%;background:${COLORS.accepted}"></span>`;
    if (s.counts.rejected > 0) bar.innerHTML += `<span class="stacked-seg" style="width:${(s.counts.rejected / totalBar) * 100}%;background:${COLORS.rejected}"></span>`;
    if (s.counts.detections > 0) bar.innerHTML += `<span class="stacked-seg" style="width:${(s.counts.detections / totalBar) * 100}%;background:${COLORS.detection}"></span>`;

    document.getElementById("legend-row").innerHTML = `
      <span class="legend-item"><span class="dot dot-slate"></span>frames ${s.counts.frames}</span>
      <span class="legend-item"><span class="dot dot-amber"></span>aceptadas ${s.counts.accepted}</span>
      <span class="legend-item"><span class="dot dot-coral"></span>rechazadas ${s.counts.rejected}</span>
      ${s.counts.detections ? `<span class="legend-item"><span class="dot dot-cyan"></span>detec. ${s.counts.detections}</span>` : ""}
    `;

    document.getElementById("waiting-list").innerHTML = s.waiting.map(([t, sub]) => `<li>${t}<span class="sub">${sub}</span></li>`).join("");
    document.getElementById("integrity-list").innerHTML = s.integrity.map(([t, sub]) => `<li>${t}<span class="sub">${sub}</span></li>`).join("");
    document.getElementById("timing-list").innerHTML = `
      <li><span class="k">Tasa del loop</span><span class="v">${s.timing.loop_fps} fps</span></li>
      <li><span class="k">Latencia software</span><span class="v">${s.timing.latency_median_ms !== null ? `${s.timing.latency_median_ms} ms` : "n/d"}</span></li>
      <li><span class="k">Resolución</span><span class="v">${s.timing.resolution}</span></li>
      <li><span class="k">Refractario</span><span class="v">${s.timing.refractory_ms} ms</span></li>
    `;

    renderSelectedNode();
    drawSparkline();
  }

  function renderSelectedNode() {
    const box = document.getElementById("selected-node-content");
    const ev = state.session._geom.find((x) => x.id === state.selectedNodeId);
    if (!ev) {
      box.innerHTML = `<div class="sel-meta">Haz clic en cualquier punto del campo o de la lista de Eventos para inspeccionar su tiempo y nivel de verificación.</div>`;
      return;
    }
    const dotClass = ev.kind === "accepted" ? "dot-amber" : ev.kind === "rejected" ? "dot-coral" : ev.kind === "detection" ? "dot-cyan" : "dot-slate";
    box.innerHTML = `
      <div class="sel-title"><span class="dot ${dotClass}" style="margin-right:6px;"></span>${ev.label}</div>
      <div class="sel-meta">
        t_s: ${ev.t_s.toFixed(3)} s${ev.frame_index !== null ? ` · frame: #${ev.frame_index}` : ""}<br/>
        ${ev.latency_ms ? `latencia: ${ev.latency_ms} ms<br/>` : ""}
        ${ev.verification}<br/>
        ${ev.detail}
      </div>
    `;
  }

  function renderEventsList() {
    const items = filteredEvents();
    document.getElementById("events-count-label").textContent = `${items.length} mostrados`;
    const list = document.getElementById("event-list");
    list.innerHTML = "";
    items.slice(0, 220).forEach((ev) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "event-row" + (ev.id === state.selectedNodeId ? " selected" : "");
      const dotClass = ev.kind === "accepted" ? "dot-amber" : ev.kind === "rejected" ? "dot-coral" : ev.kind === "detection" ? "dot-cyan" : "dot-slate";
      btn.innerHTML = `
        <span class="event-time">${ev.t_s.toFixed(3)} s</span>
        <span class="event-kind"><span class="dot ${dotClass}"></span>${KIND_LABELS[ev.kind]}</span>
        <span>${ev.label}</span>
        <span class="event-time">${ev.frame_index !== null ? `#${ev.frame_index}` : ""}</span>
      `;
      btn.addEventListener("click", () => {
        state.selectedNodeId = ev.id;
        renderSelectedNode();
        renderEventsList();
      });
      list.appendChild(btn);
    });
  }

  function renderStaticViews() {
    document.getElementById("detector-metrics").innerHTML = `
      <div class="metric-card"><div class="m-label">Parse + warm-up (sintético)</div><div class="m-val">0.091 s</div><div class="m-note">Hilo principal · probe 2026-12-23</div></div>
      <div class="metric-card"><div class="m-label">detect() mediana (ceros)</div><div class="m-val">56.9 ms</div><div class="m-note">n=20 · rango 56.2–78.5 ms</div></div>
      <div class="metric-card"><div class="m-label">detect() mediana (patrón)</div><div class="m-val">57.8 ms</div><div class="m-note">n=20 · rango 56.6–63.1 ms</div></div>
      <div class="metric-card"><div class="m-label">Memoria pico (RSS)</div><div class="m-val">398 MiB</div><div class="m-note">416,940,032 bytes · sin cámara</div></div>
    `;
    const rows = (arr) => arr.map(([t, b, bc, d]) => `
      <div class="info-row">
        <div class="info-row-top"><span class="info-title">${t}</span><span class="badge ${bc}">${b}</span></div>
        <div class="info-desc">${d}</div>
      </div>`).join("");
    document.getElementById("roadmap-list").innerHTML = rows(ROADMAP);
    document.getElementById("backlog-list").innerHTML = rows(BACKLOG);
    document.getElementById("privacy-list").innerHTML = rows(PRIVACY);
  }

  function loadSession(sessionObj) {
    sessionObj._geom = buildGeometry(sessionObj);
    state.session = sessionObj;
    state.activeBucket = null;
    state.playhead = 1.0;
    scrubRange.value = "1000";
    scrubCurrent.textContent = fmtSecDec(sessionObj.duration_s);
    const firstAcc = sessionObj._geom.find((e) => e.kind === "accepted");
    state.selectedNodeId = firstAcc ? firstAcc.id : (sessionObj._geom[0]?.id || null);
    renderTimeline();
    renderInspector();
    renderEventsList();
  }
  window.FocusBCI_loadSession = loadSession;

  // Simulador HUD Lente (regla refractaria de 500 ms + barra y reloj local)
  const hudRing = document.getElementById("hud-progress-ring");
  const hudRefStatus = document.getElementById("hud-ref-status");
  const hudReticle = document.getElementById("hud-reticle");
  const hudBarFill = document.getElementById("hud-bar-fill");
  const hudViewport = document.getElementById("ar-viewport");
  const hudClock = document.getElementById("hud-clock");
  const RING_CIRCUMFERENCE = 2 * Math.PI * 46;

  function updateHudClock() {
    if (!hudClock) return;
    const d = new Date();
    hudClock.textContent = `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;
  }
  updateHudClock();
  setInterval(updateHudClock, 15000);

  function updateHudCounts() {
    document.getElementById("hud-acc-count").textContent = String(state.hud.accepted);
    document.getElementById("hud-rej-count").textContent = String(state.hud.rejected);
    const total = state.hud.accepted + state.hud.rejected;
    if (hudBarFill) hudBarFill.style.width = `${total > 0 ? Math.round((state.hud.accepted / total) * 100) : 0}%`;
  }

  const hudIrisRings = document.querySelectorAll(".hud-iris-ring");
  const explorerIrisGroups = document.querySelectorAll(".explorer-iris-track");
  const appShell = document.querySelector(".app-shell");
  const hudFsBtn = document.getElementById("hud-fullscreen-btn");
  const hudFsLabel = document.getElementById("hud-fs-label");

  function setHudFullscreen(on) {
    if (!appShell) return;
    appShell.classList.toggle("hud-fullscreen", on);
    if (hudFsBtn) hudFsBtn.setAttribute("aria-pressed", String(on));
    if (hudFsLabel) hudFsLabel.textContent = on ? "Salir" : "Expandir";
    resizeCanvas();
  }

  if (hudFsBtn) {
    hudFsBtn.addEventListener("click", () => {
      const next = !appShell?.classList.contains("hud-fullscreen");
      setHudFullscreen(next);
    });
  }

  function pulseHudIris(cls) {
    if (!hudIrisRings.length) return;
    hudIrisRings.forEach((ring) => {
      ring.classList.remove("pulse-acc", "pulse-rej");
      void ring.offsetWidth;
      ring.classList.add(cls);
      setTimeout(() => ring.classList.remove(cls), 360);
    });
  }

  function triggerHudF() {
    const now = performance.now();
    const diff = now - state.hud.lastFTime;
    state.hud.lastFTime = now;
    if (diff < state.hud.refractoryMs) {
      state.hud.rejected++;
      hudRefStatus.textContent = "Rechazada";
      hudRefStatus.style.color = COLORS.rejected;
      hudRefStatus.classList.remove("hud-state-ready");
      pulseHudIris("pulse-rej");
    } else {
      state.hud.accepted++;
      hudRefStatus.textContent = "Aceptada";
      hudRefStatus.style.color = COLORS.accepted;
      hudRefStatus.classList.remove("hud-state-ready");
      hudReticle.classList.add("pulse");
      pulseHudIris("pulse-acc");
      setTimeout(() => hudReticle.classList.remove("pulse"), 400);
    }
    updateHudCounts();
  }
  document.getElementById("hud-press-f-btn").addEventListener("click", triggerHudF);

  const hudBoxesBtn = document.getElementById("hud-toggle-boxes-btn");
  if (hudBoxesBtn && hudViewport) {
    hudBoxesBtn.addEventListener("click", () => {
      const hidden = hudViewport.classList.toggle("hide-boxes");
      hudBoxesBtn.setAttribute("aria-pressed", String(!hidden));
    });
  }

  const hudResetBtn = document.getElementById("hud-reset-btn");
  if (hudResetBtn) {
    hudResetBtn.addEventListener("click", () => {
      state.hud.accepted = 0;
      state.hud.rejected = 0;
      state.hud.lastFTime = -9999;
      hudRefStatus.textContent = "Lista";
      hudRefStatus.style.color = "";
      hudRefStatus.classList.add("hud-state-ready");
      updateHudCounts();
    });
  }

  function findNodeAt(mx, my) {
    let best = null, bestDist = 13;
    for (let i = state.projectedNodes.length - 1; i >= 0; i--) {
      const it = state.projectedNodes[i];
      const d = Math.hypot(it.sx - mx, it.sy - my);
      if (d < bestDist) { bestDist = d; best = it; }
    }
    return best;
  }

  canvasStage.addEventListener("pointerdown", (e) => {
    state.isDragging = true;
    state.lastPointer = { x: e.clientX, y: e.clientY };
    state.dragMoved = false;
  });
  window.addEventListener("pointermove", (e) => {
    const rect = canvasStage.getBoundingClientRect();
    const mx = e.clientX - rect.left, my = e.clientY - rect.top;
    if (state.isDragging && state.vizMode === "orbital") {
      const dx = e.clientX - state.lastPointer.x, dy = e.clientY - state.lastPointer.y;
      if (Math.hypot(dx, dy) > 2) state.dragMoved = true;
      state.yaw += dx * 0.006;
      state.pitch = Math.max(-1.25, Math.min(1.25, state.pitch + dy * 0.006));
      state.lastPointer = { x: e.clientX, y: e.clientY };
      return;
    }
    if (state.view === "explorer" && mx >= 0 && my >= 0 && mx <= rect.width && my <= rect.height) {
      const hit = findNodeAt(mx, my);
      state.hoveredNodeId = hit ? hit.ev.id : null;
      if (hit) {
        canvasStage.style.cursor = "pointer";
        tooltip.classList.remove("hidden");
        tooltip.style.left = `${Math.min(rect.width - 250, mx + 14)}px`;
        tooltip.style.top = `${Math.max(10, my - 10)}px`;
        tooltip.innerHTML = `${hit.ev.label}<div class="tt-sub">t=${hit.ev.t_s.toFixed(3)}s · ${hit.ev.verification}</div>`;
      } else {
        canvasStage.style.cursor = state.vizMode === "orbital" ? "grab" : "default";
        tooltip.classList.add("hidden");
      }
    }
  });
  window.addEventListener("pointerup", (e) => {
    if (!state.isDragging) return;
    state.isDragging = false;
    if (!state.dragMoved) {
      const rect = canvasStage.getBoundingClientRect();
      const hit = findNodeAt(e.clientX - rect.left, e.clientY - rect.top);
      if (hit) {
        state.selectedNodeId = hit.ev.id;
        renderSelectedNode();
        renderEventsList();
      }
    }
  });
  canvasStage.addEventListener("wheel", (e) => {
    e.preventDefault();
    state.zoom = Math.max(0.65, Math.min(1.85, state.zoom - e.deltaY * 0.0008));
  }, { passive: false });

  // Navegación principal + selector superior FocusBCI / Focus Vision
  let lastBciView = "explorer";
  const brandTabs = document.querySelectorAll(".brand-tab");

  function setActiveView(target) {
    state.view = target;
    const isVision = target === "focus-vision";
    if (!isVision) lastBciView = target;

    brandTabs.forEach((tab) => {
      const active = tab.dataset.brand === (isVision ? "vision" : "bci");
      tab.classList.toggle("active", active);
      tab.setAttribute("aria-selected", String(active));
    });
    document.querySelectorAll("#nav-list .nav-item").forEach((b) => {
      b.classList.toggle("active", !isVision && b.dataset.view === target);
    });
    document.querySelectorAll(".view").forEach((v) => v.classList.toggle("active", v.id === `view-${target}`));
    if (target === "explorer") resizeCanvas();
    if (target === "events") renderEventsList();
    if (target === "compare") renderCompareView();
    if (isVision && window.FocusVision_onShow) window.FocusVision_onShow();
  }

  brandTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      setActiveView(tab.dataset.brand === "vision" ? "focus-vision" : lastBciView);
    });
  });

  document.querySelectorAll("#nav-list .nav-item").forEach((btn) => {
    btn.addEventListener("click", () => {
      setActiveView(btn.dataset.view);
    });
  });

  // Selector de modo visual
  document.querySelectorAll(".mode-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.vizMode = btn.dataset.viz;
      document.querySelectorAll(".mode-btn").forEach((b) => b.classList.toggle("active", b === btn));
    });
  });

  const rotBtn = document.getElementById("toggle-rotate-btn");
  rotBtn.addEventListener("click", () => {
    state.autoRotate = !state.autoRotate;
    rotBtn.setAttribute("aria-pressed", String(state.autoRotate));
  });
  document.getElementById("reset-view-btn").addEventListener("click", () => {
    state.yaw = 0.45; state.pitch = 0.52; state.zoom = 1.0; state.activeBucket = null; state.playhead = 1.0;
    scrubRange.value = "1000";
    scrubCurrent.textContent = fmtSecDec(state.session.duration_s);
    renderTimeline(); renderEventsList();
  });

  const filtersBtn = document.getElementById("toggle-filters-btn");
  filtersBtn.addEventListener("click", () => {
    const open = filterStrip.classList.toggle("hidden") === false;
    filtersBtn.setAttribute("aria-expanded", String(open));
  });
  document.querySelectorAll("#filter-strip .chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      const k = chip.dataset.filter;
      state.filters[k] = !state.filters[k];
      chip.classList.toggle("active", state.filters[k]);
      renderEventsList();
    });
  });
  document.getElementById("ctrl-glow").addEventListener("input", (e) => { state.glow = Number(e.target.value) / 100; });
  document.getElementById("ctrl-size").addEventListener("input", (e) => { state.nodeSize = Number(e.target.value) / 10; });
  document.getElementById("ctrl-links").addEventListener("change", (e) => { state.showLinks = e.target.checked; });

  // Scrubber
  function setPlayIcon() {
    playIcon.innerHTML = state.playing
      ? '<rect x="4" y="3" width="3" height="10" fill="currentColor" stroke="none"/><rect x="9" y="3" width="3" height="10" fill="currentColor" stroke="none"/>'
      : '<polygon points="4.5,3 13,8 4.5,13" fill="currentColor" stroke="none"/>';
    playBtn.setAttribute("aria-pressed", String(state.playing));
  }
  playBtn.addEventListener("click", () => {
    if (state.playhead >= 0.999) state.playhead = 0;
    state.playing = !state.playing;
    setPlayIcon();
  });
  scrubRange.addEventListener("input", (e) => {
    state.playing = false;
    setPlayIcon();
    state.playhead = Number(e.target.value) / 1000;
    scrubCurrent.textContent = fmtSecDec(state.playhead * state.session.duration_s);
    drawSparkline();
  });
  const speeds = [0.5, 1, 2, 4];
  speedBtn.addEventListener("click", () => {
    const i = (speeds.indexOf(state.playSpeed) + 1) % speeds.length;
    state.playSpeed = speeds[i];
    speedBtn.textContent = `${state.playSpeed}×`;
  });

  // Búsqueda sincronizada
  const sideSearch = document.getElementById("sidebar-search-input");
  const evSearch = document.getElementById("events-search-input");
  function syncSearch(val) {
    state.searchQuery = val;
    if (sideSearch.value !== val) sideSearch.value = val;
    if (evSearch.value !== val) evSearch.value = val;
    renderEventsList();
  }
  sideSearch.addEventListener("input", (e) => syncSearch(e.target.value));
  evSearch.addEventListener("input", (e) => syncSearch(e.target.value));

  document.getElementById("clear-selection-btn").addEventListener("click", () => {
    state.selectedNodeId = null; renderSelectedNode(); renderEventsList();
  });

  const valBanner = document.getElementById("validation-banner");
  const valText = document.getElementById("validation-text");
  const valCloseBtn = document.getElementById("validation-close-btn");
  const dropOverlay = document.getElementById("drop-overlay");
  const compareContainer = document.getElementById("compare-container");
  const compareClearBtn = document.getElementById("compare-clear-btn");
  const compareNote = document.getElementById("compare-validation-note");

  if (valCloseBtn && valBanner) {
    valCloseBtn.addEventListener("click", () => valBanner.classList.add("hidden"));
  }

  function showValidationBanner(fileName, v) {
    if (!valBanner || !valText || !v) return;
    const warn = v.invalidLines > 0 || !v.hasSessionStart || !v.schemaMatch;
    valBanner.classList.toggle("warn", warn);
    const parts = [
      `${fileName}: ${v.validLines}/${v.totalLines} líneas válidas`,
    ];
    if (v.invalidLines > 0) parts.push(`${v.invalidLines} descartadas`);
    if (v.unknownTypes > 0) parts.push(`${v.unknownTypes} tipos desconocidos`);
    parts.push(v.schemaMatch ? "esquema v1 OK" : "sin etiqueta focusbci.session.v1");
    valText.textContent = parts.join(" · ");
    valBanner.classList.remove("hidden");
  }

  function fmtDelta(a, b, unit, invertGood) {
    if (typeof a !== "number" || typeof b !== "number" || Number.isNaN(a) || Number.isNaN(b)) {
      return { text: "—", cls: "" };
    }
    const diff = b - a;
    if (Math.abs(diff) < 0.0005) return { text: `0 ${unit}`.trim(), cls: "" };
    const sign = diff > 0 ? "+" : "";
    const txt = `${sign}${Number.isInteger(diff) ? diff : diff.toFixed(2)} ${unit}`.trim();
    const good = invertGood ? diff < 0 : diff > 0;
    return { text: txt, cls: good ? "pos" : "neg" };
  }

  function renderCompareView() {
    if (!compareContainer) return;
    const a = state.session;
    const b = state.compareSession;
    if (compareClearBtn) compareClearBtn.classList.toggle("hidden", !b);

    if (!b) {
      if (compareNote) compareNote.textContent = `Sesión A activa: ${a.title}.`;
      compareContainer.innerHTML = `<div class="compare-empty">Carga una segunda sesión local (<code>.jsonl</code>) para comparar duración, tasa del loop, latencia mediana y eventos F frente a <strong>${a.title}</strong>. Todo permanece solo en memoria del navegador.</div>`;
      return;
    }

    if (compareNote) compareNote.textContent = `Comparando ${a.title} vs. ${b.title} (solo en memoria).`;

    const pct = (s) => {
      const tot = s.counts.accepted + s.counts.rejected;
      return tot > 0 ? (s.counts.accepted / tot) * 100 : null;
    };
    const rows = [
      ["Duración (s)", a.duration_s.toFixed(2), b.duration_s.toFixed(2), fmtDelta(a.duration_s, b.duration_s, "s", false)],
      ["Tasa del loop", `${a.timing.loop_fps} fps`, `${b.timing.loop_fps} fps`, fmtDelta(a.timing.loop_fps, b.timing.loop_fps, "fps", false)],
      ["Latencia mediana", a.timing.latency_median_ms !== null ? `${a.timing.latency_median_ms} ms` : "n/d", b.timing.latency_median_ms !== null ? `${b.timing.latency_median_ms} ms` : "n/d", fmtDelta(a.timing.latency_median_ms, b.timing.latency_median_ms, "ms", true)],
      ["Frames totales", a.counts.frames, b.counts.frames, fmtDelta(a.counts.frames, b.counts.frames, "", false)],
      ["F aceptadas", a.counts.accepted, b.counts.accepted, fmtDelta(a.counts.accepted, b.counts.accepted, "", false)],
      ["F rechazadas (<500 ms)", a.counts.rejected, b.counts.rejected, fmtDelta(a.counts.rejected, b.counts.rejected, "", true)],
      ["% aceptación F", pct(a) !== null ? `${pct(a).toFixed(1)}%` : "n/d", pct(b) !== null ? `${pct(b).toFixed(1)}%` : "n/d", fmtDelta(pct(a), pct(b), "pp", false)],
      ["Detecciones", a.counts.detections, b.counts.detections, fmtDelta(a.counts.detections, b.counts.detections, "", false)],
      ["Resolución", a.timing.resolution, b.timing.resolution, { text: a.timing.resolution === b.timing.resolution ? "igual" : "distinta", cls: "" }],
      ["Refractario", `${a.timing.refractory_ms} ms`, `${b.timing.refractory_ms} ms`, { text: String(a.timing.refractory_ms) === String(b.timing.refractory_ms) ? "igual" : "distinto", cls: "" }],
    ];

    const vLine = (s) => s.validation
      ? `${s.validation.validLines}/${s.validation.totalLines} líneas válidas${s.validation.invalidLines ? ` · ${s.validation.invalidLines} desc.` : ""}`
      : "Agregados documentados (demo)";

    compareContainer.innerHTML = `
      <div class="compare-grid">
        <div class="compare-card">
          <div class="compare-card-title">Sesión A · ${a.title}</div>
          <div class="compare-card-sub">${vLine(a)}</div>
        </div>
        <div class="compare-card">
          <div class="compare-card-title">Sesión B · ${b.title}</div>
          <div class="compare-card-sub">${vLine(b)}</div>
        </div>
      </div>
      <div class="compare-rows">
        <div class="compare-row head">
          <span>Métrica</span>
          <span>Sesión A</span>
          <span>Sesión B</span>
          <span>Delta (B − A)</span>
        </div>
        ${rows.map(([label, va, vb, d]) => `
          <div class="compare-row">
            <span>${label}</span>
            <span class="compare-val">${va}</span>
            <span class="compare-val">${vb}</span>
            <span><span class="delta-chip ${d.cls}">${d.text}</span></span>
          </div>
        `).join("")}
      </div>
    `;
  }

  function handleLocalFile(file, target) {
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      const parsed = parseLocalJsonl(String(reader.result || ""), file.name);
      if (target === "compare") {
        state.compareSession = parsed;
        renderCompareView();
      } else {
        loadSession(parsed);
        showValidationBanner(file.name, parsed.validation);
        renderCompareView();
      }
    };
    reader.readAsText(file);
  }

  document.getElementById("jsonl-input").addEventListener("change", (e) => {
    handleLocalFile(e.target.files?.[0], "main");
    e.target.value = "";
  });

  const compareInput = document.getElementById("compare-input");
  if (compareInput) {
    compareInput.addEventListener("change", (e) => {
      handleLocalFile(e.target.files?.[0], "compare");
      e.target.value = "";
    });
  }
  if (compareClearBtn) {
    compareClearBtn.addEventListener("click", () => {
      state.compareSession = null;
      renderCompareView();
    });
  }

  // Drag & drop de archivos .jsonl locales sobre Explorador
  let dragDepth = 0;
  const workspaceEl = document.querySelector(".workspace");
  if (workspaceEl && dropOverlay) {
    workspaceEl.addEventListener("dragenter", (e) => {
      e.preventDefault();
      dragDepth++;
      if (state.view === "explorer") dropOverlay.classList.remove("hidden");
    });
    workspaceEl.addEventListener("dragover", (e) => {
      e.preventDefault();
    });
    workspaceEl.addEventListener("dragleave", () => {
      dragDepth = Math.max(0, dragDepth - 1);
      if (dragDepth === 0) dropOverlay.classList.add("hidden");
    });
    workspaceEl.addEventListener("drop", (e) => {
      e.preventDefault();
      dragDepth = 0;
      dropOverlay.classList.add("hidden");
      const file = e.dataTransfer?.files?.[0];
      if (!file) return;
      handleLocalFile(file, state.view === "compare" ? "compare" : "main");
    });
  }
  renderCompareView();

  window.addEventListener("keydown", (e) => {
    const inInput = ["INPUT", "TEXTAREA"].includes(document.activeElement?.tagName);
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
      e.preventDefault(); sideSearch.focus(); return;
    }
    if (e.key === "Escape") {
      if (appShell?.classList.contains("hud-fullscreen")) { setHudFullscreen(false); return; }
      state.selectedNodeId = null; renderSelectedNode(); renderEventsList(); return;
    }
    if (inInput) return;
    if (state.view === "hud" && e.key.toLowerCase() === "f") { triggerHudF(); return; }
    if (e.code === "Space") {
      e.preventDefault();
      state.autoRotate = !state.autoRotate;
      rotBtn.setAttribute("aria-pressed", String(state.autoRotate));
    } else if (e.key.toLowerCase() === "r") {
      state.yaw = 0.45; state.pitch = 0.52; state.zoom = 1.0;
    }
  });

  let lastTs = performance.now();
  function loop(now) {
    const dt = Math.min(0.05, (now - lastTs) / 1000);
    lastTs = now;

    if (state.playing) {
      state.playhead += (dt * state.playSpeed) / Math.max(1, state.session.duration_s);
      if (state.playhead >= 1) { state.playhead = 1; state.playing = false; setPlayIcon(); }
      scrubRange.value = String(Math.round(state.playhead * 1000));
      scrubCurrent.textContent = fmtSecDec(state.playhead * state.session.duration_s);
      drawSparkline();
    }

    if (state.autoRotate && !state.isDragging && state.view === "explorer" && state.vizMode === "orbital") {
      state.yaw += dt * 0.14;
    }
    if (state.view === "explorer") {
      drawMain();
      if (explorerIrisGroups.length) {
        if (state.vizMode === "orbital") {
          const ox = Math.sin(state.yaw) * 14;
          const oy = Math.max(-8, Math.min(8, (state.pitch - 0.52) * 10));
          const tf = `translate(${ox.toFixed(1)}px, ${oy.toFixed(1)}px)`;
          explorerIrisGroups.forEach((g) => { g.style.transform = tf; });
        } else {
          explorerIrisGroups.forEach((g) => { g.style.transform = "translate(0px, 0px)"; });
        }
      }
    }

    // Arco refractario en vivo dentro del simulador HUD
    if (state.view === "hud") {
      const elapsed = now - state.hud.lastFTime;
      const frac = Math.min(1, elapsed / state.hud.refractoryMs);
      hudRing.style.strokeDashoffset = String(RING_CIRCUMFERENCE * (1 - frac));
      if (frac >= 1 && hudReticle.classList.contains("pulse") === false && hudRefStatus.textContent !== "Lista") {
        hudRefStatus.textContent = "Lista";
        hudRefStatus.style.color = "";
        hudRefStatus.classList.add("hud-state-ready");
      }
    }

    requestAnimationFrame(loop);
  }

  window.addEventListener("resize", resizeCanvas);
  renderStaticViews();
  loadSession(state.session);
  resizeCanvas();
  requestAnimationFrame(loop);
})();
