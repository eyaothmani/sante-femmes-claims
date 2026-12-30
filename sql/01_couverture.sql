-- Combien d'affirmations par type de source, langue et maladie ?
SELECT
    s.source_type,
    s.language,
    s.disease,
    COUNT(DISTINCT s.source_id) AS n_sources,
    COUNT(c.claim_id)           AS n_claims
FROM sources AS s
LEFT JOIN claims AS c USING (source_id)
WHERE s.source_type IN ('video', 'article')
GROUP BY ALL
ORDER BY s.source_type, s.language, s.disease;
