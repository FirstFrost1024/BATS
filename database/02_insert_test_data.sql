USE bats_db;

INSERT INTO teams (id, name, city, level, coach_name, status) VALUES
(1, '星火篮球队', '上海', '校园', '赵明', '正常');

INSERT INTO players (id, team_id, name, number, position, height_cm, weight_kg, status) VALUES
(1, 1, '林浩', '7', 'PG', 183, 76.0, '正常'),
(2, 1, '周远', '11', 'SG', 190, 82.0, '正常'),
(3, 1, '陈凯', '23', 'SF', 198, 91.0, '正常'),
(4, 1, '王磊', '32', 'PF', 204, 98.0, '恢复中'),
(5, 1, '刘洋', '55', 'C', 210, 108.0, '正常');

INSERT INTO users (id, username, password_hash, name, role, team_id, player_id, is_active) VALUES
(1, 'admin', 'pbkdf2:sha256:1000000$Yb0VPXti$343f6b5b97513c1f2a0ee24fdc70590301790bdf9d2b1c3ef0556190610fac20', '系统管理员', 'admin', 1, NULL, 1),
(2, 'coach', 'pbkdf2:sha256:1000000$Yb0VPXti$343f6b5b97513c1f2a0ee24fdc70590301790bdf9d2b1c3ef0556190610fac20', '赵明', 'coach', 1, NULL, 1),
(3, 'player7', 'pbkdf2:sha256:1000000$Yb0VPXti$343f6b5b97513c1f2a0ee24fdc70590301790bdf9d2b1c3ef0556190610fac20', '林浩', 'player', 1, 1, 1);

INSERT INTO training_cycles (id, team_id, name, cycle_type, start_date, end_date, target, status) VALUES
(1, 1, '暑期提升周', '周', '2026-07-01', '2026-07-07', '提升转换进攻和核心体能', '进行中');

INSERT INTO training_plans (id, team_id, cycle_id, title, plan_date, training_type, duration_minutes, intensity, target, content, target_player_ids, completion_status) VALUES
(1, 1, 1, '投篮稳定性与攻防转换', '2026-07-06', '综合训练', 100, '中高', '投篮命中率提升至 65%，转换失误控制在 8 次以内', '热身、分组投篮、三线快攻、防守轮转、拉伸恢复', '1,2,3,4,5', '已完成');

INSERT INTO training_records (id, plan_id, team_id, record_date, attendance_count, expected_count, completion_rate, tactical_success_rate, coach_score, summary) VALUES
(1, 1, 1, '2026-07-06', 5, 5, 92.0, 81.0, 8.6, '训练完成度较高，外线投篮稳定，内线移动速度还需加强。');

INSERT INTO technical_items (id, name, category, description, status) VALUES
(1, '定点投篮', '投篮', '五点位定点投篮稳定性', '启用'),
(2, '突破分球', '传球', '突破吸引防守后的传球决策', '启用'),
(3, '防守轮转', '防守', '弱侧协防和补位速度', '启用');

INSERT INTO technical_levels (id, item_id, level, name, target) VALUES
(1, 1, 1, '1级', '定点投篮达到第 1 级训练标准'),
(2, 1, 2, '2级', '定点投篮达到第 2 级训练标准'),
(3, 1, 3, '3级', '定点投篮达到第 3 级训练标准'),
(4, 1, 4, '4级', '定点投篮达到第 4 级训练标准'),
(5, 1, 5, '5级', '定点投篮达到第 5 级训练标准'),
(6, 2, 1, '1级', '突破分球达到第 1 级训练标准'),
(7, 2, 2, '2级', '突破分球达到第 2 级训练标准'),
(8, 2, 3, '3级', '突破分球达到第 3 级训练标准'),
(9, 2, 4, '4级', '突破分球达到第 4 级训练标准'),
(10, 2, 5, '5级', '突破分球达到第 5 级训练标准');

INSERT INTO player_technical_levels (player_id, item_id, level_id, assigned_by, assigned_date) VALUES
(1, 1, 3, 2, '2026-07-06'),
(2, 1, 4, 2, '2026-07-06'),
(3, 1, 4, 2, '2026-07-06');

INSERT INTO physical_records (id, player_id, record_date, duration_minutes, rpe, training_load, heart_rate, sleep_hours, pain_score) VALUES
(1, 1, '2026-07-06', 96, 6.0, 576.0, 156, 7.5, 1.0),
(2, 2, '2026-07-06', 98, 7.0, 686.0, 164, 6.5, 2.0),
(3, 3, '2026-07-06', 92, 5.0, 460.0, 148, 8.0, 0.0),
(4, 4, '2026-07-06', 100, 8.0, 800.0, 172, 5.5, 4.0);

INSERT INTO fatigue_statuses (player_id, physical_record_id, status_date, level, risk_score, source, advice) VALUES
(1, 1, '2026-07-06', '关注', 59.6, '自动', '建议正常训练并持续观察恢复情况。'),
(2, 2, '2026-07-06', '疲劳', 73.6, '自动', '建议降低训练强度，关注睡眠和肌肉酸痛。'),
(3, 3, '2026-07-06', '关注', 66.0, '自动', '建议正常训练并持续观察恢复情况。'),
(4, 4, '2026-07-06', '高危', 95.0, '自动', '建议暂停高强度训练，安排恢复和队医评估。');

INSERT INTO matches (id, team_id, opponent, match_date, match_type, location, team_score, opponent_score, result) VALUES
(1, 1, '海湾学院', '2026-07-04', '热身赛', '主场馆', 86, 78, '胜');

INSERT INTO technical_stats (player_id, training_record_id, stat_date, shots_made, shots_attempted, threes_made, threes_attempted, free_throws_made, free_throws_attempted, passes_success, passes_total, rebounds, steals, blocks, turnovers) VALUES
(1, 1, '2026-07-06', 42, 60, 14, 25, 18, 20, 46, 51, 3, 4, 0, 2),
(2, 1, '2026-07-06', 38, 58, 16, 30, 15, 18, 36, 42, 5, 2, 1, 3),
(3, 1, '2026-07-06', 34, 55, 8, 18, 12, 16, 31, 37, 8, 2, 2, 3);

INSERT INTO match_stats (match_id, player_id, points, rebounds, assists, steals, blocks, turnovers, minutes) VALUES
(1, 1, 18, 4, 9, 3, 0, 2, 31.0),
(1, 3, 22, 8, 3, 1, 2, 3, 34.0);

INSERT INTO training_qualities (training_record_id, attendance_rate, completion_rate, technical_rate, physical_reasonable_rate, tactical_success_rate, coach_score, quality_score) VALUES
(1, 100.0, 92.0, 82.0, 50.0, 81.0, 8.6, 84.3);

INSERT INTO alerts (player_id, alert_type, level, message, status) VALUES
(4, '体能过载', '高', '王磊训练负荷达到 800，建议降低下一次训练强度。', '未处理');

