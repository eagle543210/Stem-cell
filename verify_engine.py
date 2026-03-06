import sys
import os

# 将项目目录加入 sys.path
sys.path.append(os.path.join(os.getcwd(), 'aging_monitor'))

from models.engine import engine

def test_engine():
    print("Testing AgingEngine Categorization and Dynamic Weighting...")
    
    baseline_data = {
        "clinical": {"hs_crp": 1.0, "hb_a1c": 5.0, "caspase": 0.5, "albumin": 4.5},
        "omics": {"methylation_pace": 1.0, "proteomics_score": 50},
        "wearables": {"hrv": 50, "deep_sleep_ratio": 0.2, "pwv": 7.0}
    }
    
    # 模拟指标恶化
    bad_data = {
        "clinical": {"hs_crp": 5.0, "hb_a1c": 8.0, "caspase": 0.5, "albumin": 4.5},
        "omics": {"methylation_pace": 1.2, "proteomics_score": 50},
        "wearables": {"hrv": 30, "deep_sleep_ratio": 0.1, "pwv": 12.0}
    }
    
    # 模拟指标优化
    good_data = {
        "clinical": {"hs_crp": 0.5, "hb_a1c": 4.8, "caspase": 0.5, "albumin": 4.5},
        "omics": {"methylation_pace": 0.8, "proteomics_score": 50},
        "wearables": {"hrv": 70, "deep_sleep_ratio": 0.3, "pwv": 6.0}
    }
    
    print("\n--- High Aging Scenario ---")
    res_bad = engine.simulate_simulation(66, 10, bad_data, baseline_data)
    print(f"RoA: {res_bad['roa']}")
    print(f"Explanation: {res_bad['explanation']}")
    
    print("\n--- Reversal Scenario ---")
    res_good = engine.simulate_simulation(66, 10, good_data, baseline_data)
    print(f"RoA: {res_good['roa']}")
    print(f"Dividend Years: {res_good['dividend_years']}")
    print(f"Explanation: {res_good['explanation']}")
    
    # 验证动态权重：HbA1c 高时，PWV 的贡献应该变大（Attention 效应）
    print("\n--- Attention Verification (High HbA1c) ---")
    high_hba1c_data = baseline_data.copy()
    high_hba1c_data["clinical"] = baseline_data["clinical"].copy()
    high_hba1c_data["clinical"]["hb_a1c"] = 8.0 # 高血糖
    high_hba1c_data["wearables"] = baseline_data["wearables"].copy()
    high_hba1c_data["wearables"]["pwv"] = 12.0 # 同样的血管硬度增加
    
    res_attn = engine.calculate_roa_advanced(high_hba1c_data, baseline_data)
    print(f"SHAP for PWV: {res_attn['shap_details'].get('pwv')}")

if __name__ == "__main__":
    test_engine()
