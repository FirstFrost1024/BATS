from datetime import date, datetime

from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db


class SerializerMixin:
    hidden_fields = ()

    def to_dict(self):
        result = {}
        for column in self.__table__.columns:
            if column.name in self.hidden_fields:
                continue
            value = getattr(self, column.name)
            if isinstance(value, (datetime, date)):
                value = value.isoformat()
            result[column.name] = value
        return result


class TimestampMixin:
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    remark = db.Column(db.String(255))


class Team(db.Model, SerializerMixin, TimestampMixin):
    __tablename__ = "teams"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False, unique=True)
    city = db.Column(db.String(80))
    level = db.Column(db.String(40), default="校园")
    coach_name = db.Column(db.String(80))
    status = db.Column(db.String(20), default="正常")


class Player(db.Model, SerializerMixin, TimestampMixin):
    __tablename__ = "players"

    id = db.Column(db.Integer, primary_key=True)
    team_id = db.Column(db.Integer, db.ForeignKey("teams.id"), nullable=False, index=True)
    name = db.Column(db.String(80), nullable=False)
    number = db.Column(db.String(20), nullable=False, index=True)
    position = db.Column(db.String(20), nullable=False)
    height_cm = db.Column(db.Integer)
    weight_kg = db.Column(db.Float)
    status = db.Column(db.String(20), default="正常", index=True)
    avatar = db.Column(db.String(255))

    team = db.relationship("Team", backref=db.backref("players", lazy=True))


