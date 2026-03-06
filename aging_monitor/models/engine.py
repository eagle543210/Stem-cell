import numpy as np
from typing import Dict, List, Optional, Any

class AgingEngine:
    def __init__(self):
        # 权威权重基础分配
        self.category_weights = {
            "clinical": 0.40,
            "omics": 0.40,
            "wearables": 0.20
        }
        
        # 各类别内部的默认子权重
        self.sub_weights = {
            "clinical": {"hs_crp": 0.4, "hb_a1c": 0.3, "caspase": 0.2, "albumin": 0.1},
            "omics": {"methylation_pace": 0.7, "proteomics_score": 0.3},
            "wearables": {"hrv": 0.4, "deep_sleep_ratio": 0.3, "pwv": 0.3}
        }

    def _apply_time_series_smoothing(self, value_history: List[float], new_value: float) -> float:
        """
        引入时间序列平滑 (Time-series Smoothing)，滤除短期波动。
        """
        if not value_history:
            return new_value
        # 简单的指数加权移动平均 (EWMA)
        alpha = 0.3
        return alpha * new_value + (1 - alpha) * value_history[-1]

    def _dynamic_weight_attention(self, data: Dict[str, Any]) -> Dict[str, Dict[str, float]]:
        """
        Attention-based 动态权重生成逻辑。
        识别指标间关联，例如：高血糖 (HbA1c) 会上调血管硬度 (PWV) 的敏感性权重。
        """
        adjusted_weights = {cat: weights.copy() for cat, weights in self.sub_weights.items()}
        
        # 模拟 Self-Attention 效应
        # 1. 糖代谢与血管关联：如果 HbA1c 异常（假设 > 5.7%），则上调 PWV 权重
        hba1c = data.get("clinical", {}).get("hb_a1c")
        if hba1c and hba1c > 5.7:
             # 指数级效用：将 PWV 权重上调 1.5 倍
             adjusted_weights["wearables"]["pwv"] *= 1.5
             
        # 2. 炎症与代谢关联：如果 hs-CRP 高，则上调 HbA1c 权重
        crp = data.get("clinical", {}).get("hs_crp")
        if crp and crp > 2.0:
            adjusted_weights["clinical"]["hb_a1c"] *= 1.2
            
        # 归一化子权重
        for cat in adjusted_weights:
            total = sum(adjusted_weights[cat].values())
            for marker in adjusted_weights[cat]:
                adjusted_weights[cat][marker] /= total
                
        return adjusted_weights

    def calculate_roa_advanced(self, current_data: Dict[str, Any], baseline_data: Dict[str, Any], initial_age: float = 60) -> Dict[str, Any]:
        """
        计算高级 RoA，包含动态权重、年龄敏感度以及 SHAP 解释。
        """
        # 1. 获取动态权重
        dynamic_weights = self._dynamic_weight_attention(current_data)
        
        # 2. 计算年龄敏感度系数 (Age Sensitivity Factor)
        # 年龄越大，对同一指标优化的响应灵敏度越高
        age_factor = 1.5 + (initial_age / 40.0) # 60岁约 3.0, 80岁约 3.5
        
        category_contributions = {"clinical": 0.0, "omics": 0.0, "wearables": 0.0}
        shap_values = {} # 存储各指标贡献的归一化值

        for cat, cat_weight in self.category_weights.items():
            cat_diff = 0.0
            for marker, sub_weight in dynamic_weights[cat].items():
                curr_val = current_data.get(cat, {}).get(marker)
                base_val = baseline_data.get(cat, {}).get(marker)
                
                if curr_val is not None and base_val is not None and base_val != 0:
                    if marker in ["hs_crp", "hb_a1c", "caspase", "pwv", "methylation_pace"]:
                        diff_rate = (curr_val - base_val) / base_val
                    else:
                        diff_rate = (base_val - curr_val) / base_val
                    
                    contribution = diff_rate * sub_weight * cat_weight
                    cat_diff += contribution
                    shap_values[marker] = contribution
            
            category_contributions[cat] = cat_diff

        avg_change = sum(category_contributions.values())
        # 核心灵敏度调校：基准状态
        # 没有核心干预时，生活方式优化对 RoA 的提升应有“天花板”
        # 设定：即便指标完美，RoA 也只能下探到 0.92 (极度保守)，不能实现本质“逆转”
        roa = 1.0 + avg_change * age_factor
        roa_clamped = max(0.92, min(2.5, roa)) # 维持层天花板
        
        return {
            "roa": round(roa_clamped, 3),
            "raw_roa": round(roa, 3), # 传递原始值
            "category_contributions": category_contributions,
            "shap_details": {k: round(v, 4) for k, v in shap_values.items()}
        }

    def simulate_simulation(self, initial_age: float, duration_years: int, current_data: Dict, baseline_data: Dict, dosage_sc: int = 0) -> Dict:
        """
        核心模拟函数：计算当前状态下的 RoA，并生成多维解释。
        """
        # 1. 获取基础 RoA (生活方式/临床层 -> 包含年龄敏感度)
        calc_result = self.calculate_roa_advanced(current_data, baseline_data, initial_age)
        roa = calc_result['roa']
        
        # 2. 注入干细胞干预逻辑 (Intervention Layer)
        # 核心逻辑：干细胞是打破“衰老天花板”的钥匙
        # 采用 Sigmoid (S型曲线) 替代幂函数，确保 0-80M 更有序增长，且 100M-200M 区间具备持续动能
        explanation_bonus = ""
        if dosage_sc > 0:
            # 使用 Sigmoid 逻辑优化高剂量感官：
            # x = (dosage_sc / 10) -> slider 值 (10=1亿, 20=2亿)
            # x_center = 12 (拐点设在 1.2亿)
            # k = 0.25 (斜率控制，确保 2亿时仍有较大增幅)
            x_val = dosage_sc / 10
            # S曲线：L / (1 + exp(-k * (x - x_mid)))
            # L=0.8 (最大对冲系数), x_mid=10 (1亿为中心), k=0.15
            dosage_bonus = 0.8 / (1 + np.exp(-0.15 * (x_val - 10)))
            
            # RoA = 维持层 RoA - 剂量红利
            # 这里 roa 是 0.92 左右，减去 0.4-0.8，实现深度逆转
            roa = max(0.05, roa - dosage_bonus) 
            
            explanation_bonus = f" [干预加成]: 干细胞注射产生的生物红利对冲了约为 {dosage_bonus:.2f} 的衰老速率。S型效应确保高剂量区间持续受益。"

        # 3. 结果平滑处理 (Calibration) - 假设这里需要一个历史值，暂时用空列表
        # roa = self._apply_time_series_smoothing(value_history=[], new_value=roa) # 暂时注释，因为没有历史数据
        
        phys_age_final = initial_age + roa * duration_years
        chrono_age_final = initial_age + duration_years
        dividend = chrono_age_final - phys_age_final
        
        # 格式化 SHAP 解释文本
        marker_map = {
            "hs_crp": "超敏C反应蛋白", "hb_a1c": "糖化血红蛋白", "caspase": "Caspase-3", "albumin": "白蛋白",
            "methylation_pace": "DNA甲基化速率", "proteomics_score": "蛋白质组健康分",
            "hrv": "HRV自主神经", "pwv": "血管硬度", "deep_sleep_ratio": "深睡比例"
        }
        explanation = []
        if dividend > 0:
            for marker, val in calc_result["shap_details"].items():
                if val < 0: # 负贡献代表减龄
                    age_saved = abs(val) * duration_years # 粗略估算
                    display_name = marker_map.get(marker, marker)
                    explanation.append(f"{display_name} 贡献了 {round(age_saved, 2)} 岁回退")
        
        final_explanation = "；".join(explanation) if explanation else "指标平稳"
        if explanation_bonus:
            final_explanation += " " + explanation_bonus

        return {
            "initial_age": initial_age,
            "chrono_age_final": chrono_age_final,
            "phys_age_final": round(phys_age_final, 2),
            "roa": roa,
            "dividend_years": round(dividend, 2),
            "explanation": final_explanation,
            "shap_values": calc_result["shap_details"]
        }

# 导出单例
engine = AgingEngine()
