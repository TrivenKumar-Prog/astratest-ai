from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException, Request, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, EmailStr
from sqlalchemy.orm import Session
from .db import Base, engine, get_db
from .auth import User, LoginSession, current_user, hash_password, verify_password, issue_session, end_session
from .models import Suite, TestCase, TestRun, TestResult
from .engine import mock_ai_response, evaluate_response

Base.metadata.create_all(bind=engine)
app=FastAPI(title="AstraTest AI", version="1.0.0", description="AI quality engineering and LLM evaluation platform")
STATIC=Path(__file__).resolve().parents[1]/"frontend"
app.mount("/static", StaticFiles(directory=STATIC), name="static")
class RegisterIn(BaseModel): name:str=Field(min_length=2,max_length=120); email:EmailStr; password:str=Field(min_length=8)
class LoginIn(BaseModel): email:EmailStr; password:str
class SuiteIn(BaseModel): name:str=Field(min_length=2,max_length=120); description:str=""
class CaseIn(BaseModel): prompt:str=Field(min_length=3); expected_keywords:str=Field(min_length=1)

def owned_suite(db, sid, uid):
    s=db.query(Suite).filter_by(id=sid,user_id=uid).first()
    if not s: raise HTTPException(404,"Test suite not found")
    return s

@app.get("/api/health")
def health(): return {"status":"ok","provider":"deterministic-mock","version":"1.0.0"}
@app.post("/api/auth/register")
def register(data:RegisterIn, response:Response, db:Session=Depends(get_db)):
    email=data.email.lower()
    if db.query(User).filter_by(email=email).first(): raise HTTPException(409,"Email already registered")
    user=User(name=data.name.strip(),email=email,password_hash=hash_password(data.password)); db.add(user); db.commit(); db.refresh(user)
    issue_session(user,response,db); return {"id":user.id,"name":user.name,"email":user.email}
@app.post("/api/auth/login")
def login(data:LoginIn,response:Response,db:Session=Depends(get_db)):
    user=db.query(User).filter_by(email=data.email.lower()).first()
    if not user or not verify_password(data.password,user.password_hash): raise HTTPException(401,"Invalid email or password")
    issue_session(user,response,db); return {"id":user.id,"name":user.name,"email":user.email}
@app.post("/api/auth/logout")
def logout(request:Request,response:Response,db:Session=Depends(get_db)):
    end_session(request,response,db); return {"message":"Logged out"}
@app.get("/api/auth/me")
def me(user:User=Depends(current_user)): return {"id":user.id,"name":user.name,"email":user.email}
@app.get("/api/dashboard")
def dashboard(user:User=Depends(current_user),db:Session=Depends(get_db)):
    suites=db.query(Suite).filter_by(user_id=user.id).count(); runs=db.query(TestRun).filter_by(user_id=user.id).count()
    passed=db.query(TestResult).join(TestRun).filter(TestRun.user_id==user.id,TestResult.status=="PASS").count()
    failed=db.query(TestResult).join(TestRun).filter(TestRun.user_id==user.id,TestResult.status=="FAIL").count()
    cases=db.query(TestCase).join(Suite).filter(Suite.user_id==user.id).count()
    return {"suites":suites,"cases":cases,"runs":runs,"passed":passed,"failed":failed,"pass_rate":round(passed/(passed+failed)*100,1) if passed+failed else 0}
@app.get("/api/suites")
def suites(user:User=Depends(current_user),db:Session=Depends(get_db)):
    return [{"id":s.id,"name":s.name,"description":s.description,"case_count":len(s.cases)} for s in db.query(Suite).filter_by(user_id=user.id).order_by(Suite.id.desc()).all()]
@app.post("/api/suites")
def create_suite(data:SuiteIn,user:User=Depends(current_user),db:Session=Depends(get_db)):
    s=Suite(user_id=user.id,name=data.name.strip(),description=data.description); db.add(s); db.commit(); db.refresh(s); return {"id":s.id,"name":s.name,"description":s.description,"case_count":0}
