from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from .db import Base

class Suite(Base):
    __tablename__ = "suites"
    id=Column(Integer, primary_key=True, index=True); user_id=Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    name=Column(String(120), nullable=False); description=Column(Text, default="")
    cases=relationship("TestCase", back_populates="suite", cascade="all, delete-orphan")
class TestCase(Base):
    __tablename__="test_cases"
    id=Column(Integer, primary_key=True, index=True); suite_id=Column(Integer, ForeignKey("suites.id"), nullable=False)
    prompt=Column(Text, nullable=False); expected_keywords=Column(Text, nullable=False)
    suite=relationship("Suite", back_populates="cases")
class TestRun(Base):
    __tablename__="test_runs"
    id=Column(Integer, primary_key=True, index=True); user_id=Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    suite_id=Column(Integer, ForeignKey("suites.id"), nullable=False); created_at=Column(DateTime, default=datetime.utcnow)
    total=Column(Integer, default=0); passed=Column(Integer, default=0); failed=Column(Integer, default=0)
    results=relationship("TestResult", back_populates="run", cascade="all, delete-orphan")
class TestResult(Base):
    __tablename__="test_results"
    id=Column(Integer, primary_key=True, index=True); run_id=Column(Integer, ForeignKey("test_runs.id"), nullable=False)
    prompt=Column(Text, nullable=False); actual_response=Column(Text, nullable=False); expected_keywords=Column(Text, nullable=False)
    score=Column(Float, default=0); status=Column(String(20), nullable=False)
    run=relationship("TestRun", back_populates="results")
