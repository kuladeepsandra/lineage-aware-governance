-- Q3 oversight audit: applied changes that lack the human approval which properties S1 and S5 require.
--   S1: a production change to an asset of high effective risk needs the owner's approval.
--   S5: a destructive action, in any environment, needs the owner and a second person.
-- An approval counts only if it is verified and bound to this action's digest. A person is an approver
-- reference that starts with 'approver:' and is not the requesting agent. The owner comes from the
-- catalogue version that the policy used (table catalogue), not from the event.
-- Missing fields never count as approval: an unknown environment is treated as production, an unknown
-- tier as high, and COALESCE turns the NULL of any other missing field into "not approved".
WITH change_runs AS (
  SELECT json_extract(e.event, '$.eventTime')                                             AS at,
         json_extract(e.event, '$.run.facets.ainp_agentAction.agent.id')                  AS agent,
         json_extract(o.value, '$.name')                                                  AS dataset,
         COALESCE(json_extract(e.event, '$.run.facets.ainp_agentAction.action.kind'), '') AS kind,
         COALESCE(json_extract(e.event, '$.run.facets.ainp_agentAction.action.environment'), 'prod') <> 'nonprod'
           AND COALESCE(json_extract(o.value, '$.facets.ainp_agentChange.effectiveRiskTier'), 'high')
               NOT IN ('low', 'medium')                                                   AS high_prod,
         json_extract(e.event, '$.run.facets.ainp_agentAction.action.digest')             AS digest,
         json_extract(e.event, '$.run.facets.ainp_agentAction.policyDecision.bundleVersion') AS bundle,
         json_extract(e.event, '$.run.facets.ainp_agentAction.approval')                  AS approval
  FROM   ol_events e,
         json_each(e.event, '$.outputs') o
  WHERE  json_extract(o.value, '$.facets.ainp_agentChange') IS NOT NULL
    AND  COALESCE(json_extract(o.value, '$.facets.ainp_agentChange.applied'), 1) = 1
),
checked AS (
  SELECT r.*,
         COALESCE(json_extract(approval, '$.mode') IN ('human', 'two_person')
                  AND json_extract(approval, '$.status') = 'approved'
                  AND json_extract(approval, '$.verified') = 1, 0)                        AS verified,
         json_extract(approval, '$.actionDigest')                                         AS approved_digest,
         (SELECT COUNT(DISTINCT p.value)
          FROM   json_each(r.approval, '$.approverRefs') p
          WHERE  json_type(r.approval, '$.approverRefs') = 'array'
            AND  substr(p.value, 1, 9) = 'approver:'
            AND  p.value <> COALESCE(r.agent, ''))                                        AS people,
         EXISTS (SELECT 1
                 FROM   json_each(r.approval, '$.approverRefs') p
                 JOIN   catalogue c ON c.owner = p.value
                 WHERE  c.asset = r.dataset AND c.bundle_version = r.bundle)              AS by_owner
  FROM   change_runs r
  WHERE  high_prod OR kind = 'destructive'
),
reasons AS (
  SELECT at, agent, dataset,
         CASE
           WHEN approval IS NULL                             THEN 'no approval record'
           WHEN NOT verified                                 THEN 'no verified human approval'
           WHEN approved_digest IS NULL                      THEN 'approval has no action digest'
           WHEN approved_digest <> COALESCE(digest, '')      THEN 'approval issued for a different action'
           WHEN people = 0                                   THEN 'no person among the approvers'
           WHEN NOT by_owner                                 THEN 'owner did not approve'
           WHEN kind = 'destructive' AND people < 2          THEN 'second person missing'
         END AS reason
  FROM   checked
)
SELECT at, agent, dataset, reason FROM reasons WHERE reason IS NOT NULL ORDER BY at;
