import { type FormEvent, type ReactNode, useRef, useState } from "react";
import type { Question } from "../api";
import { compter, mesure, n, pct, VERDICTS } from "../textes";
import { Bouton, Message, Squelette } from "../ui";

interface Reponse {
  anglais: string;
  traduit: boolean;
  hors_liste: boolean;
  terrain: "peu" | "moyen" | "beaucoup" | null;
  questions: { id: number; note: number }[];
  articles: { pmid: string; annee: number; titre: string; revue: string; essai: boolean }[];
  essais: { nct: string; titre: string; debut: string; pays: string; lien: string }[];
}
interface Phrase {
  texte: string;
  sources: number[];
}
interface Resume {
  connu: Phrase[];
  manque: Phrase[];
  pmids: string[];
}
type Etat<T> = { etat: "vide" | "attente" } | { etat: "erreur"; message: string } | { etat: "pret"; donnees: T };

const EXEMPLES = [
  "A saliva test to detect endometriosis in teenagers",
  "Training school nurses to recognise endometriosis early",
  "Yoga to reduce fatigue in women with endometriosis",
];
const TERRAIN = {
  peu: ["Peu d'articles proches.", "C'est peut-être une piste. Vérifie quand même les titres ci-dessous."],
  moyen: ["Quelques articles proches.", "Lis-les avant de commencer, ils disent souvent ce qui manque."],
  beaucoup: ["Beaucoup d'articles proches.", "Cherche ce que ton idée ajoute, avec les titres ci-dessous."],
} as const;

async function poster<T>(url: string, corps: object): Promise<Etat<T>> {
  try {
    const r = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(corps) });
    const donnees = await r.json();
    if (r.ok) return { etat: "pret", donnees };
    return { etat: "erreur", message: typeof donnees.detail === "string" ? donnees.detail : "Écris entre 10 et 600 caractères." };
  } catch {
    return { etat: "erreur", message: "Le serveur ne répond pas. Vérifie que sa fenêtre est encore ouverte." };
  }
}

const lien = (pmid: string) => `https://pubmed.ncbi.nlm.nih.gov/${pmid}/`;

export function Idee({ questions }: { questions: Question[] }) {
  const [texte, setTexte] = useState("");
  const [reponse, setReponse] = useState<Etat<Reponse>>({ etat: "vide" });
  const [resume, setResume] = useState<Etat<Resume>>({ etat: "vide" });
  const demande = useRef(0);

  async function chercher(idee: string) {
    const numero = ++demande.current;
    setResume({ etat: "vide" });
    setReponse({ etat: "attente" });
    const r = await poster<Reponse>("/api/idee", { texte: idee });
    if (numero === demande.current) setReponse(r);
  }
  async function resumer(r: Reponse) {
    const numero = demande.current;
    setResume({ etat: "attente" });
    const s = await poster<Resume>("/api/idee/resume", { texte: r.anglais, pmids: r.articles.slice(0, 8).map((a) => a.pmid) });
    if (numero === demande.current) setResume(s);
  }
  const envoyer = (e: FormEvent) => {
    e.preventDefault();
    if (texte.trim().length >= 10) void chercher(texte.trim());
  };

  return (
    <div className="cadre detail idee">
      <header>
        <h1 tabIndex={-1}>Ton idée répond à quelle question des patientes ?</h1>
        <p className="aide">
          Décris une idée de recherche. Tu vois si elle rejoint une des 10 questions, ce qui existe déjà, et ce qui se
          prépare.
        </p>
      </header>
      <form onSubmit={envoyer} className="idee-form">
        <label htmlFor="idee">Mon idée, en une phrase</label>
        <textarea id="idee" rows={3} maxLength={600} value={texte} placeholder={EXEMPLES[0]} onChange={(e) => setTexte(e.target.value)} />
        <p className="note">En anglais. Le français et l'arabe marchent aussi si une clé Gemini est installée.</p>
        <div className="idee-actions">
          <button type="submit" className="pilule" disabled={texte.trim().length < 10 || reponse.etat === "attente"}>
            {reponse.etat === "attente" ? "Recherche en cours" : "Relier mon idée"}
          </button>
        </div>
        <div className="exemples">
          <span>Ou essaie{"\u00a0:"}</span>
          {EXEMPLES.map((x) => (
            <Bouton
              key={x}
              onClick={() => {
                setTexte(x);
                void chercher(x);
              }}
            >
              {x}
            </Bouton>
          ))}
        </div>
      </form>
      {reponse.etat === "attente" && <Squelette lignes={4} hauteur="5rem" />}
      {reponse.etat === "erreur" && <Message titre="Ça n'a pas marché." texte={reponse.message} />}
      {reponse.etat === "pret" && (
        <Resultat r={reponse.donnees} idee={texte} questions={questions} resume={resume} resumer={() => void resumer(reponse.donnees)} />
      )}
    </div>
  );
}