class User(db.Model, SerializerMixin, TimestampMixin):
    __tablename__ = "users"
    hidden_fields = ("password_hash",)

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False, unique=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(80), nullable=False)
    role = db.Column(db.String(20), nullable=False, index=True)
    team_id = db.Column(db.Integer, db.ForeignKey("teams.id"))
    player_id = db.Column(db.Integer, db.ForeignKey("players.id"))
    is_active = db.Column(db.Boolean, default=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class TrainingCycle(db.Model, SerializerMixin, TimestampMixin):
    __tablename__ = "training_cycles"

    id = db.Column(db.Integer, primary_key=True)
    team_id = db.Column(db.Integer, db.ForeignKey("teams.id"), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    cycle_type = db.Column(db.String(30), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    target = db.Column(db.String(255))
    status = db.Column(db.String(20), default="进行中")


class TrainingPlan(db.Model, SerializerMixin, TimestampMixin):
    __tablename__ = "training_plans"

    id = db.Column(db.Integer, primary_key=True)
    team_id = db.Column(db.Integer, db.ForeignKey("teams.id"), nullable=False, index=True)
    cycle_id = db.Column(db.Integer, db.ForeignKey("training_cycles.id"), index=True)
    title = db.Column(db.String(120), nullable=False)
    plan_date = db.Column(db.Date, nullable=False, index=True)
    training_type = db.Column(db.String(40), nullable=False)
    duration_minutes = db.Column(db.Integer, default=90)
    intensity = db.Column(db.String(20), default="中")
    target = db.Column(db.String(255))
    content = db.Column(db.Text)
    target_player_ids = db.Column(db.String(255))
    completion_status = db.Column(db.String(20), default="未开始")


class TrainingRecord(db.Model, SerializerMixin, TimestampMixin):
    __tablename__ = "training_records"

    id = db.Column(db.Integer, primary_key=True)
    plan_id = db.Column(db.Integer, db.ForeignKey("training_plans.id"), index=True)
    team_id = db.Column(db.Integer, db.ForeignKey("teams.id"), nullable=False, index=True)
    record_date = db.Column(db.Date, nullable=False, index=True)
    attendance_count = db.Column(db.Integer, default=0)
    expected_count = db.Column(db.Integer, default=0)
    completion_rate = db.Column(db.Float, default=0)
    tactical_success_rate = db.Column(db.Float, default=0)
    coach_score = db.Column(db.Float, default=0)
    summary = db.Column(db.Text)


class TechnicalItem(db.Model, SerializerMixin, TimestampMixin):
    __tablename__ = "technical_items"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False, unique=True)
    category = db.Column(db.String(40), nullable=False)
    description = db.Column(db.String(255))
    status = db.Column(db.String(20), default="启用")


class TechnicalLevel(db.Model, SerializerMixin, TimestampMixin):
    __tablename__ = "technical_levels"

    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey("technical_items.id"), nullable=False, index=True)
    level = db.Column(db.Integer, nullable=False)
    name = db.Column(db.String(80), nullable=False)
    target = db.Column(db.String(255))


class PlayerTechnicalLevel(db.Model, SerializerMixin, TimestampMixin):
    __tablename__ = "player_technical_levels"

    id = db.Column(db.Integer, primary_key=True)
    player_id = db.Column(db.Integer, db.ForeignKey("players.id"), nullable=False, index=True)
    item_id = db.Column(db.Integer, db.ForeignKey("technical_items.id"), nullable=False, index=True)
    level_id = db.Column(db.Integer, db.ForeignKey("technical_levels.id"), nullable=False)
    assigned_by = db.Column(db.Integer, db.ForeignKey("users.id"))
    assigned_date = db.Column(db.Date, default=date.today)


class TechnicalStat(db.Model, SerializerMixin, TimestampMixin):
    __tablename__ = "technical_stats"

    id = db.Column(db.Integer, primary_key=True)
    player_id = db.Column(db.Integer, db.ForeignKey("players.id"), nullable=False, index=True)
    training_record_id = db.Column(db.Integer, db.ForeignKey("training_records.id"), index=True)
    match_id = db.Column(db.Integer, db.ForeignKey("matches.id"), index=True)
    stat_date = db.Column(db.Date, nullable=False, index=True)
    shots_made = db.Column(db.Integer, default=0)
    shots_attempted = db.Column(db.Integer, default=0)
    threes_made = db.Column(db.Integer, default=0)
    threes_attempted = db.Column(db.Integer, default=0)
    free_throws_made = db.Column(db.Integer, default=0)
    free_throws_attempted = db.Column(db.Integer, default=0)
    passes_success = db.Column(db.Integer, default=0)
    passes_total = db.Column(db.Integer, default=0)
    rebounds = db.Column(db.Integer, default=0)
    steals = db.Column(db.Integer, default=0)
    blocks = db.Column(db.Integer, default=0)
    turnovers = db.Column(db.Integer, default=0)

    def to_dict(self):
        data = super().to_dict()
        data["shooting_rate"] = round(self.shots_made / self.shots_attempted * 100, 1) if self.shots_attempted else 0
        data["three_point_rate"] = round(self.threes_made / self.threes_attempted * 100, 1) if self.threes_attempted else 0
        data["free_throw_rate"] = round(self.free_throws_made / self.free_throws_attempted * 100, 1) if self.free_throws_attempted else 0
        data["pass_success_rate"] = round(self.passes_success / self.passes_total * 100, 1) if self.passes_total else 0
        data["technical_score"] = round(
            data["shooting_rate"] * 0.35
            + data["three_point_rate"] * 0.2
            + data["pass_success_rate"] * 0.2
            + min(self.rebounds * 4 + self.steals * 5 + self.blocks * 5, 25)
            - self.turnovers * 2,
            1,
        )
        return data


class PhysicalImportBatch(db.Model, SerializerMixin, TimestampMixin):
    __tablename__ = "physical_import_batches"

    id = db.Column(db.Integer, primary_key=True)
    batch_no = db.Column(db.String(60), nullable=False, unique=True)
    file_name = db.Column(db.String(160))
    imported_by = db.Column(db.Integer, db.ForeignKey("users.id"))
    total_count = db.Column(db.Integer, default=0)
    success_count = db.Column(db.Integer, default=0)
    failed_count = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default="已导入")


