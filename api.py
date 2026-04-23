from fastapi import FastAPI, Query
from typing import Optional
from models import db, Player
from app import app as flask_app

api = FastAPI(title="NBA Dashboard API")


def get_players_from_db(
    team: Optional[str] = None,
    position: Optional[str] = None,
    age_min: Optional[int] = None,
    age_max: Optional[int] = None,
):
    """Helper that runs inside Flask app context to query SQLite."""
    with flask_app.app_context():
        query = Player.query

        if team:
            query = query.filter(Player.team == team)
        if position:
            query = query.filter(Player.position == position)
        if age_min:
            query = query.filter(Player.age >= age_min)
        if age_max:
            query = query.filter(Player.age <= age_max)

        return [p.to_dict() for p in query.order_by(Player.name).all()]


@api.get("/players")
async def get_players(
    team: Optional[str] = Query(default=None, description="Filter by team name"),
    position: Optional[str] = Query(default=None, description="Filter by position e.g. PG, SG, SF, PF, C"),
    age_min: Optional[int] = Query(default=None, description="Minimum age"),
    age_max: Optional[int] = Query(default=None, description="Maximum age"),
):
    """
    Async endpoint to retrieve NBA players with optional filters.
    """
    players = get_players_from_db(team, position, age_min, age_max)
    return {"count": len(players), "players": players}


@api.get("/players/{player_id}")
async def get_player(player_id: int):
    """
    Async endpoint to retrieve a single player by their ID.
    """
    with flask_app.app_context():
        player = Player.query.filter_by(player_id=player_id).first()
        if not player:
            from fastapi import HTTPException
            raise HTTPException(status_code=404, detail="Player not found")
        return player.to_dict()


@api.get("/stats/leaders")
async def get_leaders(
    stat: str = Query(default="pts", description="Stat to rank by: pts, ast, reb, stl, blk"),
    limit: int = Query(default=10, description="Number of players to return")
):
    """
    Async endpoint to get the top players for a given stat.
    """
    valid_stats = ["pts", "ast", "reb", "stl", "blk"]
    if stat not in valid_stats:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail=f"Invalid stat. Choose from: {valid_stats}")

    with flask_app.app_context():
        column = getattr(Player, stat)
        players = Player.query.order_by(column.desc()).limit(limit).all()
        return {
            "stat": stat,
            "leaders": [p.to_dict() for p in players]
        }