import { useState } from "react";
import { type Suite, useApi } from "../api";
import { compter } from "../textes";
import { Bouton, Message, Squelette } from "../ui";

const DEBUT = 5;

export function EnCours({ numero }: { numero: number }) {
  const { donnees, erreur, reessayer } = useApi<Suite>(`/api/questions/${numero}/suite`);
  const [tout, setTout] = useState(false);
  const etudes = donnees?.etudes ?? [];
  const neufs = donnees?.nouveautes.articles ?? [];

  return (
    <section aria-labelledby="titre-encours">
      <h2 id="titre-encours">Ce qui se prépare.</h2>
      {erreur ? (
        <Message titre="Les études ne se chargent pas." texte="Le serveur ne répond pas." action={<Bouton onClick={reessayer}>Réessayer</Bouton>} />
      ) : !donnees ? (
        <Squelette lignes={DEBUT} hauteur="4.5rem" />
      ) : (
        <>
          <p className="intro">
            {etudes.length
              ? `${compter(etudes.length, "étude en cours", "études en cours")} dans le registre ClinicalTrials.gov, les plus récentes d'abord.`
              : "Aucune étude en cours trouvée sur cette question dans le registre ClinicalTrials.gov."}
          </p>
          {etudes.length > 0 && (
            <ul className="groupe articles" lang="en">
              {(tout ? etudes : etudes.slice(0, DEBUT)).map((e) => (
                <li key={e.nct}>
                  <a href={e.lien} target="_blank" rel="noreferrer">
                    {e.titre}
                  </a>
                  <span lang="fr">
                    {[e.nct, e.pays.slice(0, 3).join(", "), e.debut && `début ${e.debut}`, e.tirage_au_sort && "tirée au sort"].filter(Boolean).join(", ")}
                  </span>
                </li>
              ))}
            </ul>
          )}
          {!tout && etudes.length > DEBUT && (
            <div className="pages">
              <Bouton onClick={() => setTout(true)}>Voir les {etudes.length} études</Bouton>
            </div>
          )}
          {neufs.length > 0 && (
            <>
              <h3 className="neufs">Arrivés dans PubMed le mois dernier</h3>
              <ul className="groupe articles" lang="en">
                {neufs.map((a) => (
                  <li key={a.pmid}>
                    <a href={`https://pubmed.ncbi.nlm.nih.gov/${a.pmid}/`} target="_blank" rel="noreferrer">
                      {a.titre}
                    </a>
                    <span>{a.revue}</span>
                  </li>
                ))}
              </ul>
            </>
          )}
        </>
      )}
    </section>
  );
}
