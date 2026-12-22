const I18N = {
  en: {
    subtitle: "Ho Chi Minh City · All 22 Districts Lakehouse",
    tabLive: "Live Air & Running Advisor",
    tabDq: "Data Quality & Lakehouse Monitor",
    tabProduct: "Product Analytics & CDC",
    heroTitle: "Ho Chi Minh City Air Quality — All 22 Districts",
    heroDesc:
      "Live hourly PM2.5, US AQI, and 24-hour running suitability scores across all 16 districts, Thu Duc City & 5 counties.",
    filterAll: "All (22)",
    filterCentral: "Central (7)",
    filterEast: "East · Thu Duc (1)",
    filterSouth: "South (3)",
    filterWest: "West (5)",
    filterNorth: "North (3)",
    filterSuburban: "Suburban (3)",
    searchPlaceholder: "Search district (e.g. District 7, Thu Duc, Can Gio)...",
    cleanestLabel: "Cleanest now:",
    highestLabel: "Highest PM2.5:",
    cityAvgLabel: "HCMC avg:",
    rolling24h: "24h Avg PM2.5",
    runningScore: "Outdoor Score",
    temperature: "Temperature",
    humidityWind: "Humidity / Wind",
    windowsTitle: "Best Running & Outdoor Windows (Next 24h)",
    windowsSub:
      "Ranked from dbt Gold mart mart_best_running_windows (05:00–21:00 local time).",
    chartSub:
      "Solid line = observed telemetry · Dashed line = forecast · Red dotted line = WHO 24h PM2.5 guideline (15 µg/m³).",
    metricScore: "Score",
    dqTitle: "Data Quality, Quarantine & Iceberg Lakehouse Monitor",
    dqDesc:
      "Live observability across Bronze, Silver, Quarantine, and dbt Gold layers (zero-cost FinOps serving).",
    kpiPassRate: "Data Quality Pass Rate",
    kpiPassSub: "Pydantic Contracts + Spatial Cross-Check",
    kpiSilver: "Clean Silver Records",
    kpiSilverSub: "Idempotently deduplicated in Iceberg v2",
    kpiQuarantine: "Quarantined Anomalies",
    kpiQuarantineSub: "Isolated faulty sensor records (DLQ)",
    kpiScd: "SCD Type 2 Zone Versions",
    kpiScdSub: "Tracked via dbt snapshot (snap_dim_zone)",
    lineageTitle: "End-to-End Medallion & Governance Lineage",
    slaTableTitle: "Per-Zone Freshness & Quality SLA (mart_zone_quality_sla)",
    colZone: "Zone",
    colClean: "Clean",
    colQuar: "Quarantined",
    colPass: "Pass %",
    colTier: "Tier",
    colSla: "SLA",
    quarantineTitle: "Quarantine Failure Reasons & Iceberg Snapshots",
    snapshotsHead: "Active Apache Iceberg v2 Snapshots",
    parquetHead: "Downloadable Gold Mart Parquet Snapshots",
    updatedPrefix: "Synced UTC:",
    avoidPrefix: "Avoid peak pollution:",
    noQuarantine: "0 anomalies quarantined in current snapshot — all sensors healthy.",
    observedAt: "Observed local time:",
    prodTitle: "Product Analytics, Retention Cohorts & Debezium CDC",
    prodDesc:
      "Real-time OLTP state captured via PostgreSQL WAL → Debezium CDC → Redpanda Stream-Table Join → dbt Product Marts.",
    kpiUsers: "Total Bot Users",
    kpiUsersSub: "Tracked in OLTP app.users",
    kpiSubs: "Active Subscriptions",
    kpiSubsSub: "Synced to KTable via Debezium CDC",
    kpiActivation: "Subscribe Conversion",
    kpiActivationSub: "bot_started → zone_subscribed",
    kpiPrecision: "Alert Precision",
    kpiPrecisionSub: "% feedback rated Helpful",
    cdcArchTitle: "Real-Time Debezium CDC & Stream-Table Join Topology",
    funnelTitle: "Activation Funnel (mart_product_funnel)",
    precisionTitle: "Alert Delivery & Feedback Precision (mart_alert_precision)",
    cohortTitle: "Daily Signup Retention Cohort (mart_user_retention_cohort)",
    colAlertType: "Alert Type",
    colSent: "Sent",
    colCtr: "Feedback CTR",
    colHelpful: "Helpful",
    colPrecision: "Precision",
    colCohortDate: "Cohort Date",
    colCohortSize: "Users",
    advice: {
      Good: "Air quality is clean. Ideal conditions for running, cycling, and outdoor activities.",
      Moderate:
        "Acceptable air quality. Most people can exercise outdoors; unusually sensitive groups should monitor symptoms.",
      "Unhealthy for Sensitive Groups":
        "Children, elders, and sensitive runners should shorten intense outdoor workouts or pick a cleaner window.",
      Unhealthy:
        "Limit prolonged outdoor exercise; wear a PM2.5 mask when commuting.",
      "Very Unhealthy":
        "Avoid outdoor running. Keep windows closed and use an air purifier if available.",
      Hazardous: "Health alert: stay indoors and avoid all outdoor physical exertion.",
      Unknown: "Telemetry category unavailable.",
    },
  },
  vi: {
    subtitle: "TP. Hồ Chí Minh · Trọn bộ 22 Quận/Huyện Lakehouse",
    tabLive: "Không khí Live & Giờ Chạy bộ",
    tabDq: "Giám sát Chất lượng Dữ liệu & Lakehouse",
    tabProduct: "Product Analytics & Debezium CDC",
    heroTitle: "Chất lượng Không khí TP.HCM — Trọn bộ 22 Quận / Huyện",
    heroDesc:
      "Chỉ số PM2.5, US AQI theo giờ và khung giờ chạy bộ sạch nhất trên 16 Quận, TP. Thủ Đức & 5 Huyện ngoại thành.",
    filterAll: "Tất cả (22)",
    filterCentral: "Trung tâm (7)",
    filterEast: "Khu Đông (1)",
    filterSouth: "Khu Nam (3)",
    filterWest: "Khu Tây (5)",
    filterNorth: "Khu Bắc (3)",
    filterSuburban: "Ngoại thành (3)",
    searchPlaceholder: "Tìm quận/huyện (vd: Quận 7, Thủ Đức, Gò Vấp, Cần Giờ)...",
    cleanestLabel: "Sạch nhất hiện tại:",
    highestLabel: "Bụi mịn cao nhất:",
    cityAvgLabel: "TB toàn TP.HCM:",
    rolling24h: "TB 24h PM2.5",
    runningScore: "Điểm Chạy bộ",
    temperature: "Nhiệt độ",
    humidityWind: "Độ ẩm / Gió",
    windowsTitle: "Khung giờ Vàng Chạy bộ & Ra ngoài (24h tới)",
    windowsSub:
      "Xếp hạng trực tiếp từ bảng Gold dbt mart_best_running_windows (05:00–21:00 giờ địa phương).",
    chartSub:
      "Nét liền = đã đo thực tế · Nét đứt = dự báo · Đường chấm đỏ = Ngưỡng khuyến nghị WHO 24h (15 µg/m³).",
    metricScore: "Điểm",
    dqTitle: "Giám sát Data Quality, Quarantine & Apache Iceberg Lakehouse",
    dqDesc:
      "Theo dõi toàn bộ tầng Bronze, Silver, Quarantine và dbt Gold (kiến trúc FinOps 0 đồng).",
    kpiPassRate: "Tỷ lệ Dữ liệu Đạt chuẩn",
    kpiPassSub: "Pydantic Data Contracts + Kiểm tra chéo không gian",
    kpiSilver: "Bản ghi Silver Sạch",
    kpiSilverSub: "Chống trùng lặp Idempotent trên Iceberg v2",
    kpiQuarantine: "Bản ghi Lỗi Cách ly",
    kpiQuarantineSub: "Dữ liệu cảm biến nhiễu/sai bị chặn (DLQ)",
    kpiScd: "Phiên bản SCD Type 2",
    kpiScdSub: "Theo dõi lịch sử trạm qua dbt snapshot",
    lineageTitle: "Luồng Kiến trúc Medallion & Quản trị Dữ liệu",
    slaTableTitle: "Độ tươi & SLA Chất lượng từng Khu vực (mart_zone_quality_sla)",
    colZone: "Khu vực",
    colClean: "Sạch",
    colQuar: "Cách ly",
    colPass: "Đạt %",
    colTier: "Hạng",
    colSla: "SLA",
    quarantineTitle: "Phân tích Lỗi Quarantine & Iceberg Snapshots",
    snapshotsHead: "Apache Iceberg v2 Snapshots Đang Hoạt động",
    parquetHead: "Tải trực tiếp Gold Mart Parquet Snapshots",
    updatedPrefix: "Cập nhật UTC:",
    avoidPrefix: "Nên tránh giờ ô nhiễm đỉnh điểm:",
    noQuarantine: "Không có bản ghi lỗi trong snapshot hiện tại — các trạm đều ổn định.",
    observedAt: "Thời điểm đo (giờ địa phương):",
    prodTitle: "Product Analytics, Retention Cohort & Debezium CDC",
    prodDesc:
      "Trạng thái OLTP đồng bộ qua PostgreSQL WAL → Debezium CDC → Redpanda Stream-Table Join → dbt Product Marts.",
    kpiUsers: "Tổng Người dùng Bot",
    kpiUsersSub: "Lưu tại OLTP app.users",
    kpiSubs: "Đăng ký Đang bật",
    kpiSubsSub: "Đồng bộ KTable qua Debezium CDC",
    kpiActivation: "Tỷ lệ Đăng ký",
    kpiActivationSub: "bot_started → zone_subscribed",
    kpiPrecision: "Độ chính xác Cảnh báo",
    kpiPrecisionSub: "% phản hồi đánh giá Hữu ích",
    cdcArchTitle: "Kiến trúc Debezium CDC & Stream-Table Join Thời gian thực",
    funnelTitle: "Phễu Kích hoạt Người dùng (mart_product_funnel)",
    precisionTitle: "Hiệu quả Cảnh báo & Phản hồi (mart_alert_precision)",
    cohortTitle: "Bảng Giữ chân Người dùng theo Ngày (mart_user_retention_cohort)",
    colAlertType: "Loại cảnh báo",
    colSent: "Đã gửi",
    colCtr: "Tỷ lệ phản hồi",
    colHelpful: "Hữu ích",
    colPrecision: "Độ chính xác",
    colCohortDate: "Ngày đăng ký",
    colCohortSize: "Số user",
    advice: {
      Good: "Không khí trong lành. Rất lý tưởng để chạy bộ, đạp xe và cho trẻ nhỏ vui chơi ngoài trời.",
      Moderate:
        "Chất lượng không khí ở mức chấp nhận được. Đa số mọi người có thể tập luyện bình thường.",
      "Unhealthy for Sensitive Groups":
        "Nhóm nhạy cảm, trẻ nhỏ và người chạy cường độ cao nên chọn khung giờ sạch hơn bên phải.",
      Unhealthy:
        "Hạn chế vận động mạnh ngoài trời kéo dài; nên đeo khẩu trang lọc bụi mịn PM2.5 khi di chuyển.",
      "Very Unhealthy":
        "Tránh chạy bộ ngoài trời. Đóng kín cửa sổ và sử dụng máy lọc không khí nếu có.",
      Hazardous: "Cảnh báo nguy hại: ở trong nhà và tránh hoàn toàn hoạt động thể chất ngoài trời.",
      Unknown: "Chưa có phân loại dữ liệu.",
    },
  },
};

