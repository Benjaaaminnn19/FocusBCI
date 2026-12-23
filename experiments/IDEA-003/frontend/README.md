# FocusBCI — IDEA-003 Frontend Prototype

Standalone visual frontend separated from the backend (`src/`), created by **Gemini** as part of the project role split:

- **Gemini**: visual design and frontend UI (`experiments/IDEA-003/frontend/`)
- **Claude**: logic, algorithms, backend, session schema, and unit tests (`src/`, `tests/`)
- **Codex**: research, literature review, and protocol documentation

Nothing in `src/`, `tests/`, `models/`, or `data/sessions/` was modified.

## How to open (100% local, zero dependencies)

Open `experiments/IDEA-003/frontend/index.html` directly in your browser (double-click in Finder or run from Terminal):

```sh
open experiments/IDEA-003/frontend/index.html
```

- **Zero network / zero CDN**: enforces a strict `Content-Security-Policy` (`default-src 'none'; connect-src 'none'`).
- **Load real local data**: click **Open local .jsonl** in the bottom-left sidebar and pick any `focusbci.session.v1` file from `data/sessions/`. It is parsed strictly in browser memory and never uploaded.
- **Default view**: loads documented aggregate totals from Session 2 (`1018` frames, `6` accepted `F`, `29` rejected `F`, `29.93 fps`, `0.112 ms`). Individual dot positions in the default demo are explicitly labelled as illustrative.

## Backend Integration Contract (for Claude)

When wiring a real backend exporter or adapter, pass a normalized object to:

```js
window.FocusBCI_loadSession({
  title: "Session title",
  sourceTag: "Short provenance label",
  isIllustrative: false,
  duration_s: 33.95,
  counts: { frames: 1018, accepted: 6, rejected: 29, detections: 0 },
  timing: {
    loop_fps: 29.93,
    latency_median_ms: 0.112,
    latency_range_ms: "0.071–0.139 ms",
    resolution: "1920x1080",
    refractory_ms: 500
  },
  waiting: [["Title", "Subtitle"]],
  integrity: [["Title", "Subtitle"]],
  events: [
    {
      id: "unique-id",
      kind: "frame" | "accepted" | "rejected" | "detection",
      t_s: 18.387,
      frame_index: 550,
      label: "You pressed F (accepted)",
      detail: "Short factual description",
      verification: "Phase 2 · Level 4 verified"
    }
  ]
});
```

## Design Rules Respected

- No brain, spine, or neuron imagery implying neural data.
- Always states `"You pressed F"` (manual keypress proxy), never thought detection.
- Displays actual verification levels (1–4) and marks missing phases (`Phase 4`) as not started.
- Excludes `person` and stores/transmits nothing.
