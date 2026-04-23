from flask import Flask, render_template, request, jsonify
from models import db, Player
from seed import seed_players
import os

app = Flask(__name__)

# Database config
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///nba.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

# Create tables if they don't exist
with app.app_context():
    db.create_all()

# ROUTES #

@app.route("/")
def index():
    """Main Page"""
    teams = db.session.query(Player.team).distinct().order_by(Player.team).all()
    positions = db.session.query(Player.position).distinct().order_by(Player.position).all()

    teams = [t[0] for t in teams if t[0]]
    positions = [p[0] for p in positions if p[0]]

    return render_template("index.html", teams=teams, positions=positions)


@app.route("/api/players")
def get_players():
    """Returns filtered list of players as JSON.
    Query params: team, position, age_min, age_max"""

    query = Player.query

    team = request.args.get("team")
    position = request.args.get("position")
    age_min = request.args.get("age_min", type=int)
    age_max = request.args.get("age_max", type=int)

    if team:
        query = query.filter(Player.team == team)
    if position:
        query = query.filter(Player.position == position)
    if age_min:
        query = query.filter(Player.age >= age_min)
    if age_max:
        query = query.filter(Player.age <= age_max)

    players = query.order_by(Player.name).all()

    return jsonify([p.to_dict() for p in players])


@app.route("/api/players/<int:player_id>")
def get_player(player_id):
    """Returns a single player's stats as JSON."""

    player = Player.query.filter_by(player_id=player_id).first_or_404()
    return jsonify(player.to_dict())


@app.route("/compare")
def compare():
    """
    Comparison page — receives player IDs as query params.
    e.g. /compare?ids=2544&ids=1629029
    """

    player_ids = request.args.getlist("ids", type=int)

    # Set min and max number of players to compare
    if len(player_ids) < 2:
        return render_template(
            "compare.html",
            players=[],
            error="Please select at least 2 players to compare."
        )

    if len(player_ids) > 4:
        player_ids = player_ids[:4]

    players = Player.query.filter(Player.player_id.in_(player_ids)).all()

    return render_template(
        "compare.html",
        players=[p.to_dict() for p in players]
    )


@app.route("/seed")
def seed():
    """
    Trigger a database reseed from the NBA API.
    Needs to be protected or removed in production
    """

    try:
        seed_players(app, db, Player)
        return jsonify({"status": "success", "message": "Database seeded successfully."})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)