import pandas as pd


def clean_name(name):
    """Remove asterisks that Basketball Reference adds to HOF players."""
    return name.replace("*", "").strip()


def load_per_game(csv_path="per_game.csv"):
    df = pd.read_csv(csv_path)
    df["Player"] = df["Player"].apply(clean_name)

    for i, row in df.iterrows():
        if row["Team"] == "2TM":
            current_team = df.iloc[i + 2]["Team"]
            df.at[i, "Team"] = current_team
        elif row["Team"] == "3TM":
            current_team = df.iloc[i + 3]["Team"]
            df.at[i, "Team"] = current_team
        elif row["Team"] == "4TM":
            current_team = df.iloc[i + 4]["Team"]
            df.at[i, "Team"] = current_team

    # Drop duplicate player rows, keeping the first (combined stats) row
    df = df.drop_duplicates(subset=["Player"], keep="first").reset_index(drop=True)

    print(f"✅ Loaded per game stats for {len(df)} players.")
    return df


def load_advanced(csv_path="advanced.csv"):
    df = pd.read_csv(csv_path)
    df["Player"] = df["Player"].apply(clean_name)

    for i, row in df.iterrows():
        if row["Team"] == "2TM":
            current_team = df.iloc[i + 2]["Team"]
            df.at[i, "Team"] = current_team
        elif row["Team"] == "3TM":
            current_team = df.iloc[i + 3]["Team"]
            df.at[i, "Team"] = current_team
        elif row["Team"] == "4TM":
            current_team = df.iloc[i + 4]["Team"]
            df.at[i, "Team"] = current_team

    # Drop duplicate player rows, keeping the first (combined stats) row
    df = df.drop_duplicates(subset=["Player"], keep="first").reset_index(drop=True)

    print(f"✅ Loaded advanced stats for {len(df)} players.")
    return df


def seed_players(app, db, Model):
    per_game = load_per_game()
    advanced = load_advanced()

    # Merge on player name — inner join to only keep players in both files
    merged = pd.merge(per_game, advanced, on="Player", suffixes=("_pg", "_adv"))

    print(f"✅ Merged dataset has {len(merged)} players.")
    print(merged.columns.tolist())

    with app.app_context():
        db.session.query(Model).delete()
        db.session.commit()

        count = 0
        for _, row in merged.iterrows():
            # Set min # for games played
            if row.get("G_pg", 0) < 10:
                continue

            # Safely parse a value, returning 0.0 on any error
            def safe_float(val):
                try:
                    return float(val)
                except (ValueError, TypeError):
                    return 0.0

            # AST/TO ratio — calculate from per game stats
            ast = safe_float(row.get("AST"))
            tov = safe_float(row.get("TOV"))

            # Position and team come from per game CSV
            # BBall Reference uses Tm_pg after merge suffix
            position = str(row.get("Pos_pg", "Unknown")).split("-")[0]
            team_col = row.get("Team_pg", "Unknown")

            player = Model(
                player_id=int(row["Rk_pg"]),  # Use DataFrame index as unique ID
                name=row["Player"],
                team=str(team_col),
                position=position,
                age=int(safe_float(row.get("Age_pg"))),

                # Shooting — already percentages in BBall Reference
                fg_pct=round(safe_float(row.get("FG%")) * 100, 1),
                fg3_pct=round(safe_float(row.get("3P%")) * 100, 1),
                ft_pct=round(safe_float(row.get("FT%")) * 100, 1),

                pts=safe_float(row.get("PTS")),
                ast=ast,
                tov=tov,

                blk=safe_float(row.get("BLK")),
                stl=safe_float(row.get("STL")),
                reb=safe_float(row.get("TRB")),

                off_rtg=safe_float(row.get("OBPM")),
            )

            db.session.add(player)
            count += 1

        db.session.commit()
        print(f"✅ Seeded {count} players into the database.")