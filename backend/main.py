from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from typing import List
from database import get_db
import schema as s
import models as m
import crud
from scoring_service import score_prompt
from sqlalchemy import text

app = FastAPI(title="Flight AI Prompt Game")

# Serve local static (start uvicorn from project root)
app.mount("/static", StaticFiles(directory="static"), name="static")

# CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def image_url_from_path(file_path: str) -> str:
    return f"/static/{file_path}"

@app.post("/api/session", response_model=s.StartSessionResponse)
def start_session(req: s.StartSessionRequest, db: Session = Depends(get_db)):
    user = crud.upsert_user(db, req.display_name)
    session = crud.get_or_create_level_session(db, user.id, req.level, req.image_count)
    if session.state == m.State.completed:
        raise HTTPException(status_code=400, detail="Level already completed.")
    rows = crud.get_session_images(db, session.id)
    if not rows:
        crud.assign_images(db, session.id, req.level, req.image_count)
        rows = crud.get_session_images(db, session.id)
    images = [{"image_id": r.image_id, "image_url": image_url_from_path(r.file_path), "position": int(r.position)} for r in rows]
    return {"level_session_id": session.id, "level": session.level.value, "image_count": session.image_count, "images": images}

@app.post("/api/session/{session_id}/submit_all", response_model=s.FinalResult)
def submit_all(session_id: str, req: s.SubmitAllRequest, db: Session = Depends(get_db)):
    session = crud.get_session(db, session_id)
    if not session:
        raise HTTPException(404, "Session not found.")
    if session.state != m.State.active:
        raise HTTPException(400, "Session not active.")

    # Validate request length
    rows = crud.get_session_images(db, session_id)  # returns position, image_id, file_path, original_prompt
    expected = session.image_count
    if len(req.items) != expected:
        raise HTTPException(400, f"Expected {expected} prompts, got {len(req.items)}.")

    # Build lookup for scoring
    by_image = {r.image_id: {"position": int(r.position), "original_prompt": r.original_prompt} for r in rows}

    # Score and update
    for item in req.items:
        image_id = item.get("image_id")
        user_prompt = (item.get("user_prompt") or "").strip()
        if not image_id or not user_prompt:
            raise HTTPException(400, "Each item must include image_id and non-empty user_prompt.")
        if image_id not in by_image:
            raise HTTPException(400, f"Image {image_id} not part of this session.")
        score = score_prompt(user_prompt, by_image[image_id]["original_prompt"])
        lsi = crud.get_lsi_by_image(db, session_id, image_id)
        crud.update_lsi_prompt_score(db, lsi.id, user_prompt, score)

    # finalize and rank
    result = crud.finalize_and_rank(db, session_id)

    # IMPORTANT: select score explicitly and use mappings()
    rows = db.execute(
        text("""
            SELECT 
              lsi.position,
              lsi.score,
              i.id AS image_id
            FROM level_session_images lsi
            JOIN images i ON i.id = lsi.image_id
            WHERE lsi.level_session_id = :sid
            ORDER BY lsi.position
        """),
        {"sid": session_id}
    ).mappings().all()

    per_image = [
        {
            "image_id": r["image_id"],
            "position": int(r["position"]),
            "score": float(r["score"]) if r["score"] is not None else 0.0
        } for r in rows
    ]

    return {
        "per_image_scores": per_image,
        "total_score": result["total"],
        "rank": result["rank"],
        "total_players": result["total_players"]
    }

@app.get("/api/leaderboard", response_model=List[s.LeaderboardRow])
def leaderboard(level: s.Level = Query(...), limit: int = Query(50, ge=1, le=100), db: Session = Depends(get_db)):
    lb = crud.get_leaderboard(db, level, limit)
    return lb

@app.get("/api/session/{session_id}/status")
def session_status(session_id: str, db: Session = Depends(get_db)):
    session = crud.get_session(db, session_id)
    if not session:
        raise HTTPException(404, "Session not found.")

    rows = db.execute(
        text("""
        SELECT 
          lsi.position, 
          lsi.score, 
          lsi.user_prompt, 
          i.id AS image_id, 
          i.file_path
        FROM level_session_images lsi
        JOIN images i ON i.id = lsi.image_id
        WHERE lsi.level_session_id = :sid
        ORDER BY lsi.position
        """),
        {"sid": session_id}
    ).mappings().all()

    images = [{
        "position": int(r["position"]),
        "image_id": r["image_id"],
        "image_url": f"/static/{r['file_path']}",
        "score": float(r["score"]) if r["score"] is not None else None,
        "user_prompt": r["user_prompt"]
    } for r in rows]

    return {
        "state": session.state.value,
        "image_count": session.image_count,
        "total_score": float(session.total_score) if session.total_score is not None else None,
        "images": images
    }