SELECT quality_status,COUNT(*) users,COUNT(churn) labelled,AVG(churn) rate FROM v_users GROUP BY quality_status;