const state = {
  payload: null,
  lang: "vi",
  region: "ALL",
  searchQuery: "",
  selectedZoneId: "hcmc-district-1",
  chartMetric: "pm25",
  chartInstance: null,
};

function districtLabel(z) {
  return state.lang === "vi" ? z.district_vi || z.district : z.district;
}

function cityLabel() {
  return state.lang === "vi" ? "TP. Hồ Chí Minh" : "Ho Chi Minh City";
}

function t(key) {
  return I18N[state.lang][key] || key;
}

function applyTranslations() {
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.getAttribute("data-i18n");
    if (I18N[state.lang][key]) {
      el.textContent = I18N[state.lang][key];
    }
  });
  document.getElementById("lang-en").classList.toggle("active", state.lang === "en");
  document.getElementById("lang-vi").classList.toggle("active", state.lang === "vi");
  const searchEl = document.getElementById("district-search");
  if (searchEl) {
    searchEl.placeholder = t("searchPlaceholder");
  }
  if (state.payload) {
    renderAll();
  }
}

function renderAll() {
  const { meta } = state.payload;
  const utcStr = (meta.generated_at_utc || "").slice(0, 16).replace("T", " ");
  document.getElementById("last-updated-pill").textContent = `${t("updatedPrefix")} ${utcStr}`;

  renderZoneGrid();
  renderSpotlight();
  renderWindows();
  renderChart();
  renderDqPanel();
  renderProductPanel();
}