@app.get("/api/suites/{sid}")
def suite_detail(sid:int,user:User=Depends(current_user),db:Session=Depends(get_db)):
    s=owned_suite(db,sid,user.id); return {"id":s.id,"name":s.name,"description":s.description,"cases":[{"id":c.id,"prompt":c.prompt,"expected_keywords":c.expected_keywords} for c in s.cases]}
@app.put("/api/suites/{sid}")
def update_suite(sid:int,data:SuiteIn,user:User=Depends(current_user),db:Session=Depends(get_db)):
    s=owned_suite(db,sid,user.id); s.name=data.name; s.description=data.description; db.commit(); return {"id":s.id,"name":s.name}
@app.delete("/api/suites/{sid}")
def delete_suite(sid:int,user:User=Depends(current_user),db:Session=Depends(get_db)):
    s=owned_suite(db,sid,user.id); db.delete(s); db.commit(); return {"message":"Suite deleted"}
@app.post("/api/suites/{sid}/cases")
def add_case(sid:int,data:CaseIn,user:User=Depends(current_user),db:Session=Depends(get_db)):
    s=owned_suite(db,sid,user.id); c=TestCase(suite_id=s.id,prompt=data.prompt,expected_keywords=data.expected_keywords); db.add(c); db.commit(); db.refresh(c); return {"id":c.id,"prompt":c.prompt,"expected_keywords":c.expected_keywords}
@app.delete("/api/cases/{case_id}")
def delete_case(case_id:int,user:User=Depends(current_user),db:Session=Depends(get_db)):
    c=db.query(TestCase).join(Suite).filter(TestCase.id==case_id,Suite.user_id==user.id).first()
    if not c: raise HTTPException(404,"Test case not found")
    db.delete(c); db.commit(); return {"message":"Test case deleted"}
@app.post("/api/suites/{sid}/run")
def run_suite(sid:int,user:User=Depends(current_user),db:Session=Depends(get_db)):
    s=owned_suite(db,sid,user.id)
    if not s.cases: raise HTTPException(400,"Add at least one test case before running")
    run=TestRun(user_id=user.id,suite_id=s.id,total=len(s.cases)); db.add(run); db.flush()
    for c in s.cases:
        actual=mock_ai_response(c.prompt); score,status=evaluate_response(actual,c.expected_keywords)
        db.add(TestResult(run_id=run.id,prompt=c.prompt,actual_response=actual,expected_keywords=c.expected_keywords,score=score,status=status))
        if status=="PASS": run.passed+=1
        else: run.failed+=1
    db.commit(); db.refresh(run); return {"run_id":run.id,"suite":s.name,"total":run.total,"passed":run.passed,"failed":run.failed}
@app.get("/api/runs")
def runs(user:User=Depends(current_user),db:Session=Depends(get_db)):
    rows=db.query(TestRun).filter_by(user_id=user.id).order_by(TestRun.id.desc()).all()
    return [{"id":r.id,"suite_id":r.suite_id,"suite_name":db.get(Suite,r.suite_id).name if db.get(Suite,r.suite_id) else "Deleted","created_at":r.created_at.isoformat(),"total":r.total,"passed":r.passed,"failed":r.failed} for r in rows]
@app.get("/api/runs/{rid}")
def run_detail(rid:int,user:User=Depends(current_user),db:Session=Depends(get_db)):
    r=db.query(TestRun).filter_by(id=rid,user_id=user.id).first()
    if not r: raise HTTPException(404,"Run not found")
    return {"id":r.id,"suite_id":r.suite_id,"total":r.total,"passed":r.passed,"failed":r.failed,"results":[{"prompt":x.prompt,"actual_response":x.actual_response,"expected_keywords":x.expected_keywords,"score":x.score,"status":x.status} for x in r.results]}
@app.get("/api/evaluations")
def evaluations(user:User=Depends(current_user),db:Session=Depends(get_db)):
    return [{"run_id":r.id,"suite_id":r.suite_id,"total":r.total,"passed":r.passed,"failed":r.failed,"created_at":r.created_at.isoformat()} for r in db.query(TestRun).filter_by(user_id=user.id).order_by(TestRun.id.desc()).all()]
@app.get("/{path:path}")
def frontend(path:str=""):
    if path.startswith("api/"): raise HTTPException(404,"Not found")
    return FileResponse(STATIC/"index.html")
