// Create each of these six queries separately in Power Query Advanced Editor.

// Query: dim_device
fnLoadCsv("dim_device.csv", {{"device_key", Int64.Type}, {"device", type text}})

// Query: dim_engagement
fnLoadCsv("dim_engagement.csv", {{"engagement_key", Int64.Type}, {"engagement", type text}})

// Query: dim_tenure
fnLoadCsv("dim_tenure.csv", {{"tenure_key", Int64.Type}, {"tenure", type text}})

// Query: dim_segment
fnLoadCsv("dim_segment.csv", {{"persona_key", Int64.Type}, {"persona", type text}})

// Query: dim_quality
fnLoadCsv("dim_quality.csv", {{"quality_status_key", Int64.Type}, {"quality_status", type text}})

// Query: fact_user_snapshot
fnLoadCsv("fact_user_snapshot.csv", {
    {"ID", Int64.Type}, {"churn", Int64.Type}, {"sessions", Int64.Type},
    {"drives", Int64.Type}, {"total_sessions", type number},
    {"n_days_after_onboarding", Int64.Type}, {"activity_days", Int64.Type},
    {"driving_days", Int64.Type}, {"driven_km_drives", type number},
    {"duration_minutes_drives", type number}, {"total_navigations_fav1", Int64.Type},
    {"total_navigations_fav2", Int64.Type}, {"quality_flag_count", Int64.Type},
    {"split", type text}, {"device_key", Int64.Type}, {"engagement_key", Int64.Type},
    {"tenure_key", Int64.Type}, {"persona_key", Int64.Type}, {"quality_status_key", Int64.Type}
})