function renderZoneGrid() {
  const grid = document.getElementById("zone-grid");
  const summaryEl = document.getElementById("hcmc-summary-strip");
  const allZones = state.payload.latest || [];

  // Citywide HCMC highlight chips (cleanest, highest PM2.5, city average)
  const validPm = allZones.filter((z) => z.pm25 !== null && z.pm25 !== undefined);
  if (summaryEl && validPm.length > 0) {
    const sorted = [...validPm].sort((a, b) => a.pm25 - b.pm25);
    const cleanest = sorted[0];
    const highest = sorted[sorted.length - 1];
    const avgPm = (validPm.reduce((s, z) => s + Number(z.pm25), 0) / validPm.length).toFixed(1);
    summaryEl.innerHTML = `
      <span class="summary-chip">${t("cityAvgLabel")} <strong class="mono">${avgPm} µg/m³</strong></span>
      <span class="summary-chip">🟢 ${t("cleanestLabel")} <strong>${districtLabel(cleanest)}</strong> (<span class="mono">${cleanest.pm25}</span>)</span>
      <span class="summary-chip">🟠 ${t("highestLabel")} <strong>${districtLabel(highest)}</strong> (<span class="mono">${highest.pm25}</span>)</span>
    `;
  }

  const q = state.searchQuery.trim().toLowerCase();
  const items = allZones.filter((z) => {
    const matchesRegion = state.region === "ALL" || z.region === state.region;
    if (!matchesRegion) return false;
    if (!q) return true;
    const hay = `${z.district} ${z.district_vi || ""} ${z.region}`.toLowerCase();
    return hay.includes(q);
  });

  if (!items.some((z) => z.zone_id === state.selectedZoneId) && items.length > 0) {
    state.selectedZoneId = items[0].zone_id;
  }

  grid.innerHTML = items
    .map((z) => {
      const selectedClass = z.zone_id === state.selectedZoneId ? "selected" : "";
      return `
        <button class="zone-card ${selectedClass}" data-zone="${z.zone_id}" type="button">
          <div class="zone-card-top">
            <div>
              <span class="zone-city">${z.region} · HCMC</span>
              <span class="zone-district">${districtLabel(z)}</span>
            </div>
            <span class="aqi-chip" style="background:${z.aqi_color_hex}">AQI ${z.us_aqi ?? "-"}</span>
          </div>
          <div class="zone-card-bottom">
            <span><span class="zone-pm mono">${z.pm25 ?? "-"}</span> µg/m³</span>
            <span class="mono">${z.temperature_c ?? "-"}°C · ${z.running_score}/100</span>
          </div>
        </button>
      `;
    })
    .join("");

  grid.querySelectorAll(".zone-card").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.selectedZoneId = btn.getAttribute("data-zone");
      renderZoneGrid();
      renderSpotlight();
      renderWindows();
      renderChart();
    });
  });
}

