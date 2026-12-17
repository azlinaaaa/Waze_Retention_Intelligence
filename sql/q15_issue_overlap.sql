SELECT u.ID,COUNT(q.rule) issue_count,GROUP_CONCAT(q.rule,'; ') rules FROM v_users u JOIN quality_issues q USING(ID) GROUP BY u.ID HAVING COUNT(q.rule)>1 ORDER BY issue_count DESC,u.ID;
