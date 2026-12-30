-- Part des affirmations incorrectes ou trompeuses, par langue et type de source.
-- Les affirmations non vérifiables ne comptent pas dans le dénominateur.
SELECT
    s.language,
    s.source_type,
    COUNT(DISTINCT s.source_id) AS n_sources,
    COUNT(*) FILTER (WHERE f.label <> 'non_verifiable') AS n_jugees,
    COUNT(*) FILTER (WHERE f.label IN ('incorrecte', 'trompeuse')) AS n_problemes,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE f.label IN ('incorrecte', 'trompeuse'))
        / NULLIF(COUNT(*) FILTER (WHERE f.label <> 'non_verifiable'), 0),
        1
    ) AS pct_problemes
FROM final_labels AS f
JOIN claims  AS c USING (claim_id)
JOIN sources AS s USING (source_id)
GROUP BY s.language, s.source_type
ORDER BY pct_problemes DESC NULLS LAST;
