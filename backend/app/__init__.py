from datetime import date

from flask import Flask
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

from app.extensions import db, jwt
from app.utils.responses import fail
from config import Config


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    jwt.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    register_blueprints(app)
    register_error_handlers(app)

    if app.config.get("AUTO_CREATE_DB"):
        with app.app_context():
            from app.utils.db import ensure_mysql_database

            ensure_mysql_database(app.config["SQLALCHEMY_DATABASE_URI"])
            db.create_all()
            seed_demo_data()

    return app


def register_blueprints(app):
    from app.blueprints.analytics import bp as analytics_bp
    from app.blueprints.auth import bp as auth_bp
    from app.blueprints.fatigue import bp as fatigue_bp
    from app.blueprints.match import bp as match_bp
    from app.blueprints.physical import bp as physical_bp
    from app.blueprints.player import bp as player_bp
    from app.blueprints.system import bp as system_bp
    from app.blueprints.technical import bp as technical_bp
    from app.blueprints.training import bp as training_bp

    app.register_blueprint(auth_bp, url_prefix="/api/v1/auth")
    app.register_blueprint(player_bp, url_prefix="/api/v1")
    app.register_blueprint(training_bp, url_prefix="/api/v1")
    app.register_blueprint(technical_bp, url_prefix="/api/v1")
    app.register_blueprint(physical_bp, url_prefix="/api/v1")
    app.register_blueprint(fatigue_bp, url_prefix="/api/v1")
    app.register_blueprint(match_bp, url_prefix="/api/v1")
    app.register_blueprint(analytics_bp, url_prefix="/api/v1")
    app.register_blueprint(system_bp, url_prefix="/api/v1")


def register_error_handlers(app):
    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        return fail(error.description or "请求失败", error.code)

    @app.errorhandler(Exception)
    def handle_error(error):
        app.logger.exception(error)
        return fail("服务器内部错误", 500)


