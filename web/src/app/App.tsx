import { useEffect, useRef, useSyncExternalStore } from "react";
import { type Resultats, useApi } from "../api";
import { Bouton, Message, Squelette } from "../ui";
import { Accueil } from "./Accueil";
import { Atelier } from "./Atelier";
import { Detail } from "./Detail";
import { Idee } from "./Idee";

const ecouter = (f: () => void) => {
  addEventListener("hashchange", f);
  return () => removeEventListener("hashchange", f);
};
const lireAdresse = () => location.hash;

export function App() {
  const adresse = useSyncExternalStore(ecouter, lireAdresse);
  const numero = Number(/^#\/question\/(\d+)$/.exec(adresse)?.[1] ?? 0);
  const idee = adresse === "#/idee";
  const atelier = adresse === "#/atelier";
  const page = idee ? -1 : atelier ? -2 : numero;
  const { donnees, erreur, reessayer } = useApi<Resultats>("/api/resultats");
  const contenu = useRef<HTMLElement>(null);
  const precedent = useRef(page);
  const question = donnees?.questions.find((q) => q.id === numero);

  useEffect(() => {
    document.title = idee ? "Mon idée | Promesse tenue ?" : atelier ? "Notre Top 10 | Promesse tenue ?" : question ? `${question.court} | Promesse tenue ?` : "Promesse tenue ?";
  }, [question, idee, atelier]);

  // Un changement de page se comporte comme une vraie page : en haut, et lu à voix haute.
  useEffect(() => {
    if (precedent.current === page) return;
    precedent.current = page;
    if (page || adresse === "#/") scrollTo(0, 0);
    else document.getElementById(adresse.slice(1))?.scrollIntoView();
    contenu.current?.querySelector<HTMLElement>("h1")?.focus({ preventScroll: true });
  }, [page, adresse]);

  // Adresse ouverte directement sur une partie de l'accueil : elle n'existe qu'une fois les données là.
  useEffect(() => {
    if (donnees && /^#[a-z]/.test(location.hash)) document.getElementById(location.hash.slice(1))?.scrollIntoView();
  }, [donnees]);

  return (
    <>
      <button type="button" className="aller-contenu" onClick={() => contenu.current?.focus()}>
        Aller au contenu
      </button>
      <header className="barre">
        <nav aria-label="Menu principal">
          <a href="#/" className="marque" onClick={() => scrollTo(0, 0)}>
            <img src="/icone.svg" alt="" width="22" height="22" />
            Promesse tenue&nbsp;?
          </a>
          <a href="#/idee" className="menu garder">
            Mon idée
          </a>
          <a href="#/atelier" className="menu">
            Voter en groupe
          </a>
          <a href="#elles" className="menu">
            Et elles ?
          </a>
          <a href="#promesses" className="menu">
            Promesses
          </a>
          <a href="#questions" className="menu">
            Les 10 questions
          </a>
          <a href="#methode" className="menu">
            Méthode
          </a>
          <a href="/api/resultats.csv" download className="pilule petite">
            Télécharger
          </a>
        </nav>
      </header>
      <main ref={contenu} tabIndex={-1}>
        {erreur ? (
          <div className="cadre attente">
            <Message
              titre="Les résultats ne se chargent pas."
              texte="Le serveur ne répond pas. Vérifie que sa fenêtre est encore ouverte."
              action={<Bouton onClick={reessayer}>Réessayer</Bouton>}
            />
          </div>
        ) : !donnees ? (
          <div className="cadre attente">
            <Squelette lignes={6} hauteur="5rem" />
          </div>
        ) : idee ? (
          <Idee questions={donnees.questions} />
        ) : atelier ? (
          <Atelier questions={donnees.questions} />
        ) : question ? (
          <Detail key={question.id} question={question} meta={donnees.meta} />
        ) : (
          <Accueil resultats={donnees} />
        )}
      </main>
      <footer className="pied">
        <div className="cadre">
          <p>
            Ce site compte des articles. Il ne donne aucun conseil médical. Pour ta santé, parle à un médecin ou à une
            sage-femme.
          </p>
          {donnees && (
            <p>
              Sources{"\u00a0: "}
              <a href={donnees.meta.source}>la liste de 2017</a>, <a href={donnees.meta.publication}>The Lancet</a> et{" "}
              <a href="https://pubmed.ncbi.nlm.nih.gov/">PubMed</a>.
            </p>
          )}
        </div>
      </footer>
    </>
  );
}
