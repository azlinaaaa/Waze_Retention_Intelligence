WITH s AS (SELECT engagement,SUM(churn) churned FROM v_users GROUP BY engagement) SELECT *,ROUND(1.0*churned/SUM(churned) OVER(),4) share_of_churn FROM s;
