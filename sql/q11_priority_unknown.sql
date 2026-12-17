SELECT ID,persona,device,score,rank FROM v_eligible_scores WHERE split='unlabelled' ORDER BY rank LIMIT 100;
