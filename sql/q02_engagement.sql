SELECT engagement,COUNT(*) users,COUNT(churn) labelled,SUM(churn) churned,AVG(churn) rate FROM v_users GROUP BY engagement ORDER BY rate DESC;
