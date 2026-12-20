// Runs after the page script: fills the form or opens a view for the current demo scene.
setTimeout(() => {
  const { scene, P } = window.__demo;
  if (scene === "form-filled") {
    $("#product").value = "Halo Notes";
    $("#about").value = "A calm notes app for iPhone and Mac. Offline-first, instant search, private by default. For people who think in lists.";
    $("#brand").value = "Minimal, warm, lots of air";
    $("#url").value = "https://halonotes.example";
    F.logo = { path: "/demo/logo.png", name: "logo.png", thumb: "assets/logo.png", w: 1024, h: 1024 };
    F.photos = [1, 2, 3, 4].map((i) => ({ path: `/demo/p${i}.jpg`, name: `photo-${i}.jpg`, thumb: `assets/photo-${i}.jpg`, w: 2400, h: 1600 }));
    F.photos.push({ path: "/demo/p5.jpg", name: "old-photo.jpg", thumb: "assets/photo-5.jpg", w: 960, h: 640 });
    renderOptions();
  } else if (scene === "done") {
    showFilm("f1", true, P.get("tab") || "en");
    const v = $("#video");
    v.removeAttribute("src");   // show only the poster: no loading indicator in the screenshot
    v.poster = "assets/poster-halo.jpg";
    v.load();
  } else if (scene === "run") {
    $("#logcard").classList.add("open");
  }
}, 300);
