SELECT device,COUNT(churn) n,AVG(churn) rate FROM v_users GROUP BY device;
