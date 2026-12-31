import { useDeferredValue, useState } from "react";
import { type PageArticles, useApi } from "../api";
import { compter, n } from "../textes";
import { Bouton, Interrupteur, Message, Segments, Squelette } from "../ui";

const PERIODES = [
  ["toutes", "Toutes"],
  ["avant", "Avant 2017"],
  ["apres", "Après 2017"],
] as const;

export function Articles({ numero }: { numero: number }) {
  const [periode, setPeriode] = useState<(typeof PERIODES)[number][0]>("toutes");
  const [essais, setEssais] = useState(false);
  const [gratuits, setGratuits] = useState(false);
  const [saisie, setSaisie] = useState("");
  const [page, setPage] = useState(1);
  const recherche = useDeferredValue(saisie.trim().slice(0, 100));
  const filtres = new URLSearchParams({ periode, essais: String(essais), gratuits: String(gratuits), recherche, page: String(page) });
  const { donnees, enCours, erreur, reessayer } = useApi<PageArticles>(`/api/questions/${numero}/articles?${filtres}`);

  return (
    <section aria-labelledby="titre-articles">
      <h2 id="titre-articles">Les articles</h2>
      <p className="intro">
        Classés par le modèle, qui peut se tromper. Chaque titre ouvre la fiche PubMed, en anglais.
      </p>
      <form className="filtres" role="search" onSubmit={(e) => e.preventDefault()}>
        <input
          type="search"
          value={saisie}
          placeholder="Chercher un mot du titre, en anglais"
          aria-label="Chercher un mot du titre, en anglais"
          onChange={(e) => {
            setSaisie(e.target.value);
            setPage(1);
          }}
        />
        <Segments
          nom="periode"
          legende="Période"
          choix={PERIODES}
          valeur={periode}
          onChange={(v) => {
            setPeriode(v);
            setPage(1);
          }}
        />
        <Interrupteur
          actif={essais}
          onChange={(v) => {
            setEssais(v);
            setPage(1);
          }}
        >
          Essais tirés au sort
        </Interrupteur>
        <Interrupteur
          actif={gratuits}
          onChange={(v) => {
            setGratuits(v);
            setPage(1);
          }}
        >
          Lisibles gratuitement
        </Interrupteur>
      </form>
      {erreur ? (
        <Message
          titre="La liste ne se charge pas."
          texte="Le serveur ne répond pas."
          action={<Bouton onClick={reessayer}>Réessayer</Bouton>}
        />
      ) : !donnees ? (
        <Squelette lignes={6} hauteur="4rem" />
      ) : donnees.total === 0 ? (
        <Message titre="Aucun article." texte="Essaie un autre mot, ou enlève un filtre." />
      ) : (
        <div aria-busy={enCours}>
          <p role="status" className="total">
            {compter(donnees.total, "article", "articles")}
          </p>
          <ul className="groupe articles" lang="en">
            {donnees.articles.map((a) => (
              <li key={a.pmid}>
                <a href={`https://pubmed.ncbi.nlm.nih.gov/${a.pmid}/`} target="_blank" rel="noreferrer">
                  {a.titre}
                </a>
                <span lang="fr">
                  {a.revue}, {a.annee}
                  {a.essai && ", essai tiré au sort"}
                  {a.gratuit && ", gratuit"}
                  {a.retire && <strong className="retire"> Article retiré par la revue</strong>}
                </span>
              </li>
            ))}
          </ul>
          {donnees.pages > 1 && (
            <nav className="pages" aria-label="Pages de la liste">
              <Bouton disabled={page <= 1} onClick={() => setPage(page - 1)}>
                Précédents
              </Bouton>
              <span>
                Page {n(donnees.page)} sur {n(donnees.pages)}
              </span>
              <Bouton disabled={page >= donnees.pages} onClick={() => setPage(page + 1)}>
                Suivants
              </Bouton>
            </nav>
          )}
        </div>
      )}
    </section>
  );
}