def seed_demo_data():
    from app.models import (
        Alert,
        FatigueStatus,
        Match,
        MatchStat,
        PhysicalRecord,
        Player,
        PlayerTechnicalLevel,
        Team,
        TechnicalItem,
        TechnicalLevel,
        TechnicalStat,
        TrainingCycle,
        TrainingPlan,
        TrainingQuality,
        TrainingRecord,
        User,
    )
    from app.services.analytics_service import compute_training_quality, fatigue_assessment

    if User.query.first():
        return

    team = Team(name="星火篮球队", city="上海", level="校园", coach_name="赵明")
    db.session.add(team)
    db.session.flush()

    players = [
        Player(team_id=team.id, name="林浩", number="7", position="PG", height_cm=183, weight_kg=76),
        Player(team_id=team.id, name="周远", number="11", position="SG", height_cm=190, weight_kg=82),
        Player(team_id=team.id, name="陈凯", number="23", position="SF", height_cm=198, weight_kg=91),
        Player(team_id=team.id, name="王磊", number="32", position="PF", height_cm=204, weight_kg=98),
        Player(team_id=team.id, name="刘洋", number="55", position="C", height_cm=210, weight_kg=108),
    ]
    db.session.add_all(players)
    db.session.flush()

    users = [
        User(username="admin", name="系统管理员", role="admin", team_id=team.id),
        User(username="coach", name="赵明", role="coach", team_id=team.id),
        User(username="player7", name="林浩", role="player", team_id=team.id, player_id=players[0].id),
    ]
    for user in users:
        user.set_password("123456")
    db.session.add_all(users)
    db.session.flush()

    cycle = TrainingCycle(
        team_id=team.id,
        name="暑期提升周",
        cycle_type="周",
        start_date=date(2026, 7, 1),
        end_date=date(2026, 7, 7),
        target="提升转换进攻和核心体能",
    )
    db.session.add(cycle)
    db.session.flush()

    plan = TrainingPlan(
        team_id=team.id,
        cycle_id=cycle.id,
        title="投篮稳定性与攻防转换",
        plan_date=date(2026, 7, 6),
        training_type="综合训练",
        duration_minutes=100,
        intensity="中高",
        target="投篮命中率提升至 65%，转换失误控制在 8 次以内",
        content="热身、分组投篮、三线快攻、防守轮转、拉伸恢复",
        target_player_ids=",".join(str(player.id) for player in players),
        completion_status="已完成",
    )
    db.session.add(plan)
    db.session.flush()

    record = TrainingRecord(
        plan_id=plan.id,
        team_id=team.id,
        record_date=date(2026, 7, 6),
        attendance_count=5,
        expected_count=5,
        completion_rate=92,
        tactical_success_rate=81,
        coach_score=8.6,
        summary="训练完成度较高，外线投篮稳定，内线移动速度还需加强。",
    )
    db.session.add(record)
    db.session.flush()

    items = [
        TechnicalItem(name="定点投篮", category="投篮", description="五点位定点投篮稳定性"),
        TechnicalItem(name="突破分球", category="传球", description="突破吸引防守后的传球决策"),
        TechnicalItem(name="防守轮转", category="防守", description="弱侧协防和补位速度"),
    ]
    db.session.add_all(items)
    db.session.flush()

    levels = []
    for item in items:
        for level in range(1, 6):
            levels.append(TechnicalLevel(item_id=item.id, level=level, name=f"{level}级", target=f"{item.name}达到第 {level} 级训练标准"))
    db.session.add_all(levels)
    db.session.flush()

    for index, player in enumerate(players):
        db.session.add(PlayerTechnicalLevel(player_id=player.id, item_id=items[0].id, level_id=levels[min(index + 2, 4)].id, assigned_by=users[1].id))

    tech_rows = [
        TechnicalStat(player_id=players[0].id, training_record_id=record.id, stat_date=date(2026, 7, 6), shots_made=42, shots_attempted=60, threes_made=14, threes_attempted=25, free_throws_made=18, free_throws_attempted=20, passes_success=46, passes_total=51, rebounds=3, steals=4, blocks=0, turnovers=2),
        TechnicalStat(player_id=players[1].id, training_record_id=record.id, stat_date=date(2026, 7, 6), shots_made=38, shots_attempted=58, threes_made=16, threes_attempted=30, free_throws_made=15, free_throws_attempted=18, passes_success=36, passes_total=42, rebounds=5, steals=2, blocks=1, turnovers=3),
        TechnicalStat(player_id=players[2].id, training_record_id=record.id, stat_date=date(2026, 7, 6), shots_made=34, shots_attempted=55, threes_made=8, threes_attempted=18, free_throws_made=12, free_throws_attempted=16, passes_success=31, passes_total=37, rebounds=8, steals=2, blocks=2, turnovers=3),
    ]
    db.session.add_all(tech_rows)

    physical_rows = [
        PhysicalRecord(player_id=players[0].id, record_date=date(2026, 7, 6), duration_minutes=96, rpe=6, training_load=576, heart_rate=156, sleep_hours=7.5, pain_score=1),
        PhysicalRecord(player_id=players[1].id, record_date=date(2026, 7, 6), duration_minutes=98, rpe=7, training_load=686, heart_rate=164, sleep_hours=6.5, pain_score=2),
        PhysicalRecord(player_id=players[2].id, record_date=date(2026, 7, 6), duration_minutes=92, rpe=5, training_load=460, heart_rate=148, sleep_hours=8, pain_score=0),
        PhysicalRecord(player_id=players[3].id, record_date=date(2026, 7, 6), duration_minutes=100, rpe=8, training_load=800, heart_rate=172, sleep_hours=5.5, pain_score=4),
    ]
    db.session.add_all(physical_rows)
    db.session.flush()

    for physical in physical_rows:
        level, risk_score, advice = fatigue_assessment(physical)
        db.session.add(FatigueStatus(player_id=physical.player_id, physical_record_id=physical.id, status_date=physical.record_date, level=level, risk_score=risk_score, advice=advice))

    match = Match(team_id=team.id, opponent="海湾学院", match_date=date(2026, 7, 4), match_type="热身赛", location="主场馆", team_score=86, opponent_score=78, result="胜")
    db.session.add(match)
    db.session.flush()
    db.session.add_all(
        [
            MatchStat(match_id=match.id, player_id=players[0].id, points=18, rebounds=4, assists=9, steals=3, turnovers=2, minutes=31),
            MatchStat(match_id=match.id, player_id=players[2].id, points=22, rebounds=8, assists=3, steals=1, blocks=2, turnovers=3, minutes=34),
        ]
    )

    quality = compute_training_quality(record)
    db.session.add(quality)
    db.session.add(Alert(player_id=players[3].id, alert_type="体能过载", level="高", message="王磊训练负荷达到 800，建议降低下一次训练强度。"))
    db.session.commit()