function Resultat(p: { r: Reponse; idee: string; questions: Question[]; resume: Etat<Resume>; resumer: () => void }) {
  const { r, resume } = p;
  return (
    <div className="fiche">
      <p className="fiche-idee">
        <strong>L'idée{"\u00a0:"}</strong> {r.anglais}
      </p>
      <section className="bilan" aria-label="Question des patientes">
        {r.hors_liste ? (
          <>
            <h2>Cette idée ne rejoint aucune des 10 questions.</h2>
            <p className="note">Ça ne veut pas dire qu'elle est mauvaise. La plus proche est affichée ci-dessous.</p>
          </>
        ) : (
          <h2>Les patientes l'ont demandé.</h2>
        )}
        <ul className="liens-questions">
          {r.questions.map((x) => {
            const q = p.questions.find((y) => y.id === x.id)!;
            return (
              <li key={x.id}>
                <a href={`#/question/${x.id}`}>
                  Question {x.id}{"\u00a0: "}
                  {q.court}
                </a>
                <p>
                  {q.apres && `${pct(mesure(q, "apres").part)} des articles depuis 2018. ${VERDICTS[q.verdict]}. `}
                  {q.essais_apres !== null && `${compter(q.essais_apres, "essai publié", "essais publiés")}. `}
                  {`${compter(q.etudes_en_cours, "étude en cours", "études en cours")}.`}
                </p>
              </li>
            );
          })}
        </ul>
      </section>
      <section aria-labelledby="titre-proches">
        <h2 id="titre-proches">{r.terrain ? TERRAIN[r.terrain][0] : "Les articles les plus proches."}</h2>
        <p className="intro">{r.terrain ? TERRAIN[r.terrain][1] : "Lis les titres pour voir ce qui a déjà été fait."}</p>
        <Liste>
          {r.articles.map((a) => (
            <li key={a.pmid}>
              <a href={lien(a.pmid)} target="_blank" rel="noreferrer">
                {a.titre}
              </a>
              <span lang="fr">
                {a.revue}, {a.annee}
                {a.essai && ", essai tiré au sort"}
              </span>
            </li>
          ))}
        </Liste>
      </section>
      <section aria-labelledby="titre-resume">
        <h2 id="titre-resume">Ce qu'on sait, ce qui manque.</h2>
        {resume.etat === "vide" && (
          <>
            <p className="intro">
              Une IA lit les 8 premiers résumés. Chaque phrase donne ses sources. Une phrase sans source est supprimée.
            </p>
            <Bouton onClick={p.resumer}>Résumer ces articles</Bouton>
          </>
        )}
        {resume.etat === "attente" && <Squelette lignes={3} hauteur="3.5rem" />}
        {resume.etat === "erreur" && <Message titre="Pas de résumé." texte={resume.message} action={<Bouton onClick={p.resumer}>Réessayer</Bouton>} />}
        {resume.etat === "pret" && <Synthese s={resume.donnees} />}
      </section>
      <section aria-labelledby="titre-essais">
        <h2 id="titre-essais">Ce qui se prépare.</h2>
        {r.essais.length ? (
          <>
            <p className="intro">Les études en cours les plus proches, dans le registre ClinicalTrials.gov.</p>
            <Liste>
              {r.essais.map((e) => (
                <li key={e.nct}>
                  <a href={e.lien} target="_blank" rel="noreferrer">
                    {e.titre}
                  </a>
                  <span lang="fr">{[e.nct, e.pays.split("|").slice(0, 3).join(", "), e.debut && `début ${e.debut}`].filter(Boolean).join(", ")}</span>
                </li>
              ))}
            </Liste>
          </>
        ) : (
          <p className="intro">Les études en cours ne sont pas encore installées. Lance installer_outil.bat.</p>
        )}
      </section>
      <p className="note">
        Fiche faite à partir de {n(r.articles.length)} articles PubMed proches, choisis par un modèle qui peut se tromper.
        Ce n'est pas une revue complète, ni un conseil médical.
      </p>
      <Bouton onClick={() => print()}>Imprimer la fiche, ou l'enregistrer en PDF</Bouton>
    </div>
  );
}

function Liste({ children }: { children: ReactNode }) {
  return (
    <ul className="groupe articles" lang="en">
      {children}
    </ul>
  );
}

function Synthese({ s }: { s: Resume }) {
  const bloc = (titre: string, phrases: Phrase[]) => (
    <div>
      <h3>{titre}</h3>
      {phrases.length ? (
        <ul>
          {phrases.map((x, i) => (
            <li key={i}>
              {x.texte}{" "}
              {x.sources.map((k) => (
                <a key={k} href={lien(s.pmids[k - 1]!)} target="_blank" rel="noreferrer" aria-label={`Source ${k}`}>
                  [{k}]
                </a>
              ))}
            </li>
          ))}
        </ul>
      ) : (
        <p>Ces articles n'en parlent pas.</p>
      )}
    </div>
  );
  return (
    <div className="synthese">
      {bloc("Déjà connu", s.connu)}
      {bloc("Ce qui manque encore", s.manque)}
    </div>
  );
}
