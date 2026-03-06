# Stem Cell Anti-Aging Accelerator 🧬
## 干细胞抗衰老逆转引擎

> 基于 DunedinPACE 生物钟逻辑、MongoDB 持久化与 FastAPI 后端，构建的临床干细胞干预效果模拟平台。

![Dashboard Preview](docs/screenshot_dashboard.png)

---

## ✨ 功能特性 (Features)

| 功能 | 描述 |
|------|------|
| 🔬 **生物学分层仿真** | 区分"生活方式维持层"与"干细胞干预层"，确保减龄逻辑符合生物学常识 |
| 💉 **干细胞剂量-效应曲线** | S型 Sigmoid 曲线模型，精准还原 100M-200M+ 剂量的差异化收益 |
| 📊 **SHAP 权威解释** | 每次计算后提供各指标贡献度排行，指标名称全汉化 |
| 🧭 **历史报告追溯** | 自动持久化每次评估，支持按患者姓名一键调阅历史报告 |
| 🕐 **年龄敏感度联动** | 年龄越大，指标优化的 RoA 波动越大，模拟结果更具临床参考价值 |
| 📋 **电子报告生成** | 一键生成格式化的专业电子报告，支持直接打印或存档 |

---

## 🖥️ 界面预览 (Screenshots)

### 主仪表盘 (Dashboard)
![Main Dashboard](docs/screenshot_dashboard.png)

### 参数调控面板 (Controls)
![Controls Panel](docs/screenshot_controls.png)

---

## 🚀 快速启动 (Quick Start)

### 环境要求
- Python 3.10+
- MongoDB (本地或远程)
- 推荐使用 Python 虚拟环境

### 安装与运行

```bash
# 1. 克隆仓库
git clone https://github.com/eagle543210/Stem-cell.git
cd Stem-cell

# 2. 创建并激活虚拟环境
python -m venv .venv
.venv\Scripts\Activate.ps1  # Windows PowerShell

# 3. 安装依赖
pip install -r requirements.txt

# 4. 启动服务
uvicorn aging_monitor.api.main:app --host 127.0.0.1 --port 8000 --reload
```

访问 **http://127.0.0.1:8000** 即可看到主界面。

---

## 🧠 仿真逻辑 (Simulation Logic)

该系统采用**两层生物学模型**：

```
┌──────────────────────────────────────────────────────────────┐
│  维持层 (Maintenance Layer)                                   │
│  - 通过生活方式/临床指标优化 RoA                               │
│  - RoA 天花板: 0.92 (即老化减缓 8%，但无法逆转)               │
├──────────────────────────────────────────────────────────────┤
│  干预层 (Intervention Layer)                                  │
│  - 干细胞注射是"打破天花板"的唯一钥匙                          │
│  - S型曲线剂量模型，RoA 可降至 0.05 (深层逆转)                │
└──────────────────────────────────────────────────────────────┘
```

### 指标敏感度排行
| 排名 | 指标 | 权重 |
|:---:|:---|:---:|
| 1 | DNA 甲基化速率 (DunedinPACE) | ⭐⭐⭐⭐⭐ |
| 2 | 超敏C反应蛋白 hs-CRP | ⭐⭐⭐⭐ |
| 3 | 糖化血红蛋白 HbA1c | ⭐⭐⭐ |
| 4 | HRV 自主神经 | ⭐⭐ |

---

## 🛠️ 技术栈 (Tech Stack)

- **后端**: FastAPI + Python 3.10
- **数据库**: MongoDB (via Motor 异步驱动)
- **前端**: Vanilla JS + ECharts 5
- **算法**: DunedinPACE 衍生模型 + Sigmoid 剂量-效应曲线
- **SHAP**: 自研加权解释系统

---

## 📁 项目结构 (Project Structure)

```
Stem-cell/
├── aging_monitor/
│   ├── api/
│   │   └── main.py          # FastAPI 主路由
│   ├── database/
│   │   ├── db.py            # MongoDB 连接
│   │   └── dao.py           # 数据访问对象
│   ├── models/
│   │   └── engine.py        # 核心仿真引擎
│   ├── static/
│   │   ├── app.js           # 前端逻辑
│   │   └── style.css        # 样式表
│   └── templates/
│       └── index.html       # 主界面模板
├── docs/
│   ├── screenshot_dashboard.png
│   └── screenshot_controls.png
├── requirements.txt
└── README.md
```

---

## 📖 许可证 (License)

MIT License © 2025

---

*Built with ❤️ for clinical longevity research*