function renderSpotlight() {
  const z = state.payload.latest.find((x) => x.zone_id === state.selectedZoneId);
  if (!z) return;

  document.getElementById("spot-country-badge").textContent = `${z.region.toUpperCase()} · HCMC`;
  document.getElementById("spot-title").textContent = `${cityLabel()} — ${districtLabel(z)}`;
  const localTs = (z.observed_at_local || "").slice(0, 16).replace("T", " ");
  document.getElementById("spot-observed").textContent = `${t("observedAt")} ${localTs}`;

  const aqiBadge = document.getElementById("spot-aqi-badge");
  aqiBadge.style.background = z.aqi_color_hex;
  document.getElementById("spot-aqi-num").textContent = z.us_aqi ?? "--";

  const banner = document.getElementById("spot-health-banner");
  banner.style.borderLeftColor = z.aqi_color_hex;
  document.getElementById("spot-category").textContent = z.aqi_category;
  document.getElementById("spot-advice").textContent =
    I18N[state.lang].advice[z.aqi_category] || I18N[state.lang].advice.Unknown;

  document.getElementById("spot-pm25").textContent = z.pm25 ?? "--";
  document.getElementById("spot-rolling").textContent = z.pm25_rolling_24h_avg ?? "--";
  document.getElementById("spot-pm10").textContent = z.pm10 ?? "--";
  document.getElementById("spot-score").textContent = z.running_score ?? "--";
  document.getElementById("spot-temp").textContent = z.temperature_c ?? "--";
  document.getElementById("spot-hum-wind").textContent = `${z.relative_humidity_pct ?? "-"}% · ${z.wind_speed_kmh ?? "-"}`;
}

