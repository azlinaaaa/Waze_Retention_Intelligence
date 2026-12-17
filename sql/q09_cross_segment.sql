SELECT device,engagement,COUNT(churn) labelled,AVG(churn) rate FROM v_users GROUP BY device,engagement HAVING COUNT(churn)>=30 ORDER BY rate DESC;
