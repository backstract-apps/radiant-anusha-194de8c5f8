

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-01fd30932db74f78b6c835a8d13ca59f-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3Nzg1OTMxODIsInAiOnsicm9hIjp7Im5zIjpbIjAxOWUxYzZhLTJjMDEtNzI5ZS1iMDcxLWU3ZjcyZDNkNjYzMSJdfSwicnciOnsibnMiOlsiMDE5ZTFjNmEtMmMwMS03MjllLWIwNzEtZTdmNzJkM2Q2NjMxIl19fSwicmlkIjoiYzg5ZDVkYTItNzVlZS00ZDYyLWFhMjAtNmViMmYxNTYwNjg0In0.SF6Ud3dHtZ3RCRQ7zn7C4w_3WirixkuHdgJud5fikivOjzkzRoMbe-psszhABp5aQOzzNyzViQuO1JwtusGrCQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

