from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Player(db.Model):
    __tablename__ = "players"

    id = db.Column(db.Integer, primary_key=True)
    player_id = db.Column(db.Integer, unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    team = db.Column(db.String(100))
    position = db.Column(db.String(10))
    age = db.Column(db.Integer)

    # Shooting
    fg_pct = db.Column(db.Float)
    fg3_pct = db.Column(db.Float)
    ft_pct = db.Column(db.Float)

    # Offensive Efficiency
    pts = db.Column(db.Float)
    off_rtg = db.Column(db.Float)

    # Playmaking
    ast = db.Column(db.Float)
    tov = db.Column(db.Float)

    # Defense
    reb = db.Column(db.Float)
    blk = db.Column(db.Float)
    stl = db.Column(db.Float)

    def ast_to_ratio(self):
        if self.tov and self.tov > 0:
            return round(self.ast / self.tov, 2)
        return 0.0

    def to_dict(self):
        return {
            "id": self.id,
            "player_id": self.player_id,
            "name": self.name,
            "team": self.team,
            "position": self.position,
            "age": self.age,
            "fg_pct": self.fg_pct,
            "fg3_pct": self.fg3_pct,
            "ft_pct": self.ft_pct,
            "pts": self.pts,
            "ast": self.ast,
            "tov": self.tov,
            "ast_to_ratio": self.ast_to_ratio(),
            "blk": self.blk,
            "stl": self.stl,
            "reb": self.reb,
        }