class PhysicalRecord(db.Model, SerializerMixin, TimestampMixin):
    __tablename__ = "physical_records"

    id = db.Column(db.Integer, primary_key=True)
    batch_id = db.Column(db.Integer, db.ForeignKey("physical_import_batches.id"), index=True)
    player_id = db.Column(db.Integer, db.ForeignKey("players.id"), nullable=False, index=True)
    record_date = db.Column(db.Date, nullable=False, index=True)
    duration_minutes = db.Column(db.Integer, nullable=False)
    rpe = db.Column(db.Float, nullable=False)
    training_load = db.Column(db.Float, nullable=False, index=True)
    heart_rate = db.Column(db.Integer)
    sleep_hours = db.Column(db.Float)
    pain_score = db.Column(db.Float, default=0)


class FatigueStatus(db.Model, SerializerMixin, TimestampMixin):
    __tablename__ = "fatigue_statuses"

    id = db.Column(db.Integer, primary_key=True)
    player_id = db.Column(db.Integer, db.ForeignKey("players.id"), nullable=False, index=True)
    physical_record_id = db.Column(db.Integer, db.ForeignKey("physical_records.id"), index=True)
    status_date = db.Column(db.Date, nullable=False, index=True)
    level = db.Column(db.String(20), nullable=False, index=True)
    risk_score = db.Column(db.Float, default=0)
    source = db.Column(db.String(20), default="自动")
    advice = db.Column(db.String(255))


class Match(db.Model, SerializerMixin, TimestampMixin):
    __tablename__ = "matches"

    id = db.Column(db.Integer, primary_key=True)
    team_id = db.Column(db.Integer, db.ForeignKey("teams.id"), nullable=False, index=True)
    opponent = db.Column(db.String(100), nullable=False)
    match_date = db.Column(db.Date, nullable=False, index=True)
    match_type = db.Column(db.String(40), default="友谊赛")
    location = db.Column(db.String(120))
    team_score = db.Column(db.Integer, default=0)
    opponent_score = db.Column(db.Integer, default=0)
    result = db.Column(db.String(20))


class MatchStat(db.Model, SerializerMixin, TimestampMixin):
    __tablename__ = "match_stats"

    id = db.Column(db.Integer, primary_key=True)
    match_id = db.Column(db.Integer, db.ForeignKey("matches.id"), nullable=False, index=True)
    player_id = db.Column(db.Integer, db.ForeignKey("players.id"), nullable=False, index=True)
    points = db.Column(db.Integer, default=0)
    rebounds = db.Column(db.Integer, default=0)
    assists = db.Column(db.Integer, default=0)
    steals = db.Column(db.Integer, default=0)
    blocks = db.Column(db.Integer, default=0)
    turnovers = db.Column(db.Integer, default=0)
    minutes = db.Column(db.Float, default=0)


class TrainingQuality(db.Model, SerializerMixin, TimestampMixin):
    __tablename__ = "training_qualities"

    id = db.Column(db.Integer, primary_key=True)
    training_record_id = db.Column(db.Integer, db.ForeignKey("training_records.id"), nullable=False, unique=True)
    attendance_rate = db.Column(db.Float, default=0)
    completion_rate = db.Column(db.Float, default=0)
    technical_rate = db.Column(db.Float, default=0)
    physical_reasonable_rate = db.Column(db.Float, default=0)
    tactical_success_rate = db.Column(db.Float, default=0)
    coach_score = db.Column(db.Float, default=0)
    quality_score = db.Column(db.Float, default=0, index=True)


class Alert(db.Model, SerializerMixin, TimestampMixin):
    __tablename__ = "alerts"

    id = db.Column(db.Integer, primary_key=True)
    player_id = db.Column(db.Integer, db.ForeignKey("players.id"), index=True)
    alert_type = db.Column(db.String(40), nullable=False, index=True)
    level = db.Column(db.String(20), nullable=False)
    message = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(20), default="未处理")


class OperationLog(db.Model, SerializerMixin):
    __tablename__ = "operation_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    action = db.Column(db.String(60), nullable=False)
    resource = db.Column(db.String(80), nullable=False)
    resource_id = db.Column(db.String(40))
    detail = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

