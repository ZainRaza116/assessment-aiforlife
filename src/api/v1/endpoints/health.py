from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from src.core.database import SessionLocal

router = APIRouter(tags=["health"])


@router.get("/healthz")
def healthz() -> dict:
	return {"status": "ok"}


@router.get("/readyz")
def readyz() -> dict:
	db: Session = SessionLocal()
	try:
		db.execute(text("SELECT 1"))
		return {"status": "ready", "database": "connected"}
	except Exception as e:
		raise HTTPException(status_code=503, detail=f"Database unavailable: {str(e)}")
	finally:
		db.close()
