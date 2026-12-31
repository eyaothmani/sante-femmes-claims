import { type CSSProperties, useState } from "react";
import type { Regards } from "../api";
import { compter, hauteurBarre, n, pct } from "../textes";
import { Bouton, Segments } from "../ui";

const CHOIX = [
  ["toutes", "Toutes"],
  ["oui", "Essayées"],
  ["non", "Rien trouvé"],
] as const;
const DEBUT = 8;
const lien = (pmid: string) => `https://pubmed.ncbi.nlm.nih.gov/${pmid}/`;

export function Promesses({ regards: r }: { regards: Regards }) {
  const [vue, setVue] = useState<(typeof CHOIX)[number][0]>("toutes");
  const [tout, setTout] = useState(false);
  const essayee = (p: Regards["pistes"][number]) => p.essais.length + p.publies.length > 0;
  const oui = r.pistes.filter(essayee).length;
  const liste = r.pistes.filter((p) => vue === "toutes" || essayee(p) === (vue === "oui"));
  const max = Math.max(...r.promesses.map((x) => x.part));
  // L'année en cours et la dernière complète ne se comparent pas : on cite la dernière complète.
  const avant = r.promesses.find((x) => x.annee === 2016)!;
  const apres = r.promesses.find((x) => x.annee === 2025)!;

  return (
    <section className="promesses" id="promesses" aria-labelledby="titre-promesses">
      <div className="cadre">
        <h2 id="titre-promesses">Des promesses, et après&nbsp;?</h2>
        <p className="intro">
          «&nbsp;Une nouvelle piste de traitement&nbsp;». En {avant.annee}, {pct(avant.part)} des articles finissaient sur
          une phrase de ce genre. En {apres.annee}, {pct(apres.part)}.
        </p>
        <div className="promesses-annees" role="img" aria-label={`Part des articles qui promettent un traitement, de ${pct(r.promesses[0]!.part)} en ${r.promesses[0]!.annee} à ${pct(apres.part)} en ${apres.annee}`}>
          {r.promesses.map((x, i) => (
            <div key={x.annee} data-apres={x.annee >= 2017}>
              <span style={{ blockSize: hauteurBarre(x.part, max) }} />
              <small>{i % 3 === 0 ? x.annee : ""}</small>
            </div>
          ))}
        </div>
        <p className="note">
          Sans compter les revues de littérature. Repérage par mots dans les deux dernières phrases du résumé. Sur 45
          résumés relus, 38 étaient bien des promesses.
        </p>

        <div className="pistes-tete">
          <h3>
            {n(r.pistes.length)} pistes. {n(oui)} essayées chez des femmes.
          </h3>
          <p>
            Pour les {n(r.pistes.length - oui)} autres, nous n'avons trouvé aucune étude chez des femmes. Une silhouette pour
            chaque piste.
          </p>
          <div className="pistes-foule" aria-hidden="true">
            {r.pistes.map((p, i) => (
              <svg key={p.nom} viewBox="0 0 20 30" data-plein={i < oui} style={{ "--i": i } as CSSProperties}>
                <circle cx="10" cy="6" r="5" />
                <path d="M10 12c5 0 7 4 8 17H2c1-13 3-17 8-17z" />
              </svg>
            ))}
          </div>
        </div>
        <div className="filtres">
          <Segments
            nom="pistes"
            legende="Quelles pistes afficher"
            choix={CHOIX}
            valeur={vue}
            onChange={(v) => {
              setVue(v);
              setTout(false);
            }}
          />
          <p role="status">{compter(liste.length, "piste", "pistes")}, la plus ancienne d'abord</p>
        </div>
        <ul className="groupe pistes">
          {(tout ? liste : liste.slice(0, DEBUT)).map((p) => (
            <li key={p.nom}>
              <strong>{p.nom}</strong>
              <a href={lien(p.pmid)} target="_blank" rel="noreferrer">
                Promise en {p.debut}
              </a>
              <span>
                {p.essais[0] ? (
                  <a href={`https://clinicaltrials.gov/study/${p.essais[0]}`} target="_blank" rel="noreferrer">
                    {compter(p.essais.length, "étude inscrite", "études inscrites")}
                  </a>
                ) : p.publies[0] ? (
                  <a href={lien(p.publies[0])} target="_blank" rel="noreferrer">
                    {compter(p.publies.length, "article chez des femmes", "articles chez des femmes")}
                  </a>
                ) : (
                  "Rien trouvé chez des femmes"
                )}
              </span>
            </li>
          ))}
        </ul>
        {!tout && liste.length > DEBUT && (
          <div className="pages">
            <Bouton onClick={() => setTout(true)}>Voir les {liste.length} pistes</Bouton>
          </div>
        )}
        <p className="note">
          <strong>Ce n'est pas une liste de traitements.</strong> «&nbsp;Essayée&nbsp;» ne veut pas dire que ça marche. Les
          pistes sont les substances nommées dans le titre d'un article, cherchées par une IA dans ClinicalTrials.gov et
          dans nos articles. D'autres registres existent, et une piste récente n'a pas encore eu le temps d'être essayée.
        </p>
      </div>
    </section>
  );
}