function renderWindows() {
  const listEl = document.getElementById("windows-list");
  const avoidEl = document.getElementById("avoid-window");
  const windows = state.payload.running_windows_by_zone[state.selectedZoneId] || [];

  const recommended = windows.filter((w) => w.window_type === "RECOMMENDED");
  const avoid = windows.find((w) => w.window_type === "AVOID_PEAK");

  listEl.innerHTML = recommended
    .map(
      (w, idx) => `
      <div class="window-row">
        <div>
          <div>
            <span class="window-rank">#${idx + 1}</span>
            <span class="window-time mono">${w.local_window_label}</span>
          </div>
          <div class="window-meta">
            PM2.5: <strong>${w.pm25}</strong> µg/m³ · AQI ${w.us_aqi ?? "-"} · ${w.temperature_c}°C · Rain ${w.precipitation_mm}mm
          </div>
        </div>
        <span class="score-pill mono">${w.running_score}/100</span>
      </div>
    `
    )
    .join("");

  if (avoid) {
    avoidEl.classList.remove("hidden");
    avoidEl.innerHTML = `<strong>⚠ ${t("avoidPrefix")}</strong> <span class="mono">${avoid.local_window_label}</span> — PM2.5 <strong>${avoid.pm25} µg/m³</strong> (US AQI ${avoid.us_aqi ?? "-"}, ${avoid.aqi_category})`;
  } else {
    avoidEl.classList.add("hidden");
  }
}

function renderChart() {
  const series = state.payload.series_by_zone[state.selectedZoneId] || [];
  const z = state.payload.latest.find((x) => x.zone_id === state.selectedZoneId);
  const metric = state.chartMetric;

  document.getElementById("chart-title").textContent = z
    ? `${districtLabel(z)} (${cityLabel()}) — 48h ${metric.toUpperCase()}`
    : "48h Trend";

  const labels = series.map((r) => (r.observed_at_local || "").slice(5, 16).replace("T", " "));
  const observedData = series.map((r) => (!r.is_forecast ? r[metric] : null));
  const forecastData = series.map((r, i) => {
    if (r.is_forecast) return r[metric];
    // Connect last observed point smoothly to first forecast point
    const next = series[i + 1];
    return next && next.is_forecast ? r[metric] : null;
  });

  const datasets = [
    {
      label: state.lang === "vi" ? "Đã đo (Observed)" : "Observed",
      data: observedData,
      borderColor: "#38bdf8",
      backgroundColor: "rgba(56, 189, 248, 0.14)",
      fill: true,
      tension: 0.3,
      pointRadius: 2,
      borderWidth: 2.5,
    },
    {
      label: state.lang === "vi" ? "Dự báo (Forecast)" : "Forecast",
      data: forecastData,
      borderColor: "#a78bfa",
      backgroundColor: "rgba(167, 139, 250, 0.08)",
      borderDash: [6, 5],
      fill: false,
      tension: 0.3,
      pointRadius: 2,
      borderWidth: 2,
    },
  ];

  if (metric === "pm25") {
    datasets.push({
      label: state.lang === "vi" ? "TB trượt 24h" : "24h Rolling Avg",
      data: series.map((r) => r.pm25_rolling_24h_avg),
      borderColor: "#f59e0b",
      borderWidth: 1.8,
      pointRadius: 0,
      fill: false,
      tension: 0.3,
    });
    datasets.push({
      label: "WHO 24h Guideline (15 µg/m³)",
      data: series.map(() => 15),
      borderColor: "rgba(239, 68, 68, 0.75)",
      borderDash: [3, 4],
      borderWidth: 1.5,
      pointRadius: 0,
      fill: false,
    });
  }

  const ctx = document.getElementById("trend-chart").getContext("2d");
  if (state.chartInstance) {
    state.chartInstance.destroy();
  }

  state.chartInstance = new Chart(ctx, {
    type: "line",
    data: { labels, datasets },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: "index", intersect: false },
      plugins: {
        legend: {
          labels: { color: "#cbd5e1", font: { family: "Inter", size: 12 } },
        },
      },
      scales: {
        x: {
          ticks: { color: "#94a3b8", maxTicksLimit: 10, font: { family: "JetBrains Mono", size: 11 } },
          grid: { color: "rgba(36, 50, 77, 0.45)" },
        },
        y: {
          beginAtZero: true,
          ticks: { color: "#94a3b8", font: { family: "JetBrains Mono", size: 11 } },
          grid: { color: "rgba(36, 50, 77, 0.45)" },
        },
      },
    },
  });
}

