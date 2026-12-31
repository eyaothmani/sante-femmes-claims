import { useEffect, useState } from "react";

export type CodeVerdict =
  | "progresse"
  | "peut_etre"
  | "stable"
  | "recule"
  | "trop_faible"
  | "surestime"
  | "non_mesuree";

export interface Mesure {
  articles: number;
  part: number;
}

/** Articles relus un par un, quand le modèle se trompe trop sur une question rare. */
export interface Relecture {
  reperes: number;
  justes: number;
  rates: number;
  articles: number;
  part: number;
}

export interface Question {
  id: number;
  court: string;
  aide: string;
  score: number | null;
  avant: Mesure | null;
  apres: Mesure | null;
  rapport: number | null;
  intervalle: [number, number] | null;
  mesh: number | null;
  essais_avant: number | null;
  essais_apres: number | null;
  annees: { annee: number; part: number; articles: number }[] | null;
  verdict: CodeVerdict;
  controle: { avant: Relecture; apres: Relecture; precision: number } | null;
  etudes_en_cours: number;
}

export interface Pays {
  nom: string;
  articles: number;
  cas_isoles: number;
  essais: number;
  questions: Record<string, number>;
}

export interface Regards {
  recents: number;
  animaux: { id: number; articles: number; part: number; seuls: number }[];
  participation: { pmid: string; annee: number; titre: string }[];
  absentes: { cle: string; nom: string; articles: number; part: number }[];
  pays: Pays[];
  cas_isoles: number;
  promesses: { annee: number; articles: number; part: number }[];
  pistes: { nom: string; debut: number; pmid: string; articles: number; essais: string[]; publies: string[] }[];
  gratuits: { id: number; articles: number; part: number }[];
  gratuits_total: number;
  retires: number;
  ignorance: {
    articles: number;
    sujets: { cle: string; nom: string; articles: number; annees: { annee: number; articles: number; part: number }[] }[];
  };
}

export interface Argent {
  depuis: number;
  projets: number;
  a_lire: number;
  millions: number;
  questions: { id: number; projets: number; millions: number; part: number }[];
}

export interface Comparaison {
  date: string;
  depuis: number;
  maladies: { nom: string; articles: number; animal: number; gratuit: number; essais: number; tunisie: number; etudes: number }[];
}

export interface Suite {
  etudes: { nct: string; titre: string; debut: string; lien: string; pays: string[]; tirage_au_sort: boolean }[];
  nouveautes: { date: string | null; jours: number; articles: { pmid: string; titre: string; revue: string }[] };
}

export interface Resultats {
  meta: {
    articles: number;
    avant: number;
    apres: number;
    periodes: { avant: [number, number]; apres: [number, number] };
    exemples: number;
    modele: string;
    candidats: number;
    score_moyen: number;
    date: string;
    source: string;
    publication: string;
  };
  questions: Question[];
  regards: Regards | null;
  maladies: Comparaison | null;
  argent: Argent | null;
  etudes: { total: number; a_lire: number; sans_question: number };
}

export interface PageArticles {
  total: number;
  page: number;
  pages: number;
  articles: {
    pmid: string;
    annee: number;
    titre: string;
    revue: string;
    essai: boolean;
    gratuit: boolean;
    retire: boolean;
    confiance: number;
  }[];
}

/** `donnees` garde la réponse précédente pendant un rechargement, pour que la page ne saute pas. */
export function useApi<T>(url: string) {
  const [reponse, setReponse] = useState<{ url: string; donnees: T } | null>(null);
  const [erreur, setErreur] = useState<string | null>(null);
  const [essai, setEssai] = useState(0);

  useEffect(() => {
    const arret = new AbortController();
    setErreur(null);
    fetch(url, { signal: arret.signal })
      .then((r) => {
        if (!r.ok) throw new Error(String(r.status));
        return r.json() as Promise<T>;
      })
      .then((donnees) => setReponse({ url, donnees }))
      .catch(() => {
        if (!arret.signal.aborted) setErreur(url);
      });
    return () => arret.abort();
  }, [url, essai]);

  return {
    donnees: reponse?.donnees ?? null,
    enCours: reponse?.url !== url && erreur !== url,
    erreur: erreur === url,
    reessayer: () => setEssai((n) => n + 1),
  };
}
