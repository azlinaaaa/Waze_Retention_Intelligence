SELECT tenure,engagement,COUNT(churn) labelled,AVG(churn) rate FROM v_users GROUP BY tenure,engagement HAVING COUNT(churn)>=30 ORDER BY rate DESC;
