from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from datetime import datetime, timezone

# Create the test DB and override the get_db dependency BEFORE importing the app
from src.core.database import get_db
from src.models.base import Base

# Use StaticPool and check_same_thread=False so the in-memory DB is usable across threads
engine = create_engine(
	"sqlite+pysqlite:///:memory:",
	connect_args={"check_same_thread": False},
	poolclass=StaticPool,
	future=True,
)
Base.metadata.create_all(engine)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
	db = TestingSessionLocal()
	try:
		yield db
	finally:
		db.close()

# Only import app after override is prepared
from src.core.security import create_access_token
from src.main import app

app.dependency_overrides[get_db] = override_get_db


def test_post_events_idempotent():
	client = TestClient(app)
	token = create_access_token("11111111-1111-1111-1111-111111111111", "user")
	headers = {"Authorization": f"Bearer {token}"}
	body = {
		"events": [
			{
				"user_id": "11111111-1111-1111-1111-111111111111",
				"source_id": "ios",
				"event_id": "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
				"type": "cough",
				"ts": datetime.now(timezone.utc).isoformat(),
				"payload": {},
			}
		]
	}
	resp1 = client.post("/v1/events", json=body, headers=headers)
	assert resp1.status_code == 202
	assert resp1.json()["inserted"] == 1

	resp2 = client.post("/v1/events", json=body, headers=headers)
	assert resp2.status_code == 202
	assert resp2.json()["duplicates"] == 1
