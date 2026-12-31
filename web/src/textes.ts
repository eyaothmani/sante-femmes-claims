import type { CodeVerdict, Question } from "./api";

const nombre = new Intl.NumberFormat("fr-FR");
const decimale = new Intl.NumberFormat("fr-FR", { maximumFractionDigits: 1 });
const pluriel = new Intl.PluralRules("fr-FR");

export const n = (v: number) => nombre.format(v);
export const d = (v: number) => decimale.format(v);
export const pct = (v: number) => `${decimale.format(v)}\u00a0%`;
export const compter = (v: number, un: string, plusieurs: string) =>
  `${n(v)} ${pluriel.select(v) === "one" ? un : plusieurs}`;

/** Hauteur d'une barre au-dessus de son étiquette d'année (1,75rem dans styles.css). */
export const hauteurBarre = (v: number, max: number) => `calc((100% - 1.75rem) * ${v / max})`;

/** Le chiffre à montrer : celui de la relecture quand elle existe, sinon celui du modèle. */
export const mesure = (q: Question, periode: "avant" | "apres") => q.controle?.[periode] ?? q[periode]!;

export const VERDICTS: Record<CodeVerdict, string> = {
  progresse: "En nette hausse",
  peut_etre: "Hausse à confirmer",
  stable: "Pas de vrai changement",
  recule: "En baisse",
  trop_faible: "Mesure trop fragile",
  surestime: "Presque rien, après relecture",
  non_mesuree: "Pas encore mesurée",
};

export function phrase(q: Question): string {
  switch (q.verdict) {
    case "progresse":
      return `La recherche en parle ${d(q.rapport!)} fois plus qu'avant 2017.`;
    case "peut_etre":
      return "La part augmente, mais notre second contrôle ne le confirme pas.";
    case "stable":
      return "Depuis 2017, la place de cette question n'a pas vraiment changé.";
    case "recule":
      return "La recherche en parle moins qu'avant 2017.";
    case "surestime":
      return `Après relecture, environ ${n(q.controle!.apres.articles)} articles en parlent vraiment.`;
    case "trop_faible":
      return "Notre modèle se trompe trop sur cette question pour conclure.";
    case "non_mesuree":
      return "Nous n'avons pas encore assez d'exemples pour la mesurer.";
  }
}
