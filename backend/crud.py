import uuid
from sqlalchemy import select, func, text
from sqlalchemy.orm import Session
from models import User, Image, LevelSession, LevelSessionImage, State, Level

def gen_id() -> str:
    return str(uuid.uuid4())

def upsert_user(db: Session, display_name: str) -> User:
    existing = db.execute(select(User).where(User.display_name == display_name)).scalar_one_or_none()
    if existing:
        return existing
    u = User(id=gen_id(), display_name=display_name)
    db.add(u)
    db.commit()
    db.refresh(u)
    return u

def get_or_create_level_session(db: Session, user_id: str, level: Level, image_count: int) -> LevelSession:
    sess = db.execute(
        select(LevelSession).where(LevelSession.user_id == user_id, LevelSession.level == level)
    ).scalar_one_or_none()
    if sess:
        return sess
    s = LevelSession(id=gen_id(), user_id=user_id, level=level, state=State.active, image_count=image_count)
    db.add(s)
    db.commit()
    db.refresh(s)
    return s

def assign_images(db: Session, session_id: str, level: Level, image_count: int):
    imgs = db.execute(
        select(Image).where(Image.level == level, Image.active == 1).order_by(func.rand()).limit(image_count)
    ).scalars().all()
    for i, img in enumerate(imgs, start=1):
        lsi = LevelSessionImage(id=gen_id(), level_session_id=session_id, image_id=img.id, position=i)
        db.add(lsi)
    db.commit()
    return imgs

def get_session_images(db: Session, session_id: str):
    return db.execute(
        text("""
        SELECT lsi.position, i.id AS image_id, i.file_path, i.original_prompt
        FROM level_session_images lsi 
        JOIN images i ON i.id = lsi.image_id
        WHERE lsi.level_session_id = :sid
        ORDER BY lsi.position ASC
        """),
        {"sid": session_id}
    ).all()

def get_session(db: Session, session_id: str) -> LevelSession | None:
    return db.execute(select(LevelSession).where(LevelSession.id == session_id)).scalar_one_or_none()

def get_lsi_by_image(db: Session, session_id: str, image_id: str) -> LevelSessionImage | None:
    return db.execute(
        select(LevelSessionImage).where(
            LevelSessionImage.level_session_id == session_id,
            LevelSessionImage.image_id == image_id
        )
    ).scalar_one_or_none()

def update_lsi_prompt_score(db: Session, lsi_id: str, user_prompt: str, score: float):
    db.query(LevelSessionImage).filter(LevelSessionImage.id == lsi_id).update(
        {"user_prompt": user_prompt, "score": score}
    )

def sum_scores(db: Session, session_id: str) -> float:
    return float(db.execute(
        select(func.coalesce(func.sum(LevelSessionImage.score), 0)).where(LevelSessionImage.level_session_id == session_id)
    ).scalar_one())

def complete_session(db: Session, session_id: str, total: float):
    db.query(LevelSession).filter(LevelSession.id == session_id).update(
        {"state": State.completed, "total_score": total, "completed_at": func.now()}
    )

def count_scored(db: Session, session_id: str) -> int:
    return db.execute(
        select(func.count()).select_from(LevelSessionImage).where(
            LevelSessionImage.level_session_id == session_id, LevelSessionImage.score.isnot(None)
        )
    ).scalar_one()

def get_leaderboard(db: Session, level: Level, limit: int = 50):
    rows = db.execute(text("""
      SELECT u.display_name, s.total_score, s.completed_at
      FROM level_sessions s
      JOIN users u ON u.id = s.user_id
      WHERE s.level = :lvl AND s.state = 'completed'
      ORDER BY s.total_score DESC, s.completed_at ASC
      LIMIT :lim
    """), {"lvl": level.value, "lim": limit}).all()
    lb = []
    rank = 1
    prev_score = None
    for r in rows:
        score = float(r.total_score)
        if prev_score is not None and score < prev_score:
            rank = len(lb) + 1
        lb.append({"display_name": r.display_name, "total_score": score, "completed_at": str(r.completed_at), "rank": rank})
        prev_score = score
    return lb

def finalize_and_rank(db: Session, session_id: str) -> dict:
    total = sum_scores(db, session_id)
    complete_session(db, session_id, total)
    db.commit()
    session = get_session(db, session_id)
    # Compute rank
    higher = db.execute(text("""
      SELECT COUNT(*) FROM level_sessions
      WHERE level = :lvl AND state='completed' AND total_score > :ts
    """), {"lvl": session.level.value, "ts": total}).scalar_one()
    total_players = db.execute(text("""
      SELECT COUNT(*) FROM level_sessions WHERE level = :lvl AND state='completed'
    """), {"lvl": session.level.value}).scalar_one()
    rank = int(higher) + 1
    return {"total": float(total), "rank": rank, "total_players": int(total_players)}
