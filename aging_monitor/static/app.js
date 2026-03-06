document.addEventListener('DOMContentLoaded', () => {
    // 基础配置
    const patientNameInput = document.getElementById('patient-name');
    const baseAgeInput = document.getElementById('base-age');
    const durationInput = document.getElementById('duration');

    // 临床指标
    const crpSlider = document.getElementById('crp-slider');
    const hba1cSlider = document.getElementById('hba1c-slider');
    const albSlider = document.getElementById('alb-slider');

    // 组学指标
    const paceSlider = document.getElementById('pace-slider');
    const proteoSlider = document.getElementById('proteo-slider');

    // 穿戴/生理指标
    const hrvSlider = document.getElementById('hrv-slider');
    const pwvSlider = document.getElementById('pwv-slider');
    const sleepSlider = document.getElementById('sleep-slider');

    // 显示数值映射
    const displays = {
        'crp': document.getElementById('crp-display'),
        'hba1c': document.getElementById('hba1c-display'),
        'alb': document.getElementById('alb-display'),
        'pace': document.getElementById('pace-display'),
        'proteo': document.getElementById('proteo-display'),
        'hrv': document.getElementById('hrv-display'),
        'pwv': document.getElementById('pwv-display'),
        'sleep': document.getElementById('sleep-display')
    };

    // 统计面板
    const roaValue = document.getElementById('roa-value');
    const roaStatus = document.getElementById('roa-status');
    const physAgeValue = document.getElementById('phys-age-value');
    const dividendValue = document.getElementById('dividend-value');
    const agingHours = document.getElementById('aging-hours');
    const shapExplanation = document.getElementById('shap-explanation');

    // 按钮
    const runBtn = document.getElementById('run-btn');
    const reportBtn = document.getElementById('report-btn');
    const viewHistoryBtn = document.getElementById('view-history-btn');
    const closeReport = document.getElementById('close-report');
    const closeHistory = document.getElementById('close-history');
    const reportModal = document.getElementById('report-modal');
    const historyModal = document.getElementById('history-modal');
    const historyBody = document.getElementById('history-body');

    // 干涉剂量
    const dosageSlider = document.getElementById('dosage-slider');
    const dosageDisplay = document.getElementById('dosage-display');

    // 剂量-效应映射参数 (仿真模拟逻辑回归)
    const doseResponseMapping = {
        crp: (base, dose) => base - (base * 0.4 * Math.log10(dose / 20 + 1)),
        hba1c: (base, dose) => base - (base * 0.15 * Math.log10(dose / 50 + 1)),
        pace: (base, dose) => base - (base * 0.2 * Math.log10(dose / 30 + 1)),
        hrv: (base, dose) => base + (base * 0.4 * Math.log10(dose / 15 + 1)),
        pwv: (base, dose) => base - (base * 0.2 * Math.log10(dose / 40 + 1))
    };

    const applyDoseEffect = () => {
        const dose = parseFloat(dosageSlider.value);
        dosageDisplay.textContent = dose;
        if (dose === 0) return;

        // 模拟干细胞对各项指标的预期优化建议
        crpSlider.value = Math.max(0.1, doseResponseMapping.crp(2.5, dose)).toFixed(1);
        hba1cSlider.value = Math.max(4.0, doseResponseMapping.hba1c(5.6, dose)).toFixed(1);
        paceSlider.value = Math.max(0.6, doseResponseMapping.pace(1.0, dose)).toFixed(2);
        hrvSlider.value = Math.round(doseResponseMapping.hrv(40, dose));
        pwvSlider.value = Math.max(5.0, doseResponseMapping.pwv(9.0, dose)).toFixed(1);

        updateDisplays();
    };

    // 初始化 ECharts
    const chart = echarts.init(document.getElementById('main-chart'), 'dark');

    const updateDisplays = () => {
        dosageDisplay.textContent = dosageSlider.value;
        displays.crp.textContent = parseFloat(crpSlider.value).toFixed(1);
        displays.hba1c.textContent = parseFloat(hba1cSlider.value).toFixed(1);
        displays.alb.textContent = parseFloat(albSlider.value).toFixed(1);
        displays.pace.textContent = parseFloat(paceSlider.value).toFixed(2);
        displays.proteo.textContent = proteoSlider.value;
        displays.hrv.textContent = hrvSlider.value;
        displays.pwv.textContent = parseFloat(pwvSlider.value).toFixed(1);
        displays.sleep.textContent = sleepSlider.value;
    };

    const updateSimulation = async () => {
        updateDisplays();

        const payload = {
            patient_name: patientNameInput.value || "匿名用户",
            initial_age: parseInt(baseAgeInput.value || 66),
            duration: parseInt(durationInput.value || 10),
            dosage_sc: parseInt(dosageSlider.value),
            clinical: {
                hs_crp: parseFloat(crpSlider.value),
                hb_a1c: parseFloat(hba1cSlider.value),
                albumin: parseFloat(albSlider.value)
            },
            omics: {
                methylation_pace: parseFloat(paceSlider.value),
                proteomics_score: parseFloat(proteoSlider.value)
            },
            wearables: {
                hrv: parseFloat(hrvSlider.value),
                pwv: parseFloat(pwvSlider.value),
                deep_sleep_ratio: parseFloat(sleepSlider.value) / 100
            }
        };

        try {
            const response = await fetch('/api/simulate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await response.json();
            const res = data.summary;

            // 更新仪表盘数值
            roaValue.innerText = res.roa.toFixed(2);
            dividendValue.innerText = res.dividend_years.toFixed(1);
            physAgeValue.innerText = res.phys_age_final.toFixed(1);
            agingHours.innerText = (24 * res.roa).toFixed(1) + 'h';

            // 强化解释文本的可读性
            let explanation = res.explanation;
            shapExplanation.innerText = explanation;

            // 状态指示灯逻辑
            if (res.roa < 0.8) {
                roaStatus.innerText = '干预逆转模式 (显著减龄)';
                roaStatus.style.color = '#13ef95';
                roaStatus.style.textShadow = '0 0 10px rgba(19, 239, 149, 0.5)';
            } else if (res.roa < 1.0) {
                roaStatus.innerText = '优化慢行模式 (健康老化)';
                roaStatus.style.color = '#00f2fe';
                roaStatus.style.textShadow = 'none';
            } else if (res.roa < 1.05) {
                roaStatus.innerText = '基准维稳模式';
                roaStatus.style.color = '#fff';
                roaStatus.style.textShadow = 'none';
            } else {
                roaStatus.innerText = '加速老化风险';
                roaStatus.style.color = '#ff453a';
                roaStatus.style.textShadow = '0 0 10px rgba(255, 69, 58, 0.5)';
            }

            renderChart(data.chart_data);
            window.lastSimulationResult = data; // 保存结果用于报告
        } catch (error) {
            console.error('Sim Error:', error);
        }
    };

    const generateReport = () => {
        if (!window.lastSimulationResult) {
            alert("请先进行模拟测试");
            return;
        }
        const data = window.lastSimulationResult;
        const res = data.summary;
        const reportArea = document.getElementById('report-print-area');

        const html = `
            <div style="font-family: 'Outfit', sans-serif; color: #333; padding: 40px; background: #fff; border: 3px solid #00f2fe; border-radius: 12px; position: relative; overflow: hidden;">
                <div style="position: absolute; top: -50px; right: -50px; width: 200px; height: 200px; background: rgba(0, 242, 254, 0.05); border-radius: 50%;"></div>
                
                <h1 style="border-bottom: 3px solid #00f2fe; padding-bottom: 15px; color: #000; font-size: 2.2em; margin-top: 0;">老化逆转专家报告 <span style="font-size: 0.4em; vertical-align: middle; color: #888;">Expert Assessment</span></h1>
                
                <div style="margin: 25px 0; display: grid; grid-template-columns: 1fr 1fr; gap: 30px; font-size: 1.1em;">
                    <div>
                        <p style="margin: 8px 0;"><strong>患者姓名:</strong> <span style="color: #000; border-bottom: 1px dotted #ccc;">${patientNameInput.value || "未命名"}</span></p>
                        <p style="margin: 8px 0;"><strong>当前年龄:</strong> ${res.initial_age} 岁</p>
                    </div>
                    <div>
                        <p style="margin: 8px 0;"><strong>评估周期:</strong> ${durationInput.value} 年</p>
                        <p style="margin: 8px 0;"><strong>注射剂量:</strong> ${dosageSlider.value} 千万单位</p>
                    </div>
                </div>

                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin: 30px 0;">
                    <div style="background: #f8f9fa; padding: 25px; border-radius: 10px; border-top: 5px solid #00f2fe; text-align: center;">
                        <h3 style="margin-top: 0; color: #666; font-size: 1em;">预测生理年龄 (Final)</h3>
                        <div style="font-size: 3.5em; font-weight: 800; color: #000;">${res.phys_age_final} <span style="font-size: 0.3em; font-weight: 400; color: #888;">岁</span></div>
                    </div>
                    <div style="background: #eefdf7; padding: 25px; border-radius: 10px; border-top: 5px solid #13ef95; text-align: center;">
                        <h3 style="margin-top: 0; color: #138a5a; font-size: 1em;">累计节省生物寿命</h3>
                        <div style="font-size: 3.5em; font-weight: 800; color: #13ef95;">${res.dividend_years} <span style="font-size: 0.3em; font-weight: 400; color: #888;">年</span></div>
                    </div>
                </div>

                <div style="background: #fff8f0; padding: 20px; border-radius: 10px; border-left: 5px solid #ff9500; margin: 25px 0;">
                    <h3 style="margin-top: 0; color: #b26b00; font-size: 1.1em;">🧠 算法权威解释 (SHAP Contribution)</h3>
                    <p style="line-height: 1.6; color: #444; margin-bottom: 0;">${res.explanation}</p>
                </div>

                <div style="margin-top: 50px; border-top: 1px solid #eee; padding-top: 20px; font-size: 0.85em; color: #999; display: flex; justify-content: space-between;">
                    <span>Aging Tracker Accelerator Premium Edition</span>
                    <span>生成时间: ${new Date().toLocaleString()}</span>
                </div>
            </div>
        `;
        reportArea.innerHTML = html;
        reportModal.style.display = 'flex';
    };

    const renderChart = (chartData) => {
        const option = {
            backgroundColor: 'transparent',
            tooltip: { trigger: 'axis' },
            legend: { data: ['自然老化轨迹', '专家模型预测 (优化后)'], bottom: 0, textStyle: { color: '#888' } },
            grid: { top: '10%', bottom: '15%', left: '5%', right: '5%', containLabel: true },
            xAxis: { type: 'category', data: chartData.years, name: '年后' },
            yAxis: { type: 'value', min: 'dataMin', name: '生理等效年龄' },
            series: [
                {
                    name: '自然老化轨迹',
                    type: 'line',
                    data: chartData.chrono,
                    lineStyle: { width: 2, color: '#4facfe', type: 'dashed' },
                    symbol: 'circle'
                },
                {
                    name: '专家模型预测 (优化后)',
                    type: 'line',
                    data: chartData.phys,
                    smooth: true,
                    lineStyle: { width: 5, color: '#13ef95' },
                    areaStyle: {
                        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                            { offset: 0, color: 'rgba(19, 239, 149, 0.3)' },
                            { offset: 1, color: 'rgba(19, 239, 149, 0)' }
                        ])
                    }
                }
            ]
        };
        chart.setOption(option, true);
    };

    // 事件绑定
    [crpSlider, hba1cSlider, albSlider, paceSlider, proteoSlider, hrvSlider, pwvSlider, sleepSlider, baseAgeInput, durationInput].forEach(el => {
        el.addEventListener('input', () => {
            updateDisplays();
            updateSimulation(); // 实时联动
        });
    });

    dosageSlider.addEventListener('input', () => {
        applyDoseEffect();
        updateSimulation(); // 实时联动
    });

    runBtn.addEventListener('click', updateSimulation);
    reportBtn.addEventListener('click', generateReport);
    viewHistoryBtn.addEventListener('click', () => fetchHistory(patientNameInput.value));
    closeReport.addEventListener('click', () => reportModal.style.display = 'none');
    closeHistory.addEventListener('click', () => historyModal.style.display = 'none');

    const fetchHistory = async (name) => {
        if (!name) {
            alert("请输入患者姓名以查询历史");
            return;
        }
        try {
            const response = await fetch(`/api/history/${encodeURIComponent(name)}`);
            const records = await response.json();
            renderHistoryList(records);
            historyModal.style.display = 'flex';
        } catch (error) {
            console.error('History Fetch Error:', error);
            alert("加载历史记录失败");
        }
    };

    const renderHistoryList = (records) => {
        historyBody.innerHTML = '';
        if (records.length === 0) {
            historyBody.innerHTML = '<tr><td colspan="4" style="text-align:center; padding:20px;">暂无历史记录</td></tr>';
            return;
        }

        records.forEach(rec => {
            const tr = document.createElement('tr');
            tr.style.borderBottom = '1px solid rgba(255,255,255,0.1)';
            tr.innerHTML = `
                <td style="padding:10px;">${rec.timestamp}</td>
                <td style="padding:10px; color:#00f2fe;">${rec.roa.toFixed(2)}</td>
                <td style="padding:10px; color:#13ef95;">${rec.dividend.toFixed(1)}</td>
                <td style="padding:10px; text-align:center;">
                    <button class="secondary-btn" style="padding:4px 12px; font-size:0.8em;" onclick="window.viewHistoryReport('${rec.id}')">查看报告</button>
                </td>
            `;
            // 将记录存入局部缓存以便快速调取
            window.historyCache = window.historyCache || {};
            window.historyCache[rec.id] = rec;
            historyBody.appendChild(tr);
        });
    };

    // 公开到 window 以便 onclick 调用
    window.viewHistoryReport = (recordId) => {
        const rec = window.historyCache[recordId];
        if (!rec) return;

        // 构造模拟 Simulation 的 summary 结构以复用 generateReport 逻辑
        const mockSummary = {
            initial_age: rec.initial_age,
            phys_age_final: (rec.initial_age + rec.roa * rec.duration).toFixed(1),
            roa: rec.roa.toFixed(2),
            dividend_years: rec.dividend.toFixed(1),
            explanation: "历史评估记录，各分项指标详见原始报告。"
        };

        // 临时覆盖 lastSimulationResult 以生成历史报告
        const temp = window.lastSimulationResult;
        window.lastSimulationResult = { summary: mockSummary };

        // 渲染报告
        generateReport();

        // 恢复当前模拟结果
        window.lastSimulationResult = temp;
    };

    // 初始运行
    updateSimulation();

    window.addEventListener('resize', () => chart.resize());
});
