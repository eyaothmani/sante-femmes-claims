import type { Question, Resultats } from "./api";
import { compter, n, pct } from "./textes";

export const DESTINATAIRES = {
  ministere: ["Un ministère de la santé", "Madame, Monsieur,", "d'inscrire cette question parmi les priorités de recherche en santé des femmes"],
  financeur: ["Un organisme qui finance la recherche", "Madame, Monsieur,", "d'ouvrir un appel à projets sur cette question"],
  hopital: ["Un hôpital ou une université", "Madame, Monsieur,", "de nous dire si une équipe de votre établissement pourrait travailler sur cette question"],
} as const;
export type Destinataire = keyof typeof DESTINATAIRES;

const AIDE_PAYS = "d'après l'adresse des auteurs dans PubMed";

/** Chaque chiffre de la lettre vient des résultats publiés sur le site. Rien n'est écrit par une IA. */
export function ecrireLettre(o: {
  question: Question;
  resultats: Resultats;
  destinataire: Destinataire;
  association: string;
  pays: string;
}): string {
  const { question: q, resultats: r } = o;
  const [, appel, demande] = DESTINATAIRES[o.destinataire];
  const nom = o.association.trim();
  const relu = q.controle;
  const fiable = q.avant && q.apres && !relu && q.verdict !== "trop_faible";
  const p = r.regards?.pays.find((x) => x.nom === o.pays);
  const libre = r.regards?.gratuits.find((x) => x.id === q.id);

  const faits = [
    relu &&
      `Depuis 2018, environ ${n(relu.apres.articles)} articles sur ${n(r.meta.apres)} en parlent vraiment, soit ${pct(relu.apres.part)}. Ce nombre vient d'une relecture des titres faite par une IA.`,
    fiable &&
      `Depuis 2018, ${pct(q.apres!.part)} des articles sur l'endométriose en parlent, soit ${compter(q.apres!.articles, "article", "articles")} sur ${n(r.meta.apres)}. Entre 2008 et 2016, c'était ${pct(q.avant!.part)}.`,
    fiable && `Parmi eux, ${q.essais_apres ? compter(q.essais_apres, "essai tiré au sort", "essais tirés au sort") : "aucun essai tiré au sort"}.`,
    q.etudes_en_cours
      ? `${compter(q.etudes_en_cours, "étude est inscrite", "études sont inscrites")} comme étant en cours dans le registre ClinicalTrials.gov.`
      : "Nous n'avons trouvé aucune étude en cours sur cette question dans le registre ClinicalTrials.gov.",
    libre && libre.articles > 0 && !relu && `${pct(libre.part)} de ces articles peuvent être lus gratuitement par les patientes.`,
    p &&
      (p.questions[q.id]
        ? `${p.nom} : ${compter(p.questions[q.id]!, "article trouvé", "articles trouvés")} depuis 2008, ${AIDE_PAYS}.`
        : `${p.nom} : aucun article trouvé depuis 2008, ${AIDE_PAYS}.`),
  ].filter(Boolean);

  return `Objet : une question des patientes sur l'endométriose

${appel}

En 2017, des patientes et des soignants du Royaume-Uni et d'Irlande ont choisi ensemble les dix questions les plus importantes pour la recherche sur l'endométriose. ${nom ? `Au nom de ${nom}, nous vous écrivons` : "Nous vous écrivons"} au sujet de la question numéro ${q.id} : « ${q.court} ». ${q.aide}

Voici ce que montre un comptage des articles publiés :

${faits.map((x) => `- ${x}`).join("\n")}

Derrière ces chiffres, il y a des femmes qui attendent une réponse. Nous vous demandons ${demande}.

Nous serions heureuses d'en parler avec vous et de partager l'expérience des femmes que nous accompagnons.

Avec nos salutations respectueuses,

${nom || "[Nom de l'association]"}

Sources
Liste de 2017 : ${r.meta.publication}
Articles : PubMed, comptage du ${new Date(r.meta.date).toLocaleDateString("fr-FR")}
Études en cours : https://clinicaltrials.gov
Méthode : les articles sont classés par un modèle qui peut se tromper, à partir d'exemples préparés par une IA. Les études en cours ont été classées par une IA.`;
}
