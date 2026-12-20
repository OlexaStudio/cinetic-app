// Fake backend for screenshots: stands in for window.pywebview.api with made-up films.
// The scene comes from the URL: ?scene=form|form-filled|run|done&theme=dark|light&lang=en&stage=0..5&elapsed=SECONDS&tab=en
(function () {
  const P = new URLSearchParams(location.search);
  const scene = P.get("scene") || "form";
  const theme = P.get("theme") || "dark";
  const lang = P.get("lang") || "en";
  const stage = +(P.get("stage") || 0);
  const elapsed = +(P.get("elapsed") || 0);
  document.documentElement.dataset.theme = theme;

  const A = "assets/";
  const STAGES = ["plan", "project", "animation", "sound", "render", "qa", "done"];
  const vid = (l) => ({ lang: l, video: `/demo/halo-notes-${l}.mp4`, video_url: A + "halo.mp4" });
  const FILMS = [
    { id: "f1", product: "Halo Notes", created: "2026-12-18T14:20:00", kind: "teaser", format: "16x9", duration: "30",
      langs: ["en", "de", "uk"], status: "done", videos: ["en", "de", "uk"].map(vid), video: "/demo/halo-notes-en.mp4",
      thumb_url: A + "thumb-halo.jpg", path: "/demo/halo" },
    { id: "f2", product: "Northwind Coffee", created: "2026-12-16T10:05:00", kind: "vertical", format: "9x16", duration: "20",
      langs: ["en"], status: "done", videos: [{ lang: "en", video: "/demo/coffee.mp4", video_url: A + "halo.mp4" }],
      video: "/demo/coffee.mp4", thumb_url: A + "thumb-coffee.jpg", path: "/demo/coffee" },
    { id: "f3", product: "Pixel Bakery", created: "2026-12-12T18:40:00", kind: "feature", format: "1x1", duration: "15",
      langs: ["fr"], status: "done", videos: [{ lang: "fr", video: "/demo/bakery.mp4", video_url: A + "halo.mp4" }],
      video: "/demo/bakery.mp4", thumb_url: A + "thumb-bakery.jpg", path: "/demo/bakery" },
    { id: "f4", product: "Trailhead Maps", created: "2026-12-10T09:15:00", kind: "teaser", format: "16x9", duration: "25",
      langs: ["en"], status: "stopped", videos: [], video: null, thumb_url: null, path: "/demo/maps" },
  ];
  const running = scene === "run";
  const films = running
    ? [{ id: "run", product: "Halo Notes", created: "2026-12-20T19:00:00", status: "running", videos: [], langs: ["en", "de", "uk"] }]
        .concat(FILMS.slice(1))
    : FILMS;

  const LOG = [
    { t: "info", k: "session", a: "claude-opus-5-5" },
    { t: "tool", k: "skill", a: "cinetic" },
    { t: "text", a: "Three concepts for Halo Notes. Going with \"one thought, many lists\": a single sentence that splits into tidy lists as the camera pulls back." },
    { t: "tool", k: "bash", a: "Draw techniques for a 30 s launch teaser" },
    { t: "tool", k: "bash", a: "Create the Remotion project from the kit" },
    { t: "tool", k: "write", a: "BEATS.md" },
    { t: "tool", k: "write", a: "Film.tsx" },
    { t: "tool", k: "edit", a: "timeline.ts" },
    { t: "tool", k: "bash", a: "Measure the user's track: 128 BPM, start at 0:42" },
    { t: "tool", k: "bash", a: "Place sound cues on the beat grid" },
    { t: "tool", k: "bash", a: "Render half-size preview" },
    { t: "tool", k: "task", a: "Critic pass: pacing and joins" },
    { t: "text", a: "Preview reads well. Tightening the second turn by 6 frames and re-rendering." },
  ];
  const logCount = [3, 5, 8, 10, 11, 13][Math.min(stage, 5)];

  const api = {
    init: async () => ({
      settings: {
        ui_lang: lang, theme,
        last: { kind: "teaser", format: "16x9", duration: "30", text_langs: ["en", "de", "uk"], sound: true, fast: true,
                use_colors: true, c1: "#ff6a2b", c2: "#0b0b10", brand: "", music: "own", music_file: "/demo/brand-theme.mp3",
                music_name: "brand-theme.mp3", music_start: "0:42", music_len: 204 },
      },
      problems: [], films, running,
    }),
    films: async () => films,
    poll: async (cursor) => ({
      events: cursor ? [] : LOG.slice(0, logCount),
      cursor: logCount,
      state: { status: "running", film_id: "run", product: "Halo Notes", stage: STAGES[stage], max_stage: stage,
               started: Date.now() / 1000 - elapsed },
    }),
    save_settings: async () => true, set_theme: async () => true, start: async () => ({ ok: true, film_id: "run" }),
    stop: async () => true, export: async () => ({ ok: true, name: "halo-notes-en.mp3", size: "0.6 MB" }),
    open_path: async () => {}, reveal: async () => {}, open_folder: async () => {},
    pick_images: async () => [], pick_music: async () => null,
  };
  window.pywebview = { api };
  window.__demo = { scene, P };
  addEventListener("DOMContentLoaded", () => dispatchEvent(new Event("pywebviewready")));
})();