function renderDqPanel() {
  const { meta, quality_sla, quarantine_breakdown } = state.payload;

  document.getElementById("kpi-pass-rate").textContent = `${meta.overall_quality_pass_rate_pct}%`;
  document.getElementById("kpi-silver").textContent = meta.total_clean_records.toLocaleString();
  document.getElementById("kpi-quarantine").textContent = meta.total_quarantined_records.toLocaleString();
  document.getElementById("kpi-scd").textContent = meta.scd_type2_versions.toLocaleString();

  const tbody = document.getElementById("sla-tbody");
  tbody.innerHTML = quality_sla
    .map((r) => {
      const tierClass =
        r.quality_tier === "EXCELLENT"
          ? "badge-ok"
          : r.quality_tier === "GOOD"
          ? "badge-warn"
          : "badge-bad";
      const slaClass = r.sla_status === "HEALTHY" ? "badge-ok" : "badge-warn";
      return `
        <tr>
          <td><strong>${districtLabel(r)}</strong> <span class="muted small">(${r.region})</span></td>
          <td class="mono">${r.clean_records}</td>
          <td class="mono">${r.quarantined_records}</td>
          <td class="mono">${r.quality_pass_rate_pct}%</td>
          <td><span class="badge ${tierClass}">${r.quality_tier}</span></td>
          <td><span class="badge ${slaClass}">${r.sla_status}</span></td>
        </tr>
      `;
    })
    .join("");

  const qList = document.getElementById("quarantine-list");
  if (!quarantine_breakdown || quarantine_breakdown.length === 0) {
    qList.innerHTML = `<div class="info-row"><span class="muted">${t("noQuarantine")}</span></div>`;
  } else {
    qList.innerHTML = quarantine_breakdown
      .map(
        (q) => `
        <div class="info-row">
          <span class="mono">${q.failure_reason}</span>
          <span class="badge badge-warn mono">${q.record_count} rows</span>
        </div>
      `
      )
      .join("");
  }

  const sList = document.getElementById("snapshots-list");
  sList.innerHTML = (meta.iceberg_snapshots || [])
    .map(
      (s) => `
      <div class="info-row">
        <span class="mono">${s.table_name}</span>
        <span class="mono muted small">snap ${String(s.snapshot_id).slice(0, 12)}… · ${s.row_count} rows</span>
      </div>
    `
    )
    .join("");
}

