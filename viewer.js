const TOTAL = Number(window.DECK_TOTAL) || 1;
const DESIGN_W = 960;
const DESIGN_H = 540;

const iframe = document.getElementById("slide");
const counter = document.getElementById("counter");
const frameWrap = document.getElementById("frame-wrap");

function currentPage() {
  if (typeof window.DECK_PAGE === "number") return window.DECK_PAGE;
  const m = location.pathname.match(/\/(\d+)\/?$/);
  if (m) return Math.min(TOTAL, Math.max(1, parseInt(m[1], 10)));
  return 1;
}

function slideSrc(page) {
  return `../slides-en/slide-${String(page).padStart(2, "0")}.html`;
}

function deckBasePath() {
  const withoutPage = location.pathname.replace(/\/\d+\/?(?:index\.html)?$/, "");
  return withoutPage.replace(/\/$/, "");
}

function pageUrl(page) {
  const n = ((page - 1 + TOTAL) % TOTAL) + 1;
  return `${deckBasePath()}/${n}/`;
}

function fitSlide() {
  const doc = iframe.contentDocument;
  if (!doc) return;

  const body = doc.body;
  const html = doc.documentElement;
  const scale = Math.min(
    frameWrap.clientWidth / DESIGN_W,
    frameWrap.clientHeight / DESIGN_H,
  );

  html.style.margin = "0";
  html.style.padding = "0";
  html.style.width = "100%";
  html.style.height = "100%";
  html.style.overflow = "hidden";

  body.style.margin = "0";
  body.style.width = `${DESIGN_W}px`;
  body.style.height = `${DESIGN_H}px`;
  body.style.position = "absolute";
  body.style.left = "50%";
  body.style.top = "50%";
  body.style.transform = `translate(-50%, -50%) scale(${scale})`;
  body.style.transformOrigin = "center center";

  const bg = getComputedStyle(body).backgroundColor;
  const bgImg = getComputedStyle(body).backgroundImage;
  if (bgImg && bgImg !== "none") {
    html.style.background = bgImg;
    html.style.backgroundSize = "cover";
  } else if (bg && bg !== "rgba(0, 0, 0, 0)") {
    html.style.background = bg;
  } else {
    html.style.background = "#ffffff";
  }
}

function update() {
  const page = currentPage();
  iframe.src = slideSrc(page);
  counter.textContent = `${page} / ${TOTAL}`;
  document.title = `Kurashicom Partnership — ${page} / ${TOTAL}`;
}

function goToPage(page) {
  const n = ((page - 1 + TOTAL) % TOTAL) + 1;
  const target = pageUrl(n);
  if (location.pathname !== target && !location.pathname.endsWith(`${n}/index.html`)) {
    location.href = target;
    return;
  }
  window.DECK_PAGE = n;
  update();
}

iframe.addEventListener("load", () => {
  requestAnimationFrame(fitSlide);
});

window.addEventListener("resize", fitSlide);

document.getElementById("prev").addEventListener("click", () => {
  goToPage(currentPage() - 1);
});

document.getElementById("next").addEventListener("click", () => {
  goToPage(currentPage() + 1);
});

document.addEventListener("keydown", (e) => {
  if (e.key === "ArrowLeft") document.getElementById("prev").click();
  if (e.key === "ArrowRight") document.getElementById("next").click();
});

window.addEventListener("popstate", update);

update();
