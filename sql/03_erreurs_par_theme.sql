-- Sur quels thèmes trouve-t-on le plus d'affirmations incorrectes ou trompeuses ?
SELECT
    s.disease,
    c.theme,
    COUNT(*) FILTER (WHERE f.label <> 'non_verifiable') AS n_jugees,
    COUNT(*) FILTER (WHERE f.label = 'incorrecte')      AS n_incorrectes,
    COUNT(*) FILTER (WHERE f.label = 'trompeuse')       AS n_trompeuses
FROM final_labels AS f
JOIN claims  AS c USING (claim_id)
JOIN sources AS s USING (source_id)
GROUP BY s.disease, c.theme
ORDER BY n_incorrectes + n_trompeuses DESC, s.disease, c.theme;
