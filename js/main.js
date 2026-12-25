// 1. Introduction  2. Démo du prix
{
const root = document.documentElement;
const byId = (id) => document.getElementById(id);
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

/* ---------- 1. Introduction ----------
   Quatre phrases passent pendant que l'aquarelle se peint, de Toulouse vers la droite.
   La peinture n'avance jamais plus vite que le chargement réel du site. */
const introLines = ["Bonjour.", "Je suis Pierre.", "J'écris du code.", "Et un livre."];
const line = byId("introLine");
const painting = byId("painting");
let introRun = 0; // change à chaque lancement : un ancien passage s'arrête de lui-même
let loadedPart = 0; // de 0 à 1
let spokenPart = 0; // de 0 à 1

function paint() {
  painting.style.setProperty("--paint", Math.min(loadedPart, spokenPart));
}

// On suit de vraies ressources : les polices et les images qui ne sont pas « lazy ».
function trackLoading() {
  const images = [...document.images].filter((image) => image.loading !== "lazy");
  const tasks = [document.fonts.ready, ...images.map((image) => image.decode().catch(() => {}))];
  let done = 0;
  tasks.forEach((task) => task.then(() => {
    done += 1;
    loadedPart = done / tasks.length;
    paint();
  }));
  return Promise.all(tasks);
}

function endIntro() {
  introRun += 1;
  line.classList.remove("show");
  painting.style.removeProperty("--paint"); // retour à la valeur normale : tout est peint
  root.classList.remove("intro-on");
}

async function playIntro() {
  const run = ++introRun;
  spokenPart = 0;
  const loaded = trackLoading();
  await document.fonts.ready;
  for (const [index, text] of introLines.entries()) {
    if (run !== introRun) return;
    spokenPart = (index + 1) / introLines.length;
    paint();
    line.textContent = text;
    line.classList.add("show");
    await wait(900);
    if (run !== introRun) return;
    line.classList.remove("show");
    await wait(350);
  }
  await loaded;
  if (run === introRun) endIntro();
}

// Un clic, une touche ou un geste de défilement suffit pour passer.
const skipIfPlaying = () => { if (root.classList.contains("intro-on")) endIntro(); };
byId("intro").addEventListener("click", skipIfPlaying);
addEventListener("keydown", (event) => { if (event.key !== "Tab") skipIfPlaying(); });
addEventListener("wheel", skipIfPlaying, { passive: true });
addEventListener("touchmove", skipIfPlaying, { passive: true });

byId("introReplay").addEventListener("click", () => {
  scrollTo({ top: 0, behavior: "instant" });
  root.classList.add("intro-on");
  playIntro();
});

if (root.classList.contains("intro-on")) playIntro();

/* ---------- 2. Démo du prix ----------
   Mêmes règles que Vite & Gourmand (backend/utils/prix.js), en centimes. */
const MIN_GUESTS = 8;
const EXTRA_GUESTS_FOR_DISCOUNT = 5;
const PRICE_PER_GUEST = 7500; // 75 € par personne, en centimes
const guestsInput = byId("guests");
const formatEuros = (cents) => new Intl.NumberFormat("fr-FR", {
  style: "currency", currency: "EUR", minimumFractionDigits: cents % 100 ? 2 : 0,
}).format(cents / 100);

function updatePrice() {
  const guests = Number(guestsInput.value);
  const discountFrom = MIN_GUESTS + EXTRA_GUESTS_FOR_DISCOUNT;
  const full = guests * PRICE_PER_GUEST;
  const discount = guests >= discountFrom ? Math.round(full * 0.1) : 0;

  byId("guestsLabel").textContent = guests;
  byId("price").textContent = formatEuros(full - discount);
  byId("discountLabel").textContent = discount
    ? `Réduction de 10 % comprise, soit ${formatEuros(discount)} de moins.`
    : `À partir de ${discountFrom} convives, le prix baisse de 10 %.`;
}
guestsInput.addEventListener("input", updatePrice);
updatePrice();
}