function renderProductPanel() {
  const pa = state.payload.product_analytics;
  if (!pa) return;

  const meta = pa.source_meta || {};
  const funnel = pa.funnel || [];
  const cohorts = pa.retention_cohorts || [];
  const precision = pa.alert_precision || [];

  const modeBadge = document.getElementById("product-mode-badge");
  const mode = meta.data_mode || "empty";
  if (mode === "live_postgres_cdc" || mode === "live_sqlite_oltp") {
    modeBadge.className = "badge badge-ok mono";
    modeBadge.textContent = `LIVE OLTP (${mode})`;
  } else {
    modeBadge.className = "badge badge-warn mono";
    modeBadge.textContent = "CDC SIMULATION DATASET";
  }

  document.getElementById("kpi-prod-users").textContent = (meta.total_users ?? 0).toLocaleString();
  document.getElementById("kpi-prod-subs").textContent = (meta.active_subscriptions ?? 0).toLocaleString();

  const subStage = funnel.find((f) => f.stage_name === "zone_subscribed");
  document.getElementById("kpi-prod-conv").textContent = subStage
    ? `${subStage.overall_conversion_pct}%`
    : "0%";

  const totalFeedback = precision.reduce((acc, r) => acc + Number(r.feedback_responses || 0), 0);
  const totalHelpful = precision.reduce((acc, r) => acc + Number(r.helpful_count || 0), 0);
  const overallPrecision =
    totalFeedback > 0 ? ((100.0 * totalHelpful) / totalFeedback).toFixed(1) : "100.0";
  document.getElementById("kpi-prod-precision").textContent = `${overallPrecision}%`;

  const funnelEl = document.getElementById("funnel-bars");
  funnelEl.innerHTML = funnel
    .map(
      (f) => `
      <div class="funnel-row">
        <div class="funnel-meta">
          <span><strong>#${f.step_order}</strong> <code class="mono">${f.stage_name}</code></span>
          <span class="mono"><strong>${f.users_reached}</strong> users (${f.overall_conversion_pct}% · step ${f.step_conversion_pct}%)</span>
        </div>
        <div class="funnel-track">
          <div class="funnel-fill" style="width:${Math.max(4, f.overall_conversion_pct)}%"></div>
        </div>
      </div>
    `
    )
    .join("");

  const precBody = document.getElementById("precision-tbody");
  precBody.innerHTML = precision
    .map(
      (r) => `
      <tr>
        <td class="mono"><strong>${r.alert_type}</strong></td>
        <td class="mono">${r.total_deliveries}</td>
        <td class="mono">${r.feedback_ctr_pct}%</td>
        <td class="mono">${r.helpful_count} / ${r.feedback_responses}</td>
        <td><span class="badge badge-ok mono">${r.alert_precision_pct}%</span></td>
      </tr>
    `
    )
    .join("");

  const cohortBody = document.getElementById("cohort-tbody");
  const heatStyle = (pct) => {
    const alpha = Math.min(0.65, Math.max(0.08, Number(pct) / 110));
    return `background: rgba(16, 185, 129, ${alpha.toFixed(2)}); color: #f8fafc;`;
  };
  cohortBody.innerHTML = cohorts
    .map(
      (c) => `
      <tr>
        <td class="mono">${c.cohort_date}</td>
        <td class="mono"><strong>${c.cohort_size}</strong></td>
        <td><span class="cohort-cell mono" style="${heatStyle(c.day_1_retention_pct)}">${c.day_1_retention_pct}%</span></td>
        <td><span class="cohort-cell mono" style="${heatStyle(c.day_3_retention_pct)}">${c.day_3_retention_pct}%</span></td>
        <td><span class="cohort-cell mono" style="${heatStyle(c.day_7_retention_pct)}">${c.day_7_retention_pct}%</span></td>
      </tr>
    `
    )
    .join("");
}

function wireEvents() {
  document.getElementById("lang-en").addEventListener("click", () => {
    state.lang = "en";
    applyTranslations();
  });
  document.getElementById("lang-vi").addEventListener("click", () => {
    state.lang = "vi";
    applyTranslations();
  });

  const tabLive = document.getElementById("tab-live");
  const tabDq = document.getElementById("tab-dq");
  const tabProduct = document.getElementById("tab-product");
  const panelLive = document.getElementById("panel-live");
  const panelDq = document.getElementById("panel-dq");
  const panelProduct = document.getElementById("panel-product");

  const tabs = [
    [tabLive, panelLive],
    [tabDq, panelDq],
    [tabProduct, panelProduct],
  ];
  tabs.forEach(([btn, panel]) => {
    btn.addEventListener("click", () => {
      tabs.forEach(([b, p]) => {
        b.classList.toggle("active", b === btn);
        p.classList.toggle("hidden", p !== panel);
      });
    });
  });

  const searchInput = document.getElementById("district-search");
  if (searchInput) {
    searchInput.addEventListener("input", (e) => {
      state.searchQuery = e.target.value || "";
      renderZoneGrid();
    });
  }

  document.querySelectorAll(".filter-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".filter-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.region = btn.getAttribute("data-region");
      renderZoneGrid();
      renderSpotlight();
      renderWindows();
      renderChart();
    });
  });

  document.querySelectorAll(".metric-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".metric-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.chartMetric = btn.getAttribute("data-metric");
      renderChart();
    });
  });
}

async function init() {
  wireEvents();
  try {
    const resp = await fetch("./data/dashboard_payload.json", { cache: "no-store" });
    if (!resp.ok) {
      throw new Error(`HTTP ${resp.status} loading dashboard_payload.json`);
    }
    state.payload = await resp.json();
    applyTranslations();
  } catch (err) {
    const banner = document.getElementById("error-banner");
    banner.classList.remove("hidden");
    banner.textContent = `Could not load Gold serving payload: ${err.message}. Run 'uv run aeropulse-build' first.`;
  }
}

init();
