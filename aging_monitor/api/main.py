from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
import os

from aging_monitor.models.engine import engine
from aging_monitor.database.dao import UserDAO, RecordDAO
from aging_monitor.database.db import db

app = FastAPI(title="Aging Tracker API")

@app.on_event("startup")
async def startup_db_client():
    await db.connect()

@app.on_event("shutdown")
async def shutdown_db_client():
    await db.close()

# 获取当前文件所在目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
static_dir = os.path.join(os.path.dirname(BASE_DIR), "static")
template_dir = os.path.join(os.path.dirname(BASE_DIR), "templates")

app.mount("/static", StaticFiles(directory=static_dir), name="static")
templates = Jinja2Templates(directory=template_dir)

class UserCreate(BaseModel):
    name: str
    initial_age: int
    baseline_markers: Dict

class ClinicalMarkers(BaseModel):
    hs_crp: Optional[float] = None
    hb_a1c: Optional[float] = None
    caspase: Optional[float] = None
    albumin: Optional[float] = None

class OmicsData(BaseModel):
    methylation_pace: Optional[float] = None # DunedinPACE
    proteomics_score: Optional[float] = None

class WearableData(BaseModel):
    hrv: Optional[float] = None
    deep_sleep_ratio: Optional[float] = None
    pwv: Optional[float] = None # Pulse Wave Velocity

class SimulationRequest(BaseModel):
    patient_name: str
    initial_age: int
    duration: int
    clinical: ClinicalMarkers
    omics: OmicsData
    wearables: WearableData
    dosage_sc: Optional[int] = 0
    save: bool = True # 默认开启自动保存

@app.get("/")
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/users")
async def create_user(user: UserCreate):
    user_id = await UserDAO.create_user(user.name, user.initial_age, user.baseline_markers)
    return {"user_id": user_id}

@app.post("/api/simulate")
async def simulate(req: SimulationRequest):
    # 1. 查找或创建用户
    user = await UserDAO.get_user_by_name(req.patient_name)
    if not user:
        user_id = await UserDAO.create_user(req.patient_name, req.initial_age, {})
    else:
        user_id = str(user["_id"])
    
    # 2. 获取上一次测试作为基准 (Baseline)
    history = await RecordDAO.get_history(user_id, limit=1)
    if history:
        # 使用上一次的数据作为基准
        last_record = history[0]["markers"]
        baseline_data = {
            "clinical": {k: last_record.get(k, 0) for k in ClinicalMarkers.__fields__},
            "omics": {k: last_record.get(k, 0) for k in OmicsData.__fields__},
            "wearables": {k: last_record.get(k, 0) for k in WearableData.__fields__},
        }
    else:
        # 默认专家基准
        baseline_data = {
            "clinical": {"hs_crp": 2.5, "hb_a1c": 5.4, "caspase": 0.5, "albumin": 4.5},
            "omics": {"methylation_pace": 1.0, "proteomics_score": 50},
            "wearables": {"hrv": 40, "deep_sleep_ratio": 0.2, "pwv": 8.5}
        }
    
    # 3. 提取当前请求数据
    current_data = {
        "clinical": req.clinical.dict(),
        "omics": req.omics.dict(),
        "wearables": req.wearables.dict()
    }
    
    # 4. 模拟结果计算
    result = engine.simulate_simulation(
        initial_age=req.initial_age,
        duration_years=req.duration,
        current_data=current_data,
        baseline_data=baseline_data,
        dosage_sc=req.dosage_sc
    )
    
    # 5. 自动持久化结果
    record_markers = {}
    record_markers.update(current_data["clinical"])
    record_markers.update(current_data["omics"])
    record_markers.update(current_data["wearables"])
    
    # 增加剂量信息到 markers 记录中以便追溯
    record_markers["dosage_sc"] = req.dosage_sc
    
    await RecordDAO.add_record(
        user_id=user_id,
        markers=record_markers,
        roa=result['roa'],
        dividend=result['dividend_years'],
        initial_age=req.initial_age,
        duration=req.duration
    )
    
    # 构建图表数据
    years = list(range(req.duration + 1))
    chrono_data = [req.initial_age + y for y in years]
    phys_data = [req.initial_age + result['roa'] * y for y in years]
    return {
        "summary": result,
        "chart_data": {
            "years": years,
            "chrono": [round(v, 2) for v in chrono_data],
            "phys": [round(v, 2) for v in phys_data]
        }
    }

def serialize_mongo(obj):
    """Helper to serialize MongoDB objects (ObjectId, datetime) to JSON friendly formats."""
    if isinstance(obj, datetime):
        return obj.strftime("%Y-%m-%d %H:%M")
    if hasattr(obj, "__str__") and not isinstance(obj, (dict, list, str, int, float, bool, type(None))):
        return str(obj)
    return obj

@app.get("/api/history/{name}")
async def get_history(name: str):
    user = await UserDAO.get_user_by_name(name)
    if not user:
        return []
    
    records = await RecordDAO.get_history(str(user["_id"]))
    
    # 手动处理序列化问题
    cleaned_records = []
    for r in records:
        cleaned_records.append({
            "id": str(r["_id"]),
            "timestamp": serialize_mongo(r["timestamp"]),
            "markers": r["markers"],
            "roa": r["calculated_roa"],
            "dividend": r["dividend_years"],
            "initial_age": r.get("initial_age", user["initial_age"]),
            "duration": r.get("duration", 10) # 默认为10年
        })
    
    return cleaned_records

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
