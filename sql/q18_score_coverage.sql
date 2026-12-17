SELECT u.split,COUNT(*) total,COUNT(s.ID) scored FROM v_users u LEFT JOIN scores s USING(ID) GROUP BY u.split;
