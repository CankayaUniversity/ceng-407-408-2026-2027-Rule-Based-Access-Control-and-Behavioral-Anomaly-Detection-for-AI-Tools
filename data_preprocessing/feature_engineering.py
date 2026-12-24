
def add_engineered_features(df):
    data = df.copy()

    # Estimate total API calls
    estimated_calls = (
        data["sequence_length(count)"] * data["num_users"]
    )

    # Calculate estimated calls per session
    data["calls_per_session"] = (
        estimated_calls / data["num_sessions"]
    )

    return data


