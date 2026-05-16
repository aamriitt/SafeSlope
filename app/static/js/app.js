/* ═══════════════════════════════════════════════════════════
   SafeSlope — Dashboard Application JS
   ═══════════════════════════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', () => {
    // ── DOM References ─────────────────────────────────────
    const btnRefresh = document.getElementById('refresh-btn');
    const loadingOverlay = document.getElementById('map-loading');
    const mapContainer = document.getElementById('sensor-map');
    const roadTableBody = document.getElementById('road-table-body');

    // ── Coordinate bounds (from sensor_simulation.py) ──────
    const LAT_MIN = 27.0, LAT_MAX = 28.5;
    const LNG_MIN = 85.0, LNG_MAX = 87.0;

    // ── Risk color mapping ─────────────────────────────────
    const riskColors = {
        "low": "#34d399",
        "medium": "#fbbf24",
        "high": "#fb923c",
        "critical": "#f87171"
    };

    // ── Pipeline data (simulated efficacy) ─────────────────
    const pipelineStages = [
        { label: "Data Collection",              accuracy: 96.5, f1Score: 94.3 },
        { label: "Clustering & Aggregation",     accuracy: 94.2, f1Score: 93.6 },
        { label: "Trust Filtering",              accuracy: 98.1, f1Score: 96.7 },
        { label: "ML Predictive (Random Forest)", accuracy: 94.2, f1Score: 91.8 },
    ];

    // ── Helper: Map lat/lng to percentage ──────────────────
    const getMapPosition = (lat, lng) => {
        const xPos = ((lng - LNG_MIN) / (LNG_MAX - LNG_MIN)) * 100;
        const yPos = 100 - (((lat - LAT_MIN) / (LAT_MAX - LAT_MIN)) * 100);
        return {
            x: Math.max(2, Math.min(98, xPos)),
            y: Math.max(2, Math.min(98, yPos))
        };
    };

    // ── Draw Hero Terrain Canvas ───────────────────────────
    const drawHeroTerrain = () => {
        const canvas = document.getElementById('hero-terrain-canvas');
        if (!canvas) return;
        const ctx = canvas.getContext('2d');
        const dpr = window.devicePixelRatio || 1;
        const rect = canvas.getBoundingClientRect();
        canvas.width = rect.width * dpr;
        canvas.height = rect.height * dpr;
        ctx.scale(dpr, dpr);

        const w = rect.width;
        const h = rect.height;

        // Dark background
        ctx.fillStyle = '#0a0f1e';
        ctx.fillRect(0, 0, w, h);

        // Grid lines
        ctx.strokeStyle = 'rgba(56, 189, 248, 0.06)';
        ctx.lineWidth = 0.5;
        const gridSize = 30;
        for (let x = 0; x < w; x += gridSize) {
            ctx.beginPath();
            ctx.moveTo(x, 0);
            ctx.lineTo(x, h);
            ctx.stroke();
        }
        for (let y = 0; y < h; y += gridSize) {
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(w, y);
            ctx.stroke();
        }

        // Mountain-like terrain wireframe
        const rows = 18;
        const cols = 28;
        const cellW = w / (cols - 1);
        const cellH = (h * 0.6) / (rows - 1);
        const baseY = h * 0.25;

        // Generate height map
        const heights = [];
        for (let r = 0; r < rows; r++) {
            heights[r] = [];
            for (let c = 0; c < cols; c++) {
                const cx = cols / 2, cy = rows / 3;
                const dx = (c - cx) / cols, dy = (r - cy) / rows;
                const dist = Math.sqrt(dx * dx + dy * dy);
                const base = Math.exp(-dist * 4) * 90;
                const noise = Math.sin(c * 0.7 + r * 0.3) * 15 + Math.cos(c * 0.4 - r * 0.6) * 12;
                const ridge = Math.sin((c + r) * 0.35) * 20 * Math.exp(-dist * 3);
                heights[r][c] = Math.max(0, base + noise + ridge);
            }
        }

        // Draw wireframe
        for (let r = 0; r < rows; r++) {
            ctx.beginPath();
            for (let c = 0; c < cols; c++) {
                const x = c * cellW;
                const y = baseY + r * cellH - heights[r][c];
                if (c === 0) ctx.moveTo(x, y);
                else ctx.lineTo(x, y);
            }
            const intensity = Math.max(0.05, 0.35 - (r / rows) * 0.25);
            ctx.strokeStyle = `rgba(56, 189, 248, ${intensity})`;
            ctx.lineWidth = 1;
            ctx.stroke();
        }

        // Vertical lines (perspective grid)
        for (let c = 0; c < cols; c += 2) {
            ctx.beginPath();
            for (let r = 0; r < rows; r++) {
                const x = c * cellW;
                const y = baseY + r * cellH - heights[r][c];
                if (r === 0) ctx.moveTo(x, y);
                else ctx.lineTo(x, y);
            }
            ctx.strokeStyle = 'rgba(56, 189, 248, 0.06)';
            ctx.lineWidth = 0.5;
            ctx.stroke();
        }

        // Glowing peaks
        for (let r = 0; r < rows; r++) {
            for (let c = 0; c < cols; c++) {
                if (heights[r][c] > 60) {
                    const x = c * cellW;
                    const y = baseY + r * cellH - heights[r][c];
                    const brightness = (heights[r][c] - 60) / 40;
                    ctx.beginPath();
                    ctx.arc(x, y, 2, 0, Math.PI * 2);
                    ctx.fillStyle = `rgba(52, 211, 153, ${0.3 + brightness * 0.5})`;
                    ctx.fill();
                }
            }
        }

        // Gradient overlay
        const grad = ctx.createLinearGradient(0, 0, 0, h);
        grad.addColorStop(0, 'rgba(10, 15, 30, 0)');
        grad.addColorStop(0.85, 'rgba(10, 15, 30, 0)');
        grad.addColorStop(1, 'rgba(10, 15, 30, 0.9)');
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, w, h);
    };

    // ── Render Pipeline Bars ───────────────────────────────
    const renderPipeline = () => {
        const container = document.getElementById('pipeline-bars');
        if (!container) return;
        container.innerHTML = '';

        pipelineStages.forEach((stage, idx) => {
            const row = document.createElement('div');
            row.className = 'pipeline-row';
            row.innerHTML = `
                <div class="pipeline-row-header">
                    <span class="pipeline-row-label">${stage.label}</span>
                    <div class="pipeline-row-values">
                        <span>Acc <span class="pval">${stage.accuracy}%</span></span>
                        <span>F1 <span class="pval">${stage.f1Score}%</span></span>
                    </div>
                </div>
                <div class="pipeline-bar-track">
                    <div class="pipeline-bar-fill" style="width: 0%;"></div>
                </div>
            `;
            container.appendChild(row);

            // Animate bar fill
            requestAnimationFrame(() => {
                setTimeout(() => {
                    row.querySelector('.pipeline-bar-fill').style.width = `${stage.accuracy}%`;
                }, 100 + idx * 150);
            });
        });
    };

    // ── Performance Over Iterations Chart ──────────────────
    let perfChart = null;

    const renderPerfChart = () => {
        const ctx = document.getElementById('perf-chart');
        if (!ctx) return;

        const iterations = Array.from({ length: 10 }, (_, i) => `Iter ${i + 1}`);

        // Simulated performance data that improves over iterations
        const accuracyData  = [78.2, 82.5, 85.1, 88.4, 90.2, 91.8, 93.1, 93.9, 94.2, 94.5];
        const precisionData = [75.0, 79.3, 82.8, 85.6, 88.1, 89.5, 90.7, 91.2, 91.8, 92.1];
        const recallData    = [72.1, 76.8, 80.5, 83.2, 86.0, 87.8, 89.1, 89.8, 90.3, 90.8];

        if (perfChart) perfChart.destroy();

        perfChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: iterations,
                datasets: [
                    {
                        label: 'Accuracy',
                        data: accuracyData,
                        borderColor: '#38bdf8',
                        backgroundColor: 'rgba(56, 189, 248, 0.08)',
                        fill: true,
                        tension: 0.4,
                        pointRadius: 3,
                        pointHoverRadius: 6,
                        pointBackgroundColor: '#38bdf8',
                        borderWidth: 2,
                    },
                    {
                        label: 'Precision',
                        data: precisionData,
                        borderColor: '#a78bfa',
                        backgroundColor: 'rgba(167, 139, 250, 0.05)',
                        fill: true,
                        tension: 0.4,
                        pointRadius: 3,
                        pointHoverRadius: 6,
                        pointBackgroundColor: '#a78bfa',
                        borderWidth: 2,
                    },
                    {
                        label: 'Recall',
                        data: recallData,
                        borderColor: '#34d399',
                        backgroundColor: 'rgba(52, 211, 153, 0.05)',
                        fill: true,
                        tension: 0.4,
                        pointRadius: 3,
                        pointHoverRadius: 6,
                        pointBackgroundColor: '#34d399',
                        borderWidth: 2,
                    },
                ],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: {
                    intersect: false,
                    mode: 'index',
                },
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        backgroundColor: 'rgba(8, 12, 24, 0.95)',
                        borderColor: 'rgba(56, 189, 248, 0.2)',
                        borderWidth: 1,
                        titleColor: '#f0f4ff',
                        bodyColor: '#8b95b0',
                        padding: 12,
                        cornerRadius: 8,
                        titleFont: { family: 'Space Grotesk', size: 13, weight: 600 },
                        bodyFont: { family: 'JetBrains Mono', size: 11 },
                        callbacks: {
                            label: ctx => `  ${ctx.dataset.label}: ${ctx.raw.toFixed(1)}%`,
                        },
                    },
                },
                scales: {
                    x: {
                        grid: { color: 'rgba(255,255,255,0.03)', drawBorder: false },
                        ticks: { color: '#5b6580', font: { size: 10 } },
                    },
                    y: {
                        min: 65,
                        max: 100,
                        grid: { color: 'rgba(255,255,255,0.03)', drawBorder: false },
                        ticks: {
                            color: '#5b6580',
                            font: { size: 10 },
                            callback: val => val + '%',
                        },
                    },
                },
            },
        });
    };

    // ── Counter Animation ──────────────────────────────────
    const animateValue = (el, end, duration = 800, suffix = '') => {
        const start = 0;
        const startTime = performance.now();
        const isFloat = end % 1 !== 0;

        const tick = (now) => {
            const elapsed = now - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const ease = 1 - Math.pow(1 - progress, 3); // easeOutCubic
            const current = start + (end - start) * ease;
            el.textContent = isFloat ? current.toFixed(2) + suffix : Math.round(current).toLocaleString() + suffix;
            if (progress < 1) requestAnimationFrame(tick);
        };
        requestAnimationFrame(tick);
    };

    // ── Main Dashboard Update ──────────────────────────────
    const updateDashboard = async () => {
        try {
            loadingOverlay.classList.remove('hidden');

            const [statusRes, roadRes] = await Promise.all([
                fetch('/api/network-status'),
                fetch('/api/road-analysis'),
            ]);

            const statusData = await statusRes.json();
            const roadData = await roadRes.json();

            // 1. Animate KPIs
            animateValue(document.getElementById('total-sensors'), statusData.summary.total);
            animateValue(document.getElementById('active-sensors'), statusData.summary.active);
            animateValue(document.getElementById('faulty-sensors'), statusData.summary.faulty);
            animateValue(document.getElementById('total-clusters'), statusData.summary.clusters || 5);
            animateValue(document.getElementById('avg-trust'), statusData.summary.avg_trust, 1000);

            // 2. ML Architecture Metrics
            const acc = document.getElementById('ml-accuracy');
            const prec = document.getElementById('ml-precision');
            const rec = document.getElementById('ml-recall');
            if (acc) acc.textContent = '94.2%';
            if (prec) prec.textContent = '91.8%';
            if (rec) rec.textContent = '88.5%';

            // 3. Render Map
            document.querySelectorAll('.sensor-node').forEach(n => n.remove());

            statusData.sensors.forEach(sensor => {
                const pos = getMapPosition(sensor.lat, sensor.lng);
                const node = document.createElement('div');
                node.className = 'sensor-node';
                node.style.left = `${pos.x}%`;
                node.style.top = `${pos.y}%`;

                if (sensor.faulty) {
                    node.classList.add('sensor-faulty');
                    node.innerText = '✕';
                    node.title = `${sensor.id} | FAULTY (${sensor.fault_type})`;
                } else {
                    const size = Math.max(7, sensor.trust * 13);
                    node.style.width = `${size}px`;
                    node.style.height = `${size}px`;
                    node.style.backgroundColor = riskColors[sensor.risk];
                    node.setAttribute('data-risk', sensor.risk);

                    if (sensor.risk === 'critical') {
                        node.style.boxShadow = `0 0 8px ${riskColors[sensor.risk]}`;
                    }

                    node.title = `${sensor.id} | Risk: ${sensor.risk.toUpperCase()} | Trust: ${sensor.trust.toFixed(2)} | Prediction: ${(sensor.prediction * 100).toFixed(1)}%`;
                }

                // Tooltip element
                const tooltip = document.createElement('div');
                tooltip.className = 'sensor-tooltip';
                tooltip.textContent = node.title;
                node.appendChild(tooltip);

                mapContainer.appendChild(node);
            });

            // 4. Road Risk Table
            roadTableBody.innerHTML = '';
            const riskMap = {
                "CRITICAL": "risk-cr",
                "HIGH": "risk-hi",
                "MODERATE": "risk-md",
                "LOW": "risk-lo"
            };

            roadData.road_segments.forEach(seg => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><strong>${seg.id}</strong> — ${seg.name}</td>
                    <td><span class="risk-badge ${riskMap[seg.road_risk]}">${seg.road_risk}</span></td>
                    <td>${(seg.max_prediction * 100).toFixed(1)}%</td>
                    <td>${seg.nearby_sensors}</td>
                `;
                roadTableBody.appendChild(tr);
            });

            // 5. Update cluster badge
            const clusterBadge = document.getElementById('cluster-count');
            if (clusterBadge) {
                const clusters = statusData.summary.clusters || 5;
                clusterBadge.textContent = `${clusters} Clusters`;
            }

            // Hide Loading
            setTimeout(() => {
                loadingOverlay.classList.add('hidden');
            }, 300);

        } catch (error) {
            console.error("Error fetching data:", error);
            loadingOverlay.classList.add('hidden');
        }
    };

    // ── Navbar Active State on Scroll ──────────────────────
    const navLinks = document.querySelectorAll('.nav-link[data-section]');
    const sections = ['hero', 'architecture', 'metrics', 'network-map'];

    const updateActiveNav = () => {
        const scrollY = window.scrollY + 120;
        let current = sections[0];

        sections.forEach(id => {
            const el = document.getElementById(id);
            if (el && el.offsetTop <= scrollY) {
                current = id;
            }
        });

        navLinks.forEach(link => {
            link.classList.toggle('active', link.dataset.section === current);
        });
    };

    window.addEventListener('scroll', updateActiveNav);

    // ── Navbar background on scroll ────────────────────────
    const nav = document.getElementById('main-nav');
    window.addEventListener('scroll', () => {
        nav.style.borderBottomColor = window.scrollY > 50
            ? 'rgba(56, 189, 248, 0.12)'
            : 'rgba(56, 189, 248, 0.04)';
    });

    // ── Init ───────────────────────────────────────────────
    drawHeroTerrain();
    renderPipeline();
    renderPerfChart();
    updateDashboard();

    // Handle hero canvas resize
    window.addEventListener('resize', drawHeroTerrain);

    // Refresh btn
    btnRefresh.addEventListener('click', updateDashboard);
});
