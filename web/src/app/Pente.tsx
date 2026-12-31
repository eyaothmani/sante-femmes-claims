import { useState } from "react";
import type { Question } from "../api";
import { compter, mesure, pct } from "../textes";

const ordinal = (v: number) => (v === 1 ? "1re" : `${v}e`);

/** À gauche l'ordre des patientes, à droite l'ordre de la recherche. Une ligne relie les deux. */
export function Pente({ questions }: { questions: Question[] }) {
  const droite = questions.filter((q) => q.apres).sort((x, y) => y.apres!.part - x.apres!.part);
  const rang = (id: number) => droite.findIndex((q) => q.id === id) + 1;
  // Au départ, on montre le plus grand écart entre les deux ordres, parmi les mesures fiables.
  const [active, setActive] = useState(() => {
    const ecart = (q: Question) => Math.abs(rang(q.id) - q.id);
    const fiables = droite.filter((q) => q.verdict !== "trop_faible");
    return (fiables.sort((x, y) => ecart(y) - ecart(x))[0] ?? questions[0]!).id;
  });
  const q = questions.find((x) => x.id === active)!;
  const place = rang(active);

  const ligne = (x: Question, cote: "gauche" | "droite") => (
    <li key={x.id}>
      <button
        type="button"
        className="arret"
        data-cote={cote}
        aria-pressed={x.id === active}
        onClick={() => setActive(x.id)}
        onPointerEnter={(e) => e.pointerType === "mouse" && setActive(x.id)}
      >
        {cote === "gauche" && <span className="arret-rang">{x.id}</span>}
        <span className="arret-nom">{x.court}</span>
        {cote === "droite" && <span className="arret-part">{pct(mesure(x, "apres").part)}</span>}
      </button>
    </li>
  );

  return (
    <section className="bloc-pente" aria-label="Comparer l'ordre des patientes et l'ordre de la recherche">
      <div className="pente">
      <div className="pente-titres">
        <h2>Ce qu'elles ont demandé</h2>
        <h2>Ce qui a été étudié</h2>
      </div>
      <div className="pente-corps">
        <ol>{questions.map((x) => ligne(x, "gauche"))}</ol>
        <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
          {[...droite]
            .sort((x, y) => Number(x.id === active) - Number(y.id === active))
            .map((x) => {
              const [y1, y2] = [x.id * 10 - 5, rang(x.id) * 10 - 5];
              return <path key={x.id} d={`M0 ${y1}C45 ${y1} 55 ${y2} 100 ${y2}`} data-active={x.id === active} vectorEffect="non-scaling-stroke" />;
            })}
        </svg>
        <ol>{droite.map((x) => ligne(x, "droite"))}</ol>
      </div>
      <p className="pente-phrase" aria-live="polite">
        <strong>{q.court}.</strong>{" "}
        {place
          ? `${ordinal(active)} pour les patientes, ${ordinal(place)} dans la recherche depuis 2018, avec ${compter(q.apres!.articles, "article repéré", "articles repérés")}. ${q.verdict === "trop_faible" ? "Mesure fragile, à lire avec prudence. " : q.controle ? `Après relecture, il en reste environ ${q.controle.apres.articles}. ` : ""}`
          : `${ordinal(active)} pour les patientes. Pas encore mesurée dans la recherche. `}
        <a href={`#/question/${active}`} className="suite">
          Voir le détail
        </a>
      </p>
      </div>
    </section>
  );
}
