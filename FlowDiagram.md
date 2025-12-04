```mermaid
flowchart LR

    %% === USER INPUT SIDE ===
    U((User))
    Q[Collect User Preferences]

    U --> Q

    %% === RECOMMENDER PIPELINE ===
    subgraph PIPELINE [Game Recommendation Pipeline]
        direction TB

        PREF[UserPreferences Model]
        MAP[Map Preferences to IGDB IDs]
        QUERY[Build IGDB Query]
        IGDBCALL[Call IGDB API]
        PARSE[Parse API Response]
        RANK[Rank Results]
        REASON[Generate Recommendation Reason]

        PREF --> MAP --> QUERY --> IGDBCALL --> PARSE --> RANK --> REASON
    end

    Q --> PREF

    %% === OUTPUT ===
    OUT((Top Recommendations))
    REASON --> OUT

    %% === IGDB SERVER ===
    subgraph IGDB [IGDB API Server]
        APICALL[(OAuth Token + /games Query)]
    end

    IGDBCALL --> APICALL
```
