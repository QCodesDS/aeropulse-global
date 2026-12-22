const AREA_VI = {
  Central: "Khu Trung tâm",
  East: "Khu Đông",
  South: "Khu Nam",
  West: "Khu Tây",
  North: "Khu Bắc",
  Suburban: "Ngoại thành",
};

const AREA_EN = {
  Central: "Central HCMC",
  East: "East HCMC",
  South: "South HCMC",
  West: "West HCMC",
  North: "North HCMC",
  Suburban: "Suburban HCMC",
};

const CATEGORY_VI = {
  Good: "Trong lành",
  Moderate: "Trung bình",
  "Unhealthy for Sensitive Groups": "Hơi bụi (nhóm nhạy cảm)",
  Unhealthy: "Ô nhiễm",
  "Very Unhealthy": "Rất ô nhiễm",
  Hazardous: "Nguy hại",
  Unknown: "Đang cập nhật",
};

const I18N = {
  vi: {
    brandName: "Không Khí TP.HCM",
    brandTag: "Theo dõi bụi mịn 22 Quận/Huyện · AeroPulse",
    tabLive: "Giao diện Người dùng",
    tabDq: "Data Quality & Lakehouse",
    tabProduct: "Product Analytics & CDC",
    closeTech: "✕ Đóng góc kỹ sư",
    yourDistrictLabel: "📍 Khu vực của bạn:",
    compareAllLink: "So sánh cả 22 Quận/Huyện ↓",
    aqiShort: "Chỉ số AQI",
    actionMaskTitle: "Khẩu trang",
    actionSportTitle: "Thể thao & Trẻ nhỏ",
    actionWeatherTitle: "Thời tiết hiện tại",
    pm25Label: "Bụi mịn PM2.5",
    whoHint: "Mức an toàn WHO: dưới 15",
    outdoorScoreLabel: "Ra ngoài / Thể thao",
    humidityWindLabel: "Độ ẩm & Gió",
    windowsTitle: "Khung giờ sạch nhất 24h tới",
    windowsSub: "Gợi ý theo dự báo bụi mịn, nhiệt độ và lượng mưa (05:00 – 21:00).",
    chartSub:
      "Nét liền là thực tế đã đo · Nét đứt là dự báo sắp tới · Đường chấm xanh là ngưỡng an toàn WHO (15).",
    metricPm25: "Bụi mịn PM2.5",
    metricAqi: "Chỉ số AQI",
    metricScore: "Điểm thể thao",
    allDistrictsTitle: "So sánh nhanh 22 Quận / Huyện TP.HCM",
    allDistrictsSub:
      "Chạm vào quận/huyện bạn sống để xem chi tiết & tự lưu cho lần mở tiếp theo.",
    filterAll: "Tất cả (22)",
    filterCentral: "Trung tâm (7)",
    filterEast: "Khu Đông (1)",
    filterSouth: "Khu Nam (3)",
    filterWest: "Khu Tây (5)",
    filterNorth: "Khu Bắc (3)",
    filterSuburban: "Ngoại thành (3)",
    searchPlaceholder: "Tìm nhanh (vd: Quận 7, Thủ Đức, Gò Vấp, Cần Giờ)...",
    cleanestLabel: "Sạch nhất:",
    highestLabel: "Bụi cao nhất:",
    cityAvgLabel: "TB TP.HCM:",
    updatedAt: "Cập nhật lúc",
    measuredAt: "Đo lúc",
    today: "hôm nay",
    tomorrow: "sáng mai",
    tomorrowShort: "mai",
    avoidPrefix: "Bụi cao nhất vào",
    avoidSuffix: "— Nên hạn chế vận động mạnh ngoài trời.",
    dryWeather: "Khô ráo",
    rainWeather: "Có mưa",
    sourceGroundPrefix: "📡 Trạm đo thực địa:",
    sourceDistSuffix: "km",
    sourceAway: "cách",
    sourceSatellite: "🛰️ Mô hình khí quyển (Open-Meteo)",
    footerCredit: "Không Khí TP.HCM · Gộp trạm đo thực địa & Open-Meteo (cập nhật mỗi giờ)",
    footerTechBtn: "⚙️ Dành cho Kỹ sư / Tuyển dụng",
    noQuarantine: "0 bản ghi lỗi trong snapshot hiện tại — dữ liệu sạch.",
    advice: {
      Good: "Không khí trong lành, dễ chịu. Rất lý tưởng để chạy bộ, đi dạo và cho trẻ nhỏ vui chơi ngoài trời.",
      Moderate:
        "Chất lượng không khí ở mức chấp nhận được. Người bình thường sinh hoạt thoải mái; người có bệnh hô hấp nên theo dõi thêm.",
      "Unhealthy for Sensitive Groups":
        "Không khí hơi bụi. Trẻ nhỏ, người lớn tuổi và người dễ dị ứng nên rút ngắn thời gian vận động mạnh ngoài trời.",
      Unhealthy:
        "Không khí đang ô nhiễm. Hạn chế tập thể dục cường độ cao ngoài trời và nên đeo khẩu trang lọc bụi mịn khi ra đường.",
      "Very Unhealthy":
        "Ô nhiễm mức cao. Nên tập thể dục trong nhà, đóng kín cửa sổ và bật máy lọc không khí nếu có.",
      Hazardous: "Cảnh báo nguy hại cho sức khỏe. Hạn chế tối đa việc ra ngoài.",
      Unknown: "Đang cập nhật dữ liệu không khí.",
    },
    maskAdvice: {
      Good: "Không bắt buộc — hít thở thoải mái",
      Moderate: "Nên đeo khi đi xe máy giờ cao điểm",
      "Unhealthy for Sensitive Groups": "Trẻ nhỏ & người nhạy cảm nên đeo khẩu trang lọc bụi",
      Unhealthy: "Nên đeo khẩu trang chống bụi mịn (N95 / KF94)",
      "Very Unhealthy": "Bắt buộc đeo khẩu trang lọc bụi mịn khi ra ngoài",
      Hazardous: "Ở trong nhà; dùng khẩu trang N95 nếu bắt buộc di chuyển",
      Unknown: "--",
    },
    sportAdvice: {
      Good: "Chạy bộ & cho bé ra công viên thoải mái",
      Moderate: "Chạy bộ bình thường; ưu tiên khung giờ sạch bên cạnh",
      "Unhealthy for Sensitive Groups": "Nên tập nhẹ; tránh tập lâu vào giờ cao điểm bụi",
      Unhealthy: "Nên chuyển sang tập trong nhà hôm nay",
      "Very Unhealthy": "Không nên tập thể dục ngoài trời",
      Hazardous: "Tránh hoàn toàn hoạt động ngoài trời",
      Unknown: "--",
    },
  },
  en: {
    brandName: "AeroPulse HCMC",
    brandTag: "Ho Chi Minh City · All 22 Districts Air & Health",
    tabLive: "User View",
    tabDq: "Data Quality & Lakehouse",
    tabProduct: "Product Analytics & CDC",
    closeTech: "✕ Exit Engineering View",
    yourDistrictLabel: "📍 Your district:",
    compareAllLink: "Compare all 22 Districts ↓",
    aqiShort: "US AQI",
    actionMaskTitle: "Mask Guidance",
    actionSportTitle: "Exercise & Kids",
    actionWeatherTitle: "Current Weather",
    pm25Label: "Fine Dust PM2.5",
    whoHint: "WHO safe limit: under 15",
    outdoorScoreLabel: "Outdoor Comfort",
    humidityWindLabel: "Humidity & Wind",
    windowsTitle: "Cleanest Outdoor Hours (Next 24h)",
    windowsSub: "Ranked by forecast fine dust, temperature, and rain (05:00 – 21:00).",
    chartSub:
      "Solid line = measured · Dashed line = forecast · Green dotted line = WHO safe guideline (15).",
    metricPm25: "Fine Dust PM2.5",
    metricAqi: "US AQI",
    metricScore: "Outdoor Score",
    allDistrictsTitle: "Compare All 22 Ho Chi Minh City Districts",
    allDistrictsSub: "Tap any district to view details and remember it for your next visit.",
    filterAll: "All (22)",
    filterCentral: "Central (7)",
    filterEast: "East · Thu Duc (1)",
    filterSouth: "South (3)",
    filterWest: "West (5)",
    filterNorth: "North (3)",
    filterSuburban: "Suburban (3)",
    searchPlaceholder: "Search district (e.g. District 7, Thu Duc, Can Gio)...",
    cleanestLabel: "Cleanest:",
    highestLabel: "Highest dust:",
    cityAvgLabel: "HCMC avg:",
    updatedAt: "Updated",
    measuredAt: "Measured",
    today: "today",
    tomorrow: "tomorrow",
    tomorrowShort: "tmrw",
    avoidPrefix: "Highest dust around",
    avoidSuffix: "— Best to limit intense outdoor exercise.",
    dryWeather: "Dry",
    rainWeather: "Light rain",
    sourceGroundPrefix: "📡 Ground sensor:",
    sourceDistSuffix: "km away",
    sourceAway: "",
    sourceSatellite: "🛰️ Atmospheric model (Open-Meteo)",
    footerCredit: "AeroPulse HCMC · Multi-source ground sensors + Open-Meteo (refreshed hourly)",
    footerTechBtn: "⚙️ Engineering / Recruiter View",
    noQuarantine: "0 anomalies quarantined in current snapshot — all districts healthy.",
    advice: {
      Good: "Clean, fresh air. Ideal for running, cycling, and outdoor family activities.",
      Moderate: "Acceptable air quality. Great for most people; sensitive groups should monitor comfort.",
      "Unhealthy for Sensitive Groups":
        "Slightly dusty. Kids, older adults, and sensitive runners should shorten intense outdoor workouts.",
      Unhealthy: "Polluted air. Limit prolonged outdoor exercise and wear a PM2.5 mask when commuting.",
      "Very Unhealthy": "Heavy pollution. Exercise indoors and keep windows closed.",
      Hazardous: "Health alert: stay indoors and avoid all outdoor exertion.",
      Unknown: "Updating air quality metrics.",
    },
    maskAdvice: {
      Good: "Not needed — breathe easy",
      Moderate: "Recommended on motorbikes in traffic",
      "Unhealthy for Sensitive Groups": "Recommended for kids & sensitive people",
      Unhealthy: "Wear a PM2.5 / KF94 / N95 mask",
      "Very Unhealthy": "Strongly wear an N95 mask outdoors",
      Hazardous: "Stay indoors; N95 required if going out",
      Unknown: "--",
    },
    sportAdvice: {
      Good: "Great for running & parks with kids",
      Moderate: "Fine to run; pick a top clean hour",
      "Unhealthy for Sensitive Groups": "Keep workouts light; skip peak dust hours",
      Unhealthy: "Better to work out indoors today",
      "Very Unhealthy": "Avoid outdoor workouts",
      Hazardous: "Avoid all outdoor physical activity",
      Unknown: "--",
    },
  },
};

const STORAGE_KEYS = {
  district: "aeropulse_hcmc_district",
  theme: "aeropulse_hcmc_theme",
  lang: "aeropulse_hcmc_lang",
};

const urlParams = new URLSearchParams(window.location.search);
const initialTechMode = urlParams.get("view") === "tech";

const state = {
  payload: null,
  lang: initialTechMode ? "en" : localStorage.getItem(STORAGE_KEYS.lang) || "vi",
  theme: localStorage.getItem(STORAGE_KEYS.theme) || "light",
  techMode: initialTechMode,
  activeTab: initialTechMode ? "dq" : "live",
  region: "ALL",
  searchQuery: "",
  selectedZoneId: localStorage.getItem(STORAGE_KEYS.district) || "hcmc-district-1",
  chartMetric: "pm25",
  chartInstance: null,
};

function t(key) {
  return I18N[state.lang][key] || key;
}

function districtLabel(z) {
  return state.lang === "vi" ? z.district_vi || z.district : z.district;
}

function areaLabel(region) {
  return state.lang === "vi" ? AREA_VI[region] || region : AREA_EN[region] || region;
}

function categoryLabel(cat) {
  return state.lang === "vi" ? CATEGORY_VI[cat] || cat : cat;
}

function scoreWord(score) {
  if (state.lang === "vi") {
    if (score >= 75) return "Rất dễ chịu";
    if (score >= 55) return "Khá tốt";
    if (score >= 35) return "Trung bình";
    return "Nên tập trong nhà";
  }
  if (score >= 75) return "Great";
  if (score >= 55) return "Good";
  if (score >= 35) return "Fair";
  return "Stay indoors";
}

function formatVnTime(isoUtc) {
  if (!isoUtc) return "--";
  const d = new Date(isoUtc);
  if (Number.isNaN(d.getTime())) return isoUtc.slice(11, 16);
  const vnTime = new Intl.DateTimeFormat("vi-VN", {
    timeZone: "Asia/Ho_Chi_Minh",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  }).format(d);
  return `${vnTime} ${t("today")}`;
}

function formatLocalWindow(win, latestDateStr) {
  const winDate = (win.observed_at_local || "").slice(0, 10);
  const label = win.local_window_label || "";
  if (latestDateStr && winDate > latestDateStr) {
    return `${label} (${t("tomorrow")})`;
  }
  return `${label} (${t("today")})`;
}

function applyTheme() {
  document.documentElement.setAttribute("data-theme", state.theme);
  const btn = document.getElementById("theme-toggle");
  btn.textContent = state.theme === "light" ? "🌙" : "☀️";
  localStorage.setItem(STORAGE_KEYS.theme, state.theme);
  if (state.payload) {
    renderChart();
  }
}

function applyTechMode() {
  const tabBar = document.getElementById("tech-tab-bar");
  const panelLive = document.getElementById("panel-live");
  const panelDq = document.getElementById("panel-dq");
  const panelProduct = document.getElementById("panel-product");

  if (!state.techMode) {
    tabBar.classList.add("hidden");
    panelLive.classList.remove("hidden");
    panelDq.classList.add("hidden");
    panelProduct.classList.add("hidden");
    state.activeTab = "live";
  } else {
    tabBar.classList.remove("hidden");
    const map = { live: panelLive, dq: panelDq, product: panelProduct };
    const btns = {
      live: document.getElementById("tab-live"),
      dq: document.getElementById("tab-dq"),
      product: document.getElementById("tab-product"),
    };
    Object.keys(map).forEach((key) => {
      map[key].classList.toggle("hidden", key !== state.activeTab);
      btns[key].classList.toggle("active", key === state.activeTab);
    });
  }
  updateBrandHeader();
}

function updateBrandHeader() {
  const nameEl = document.getElementById("brand-name");
  const tagEl = document.getElementById("brand-tag");
  if (state.techMode) {
    nameEl.textContent = "AeroPulse HCMC";
    tagEl.textContent = "Engineering & Lakehouse Inspector · 22 Districts";
  } else {
    nameEl.textContent = t("brandName");
    tagEl.textContent = t("brandTag");
  }
}

function applyTranslations() {
  document.documentElement.lang = state.lang;
  localStorage.setItem(STORAGE_KEYS.lang, state.lang);
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.getAttribute("data-i18n");
    if (I18N[state.lang][key]) {
      el.textContent = I18N[state.lang][key];
    }
  });
  document.getElementById("lang-vi").classList.toggle("active", state.lang === "vi");
  document.getElementById("lang-en").classList.toggle("active", state.lang === "en");
  const searchEl = document.getElementById("district-search");
  if (searchEl) searchEl.placeholder = t("searchPlaceholder");
  updateBrandHeader();
  if (state.payload) {
    renderAll();
  }
}

function selectDistrict(zoneId, scrollTop = false) {
  state.selectedZoneId = zoneId;
  localStorage.setItem(STORAGE_KEYS.district, zoneId);
  const sel = document.getElementById("quick-district-select");
  if (sel) sel.value = zoneId;
  renderSpotlight();
  renderWindows();
  renderChart();
  renderZoneGrid();
  if (scrollTop) {
    window.scrollTo({ top: 0, behavior: "smooth" });
  }
}

function renderQuickSelect() {
  const sel = document.getElementById("quick-district-select");
  if (!sel) return;
  const all = state.payload.latest || [];
  if (!all.some((z) => z.zone_id === state.selectedZoneId) && all.length > 0) {
    state.selectedZoneId = all[0].zone_id;
  }

  const grouped = {};
  all.forEach((z) => {
    if (!grouped[z.region]) grouped[z.region] = [];
    grouped[z.region].push(z);
  });

  sel.innerHTML = Object.entries(grouped)
    .map(
      ([region, items]) => `
      <optgroup label="${areaLabel(region)}">
        ${items
          .map(
            (z) =>
              `<option value="${z.zone_id}" ${z.zone_id === state.selectedZoneId ? "selected" : ""}>${districtLabel(z)} — AQI ${z.us_aqi ?? "-"}</option>`
          )
          .join("")}
      </optgroup>
    `
    )
    .join("");
}

function renderAll() {
  const { meta } = state.payload;
  document.getElementById("last-updated-pill").textContent = `${t("updatedAt")} ${formatVnTime(
    meta.generated_at_utc
  )}`;
  renderQuickSelect();
  renderSpotlight();
  renderWindows();
  renderChart();
  renderZoneGrid();
  renderDqPanel();
  renderProductPanel();
}

function renderSpotlight() {
  const z = state.payload.latest.find((x) => x.zone_id === state.selectedZoneId);
  if (!z) return;

  const dot = document.getElementById("brand-status-dot");
  if (dot && z.aqi_color_hex) dot.style.background = z.aqi_color_hex;

  document.getElementById("spot-area-badge").textContent = areaLabel(z.region);
  document.getElementById("spot-title").textContent = districtLabel(z);
  document.getElementById("spot-observed").textContent = `${t("measuredAt")} ${formatVnTime(
    z.observed_at_utc
  )}`;

  const srcPill = document.getElementById("spot-source-pill");
  if (srcPill) {
    if (z.data_source_type === "GROUND_SENSOR") {
      srcPill.className = "source-pill ground";
      const dist = z.source_distance_km ?? "?";
      const distTxt =
        state.lang === "vi"
          ? `(${t("sourceAway")} ${dist} ${t("sourceDistSuffix")})`
          : `(${dist} ${t("sourceDistSuffix")})`;
      srcPill.textContent = `${t("sourceGroundPrefix")} ${z.source_station_name || "WAQI"} ${distTxt}`;
    } else {
      srcPill.className = "source-pill";
      srcPill.textContent = t("sourceSatellite");
    }
  }

  const aqiBadge = document.getElementById("spot-aqi-badge");
  aqiBadge.style.background = z.aqi_color_hex || "#059669";
  document.getElementById("spot-aqi-num").textContent = z.us_aqi ?? "--";

  const cat = z.aqi_category || "Unknown";
  const banner = document.getElementById("spot-health-banner");
  banner.style.borderLeftColor = z.aqi_color_hex || "#059669";
  document.getElementById("spot-category").textContent = categoryLabel(cat);
  document.getElementById("spot-advice").textContent =
    I18N[state.lang].advice[cat] || I18N[state.lang].advice.Unknown;

  // 3 Practical Daily Action Cards
  document.getElementById("action-mask-text").textContent =
    I18N[state.lang].maskAdvice[cat] || "--";
  document.getElementById("action-sport-text").textContent =
    I18N[state.lang].sportAdvice[cat] || "--";
  const rainTxt =
    Number(z.precipitation_mm || 0) > 0.2
      ? `${t("rainWeather")} (${z.precipitation_mm} mm)`
      : t("dryWeather");
  document.getElementById("action-weather-text").textContent = `${z.temperature_c ?? "-"}°C · ${rainTxt}`;

  // Secondary Metrics
  document.getElementById("spot-pm25").textContent = `${z.pm25 ?? "--"} µg/m³`;
  document.getElementById("spot-score").textContent = `${z.running_score ?? "--"}/100`;
  document.getElementById("spot-score-label").textContent = scoreWord(Number(z.running_score || 0));
  document.getElementById("spot-hum-wind").textContent = `${z.relative_humidity_pct ?? "-"}% · ${
    z.wind_speed_kmh ?? "-"
  } km/h`;
  const pm10El = document.getElementById("spot-pm10");
  if (pm10El) pm10El.textContent = z.pm10 ?? "--";
}

function renderWindows() {
  const listEl = document.getElementById("windows-list");
  const avoidEl = document.getElementById("avoid-window");
  const z = state.payload.latest.find((x) => x.zone_id === state.selectedZoneId);
  const latestDateStr = z ? (z.observed_at_local || "").slice(0, 10) : "";
  const windows = state.payload.running_windows_by_zone[state.selectedZoneId] || [];

  const recommended = windows.filter((w) => w.window_type === "RECOMMENDED");
  const avoid = windows.find((w) => w.window_type === "AVOID_PEAK");

  listEl.innerHTML = recommended
    .map((w, idx) => {
      const rainText =
        Number(w.precipitation_mm || 0) > 0.2 ? t("rainWeather") : t("dryWeather");
      return `
        <div class="window-row">
          <div>
            <div>
              <span class="window-rank">#${idx + 1}</span>
              <span class="window-time">${formatLocalWindow(w, latestDateStr)}</span>
            </div>
            <div class="window-meta">
              ${categoryLabel(w.aqi_category)} (PM2.5: <strong>${w.pm25}</strong>) · ${w.temperature_c}°C · ${rainText}
            </div>
          </div>
          <span class="score-pill">${scoreWord(w.running_score)}</span>
        </div>
      `;
    })
    .join("");

  if (avoid) {
    avoidEl.classList.remove("hidden");
    avoidEl.innerHTML = `<strong>⚠️ ${t("avoidPrefix")} ${formatLocalWindow(
      avoid,
      latestDateStr
    )}</strong> (PM2.5: ${avoid.pm25} · ${categoryLabel(avoid.aqi_category)}) ${t("avoidSuffix")}`;
  } else {
    avoidEl.classList.add("hidden");
  }
}

function renderChart() {
  const series = state.payload.series_by_zone[state.selectedZoneId] || [];
  const z = state.payload.latest.find((x) => x.zone_id === state.selectedZoneId);
  const latestDateStr = z ? (z.observed_at_local || "").slice(0, 10) : "";
  const metric = state.chartMetric;

  const metricName =
    metric === "pm25"
      ? t("metricPm25")
      : metric === "us_aqi"
      ? t("metricAqi")
      : t("metricScore");

  document.getElementById("chart-title").textContent = z
    ? `${districtLabel(z)} — ${metricName} (48h)`
    : metricName;

  const labels = series.map((r) => {
    const local = r.observed_at_local || "";
    const dStr = local.slice(0, 10);
    const hh = local.slice(11, 13);
    if (latestDateStr && dStr > latestDateStr) return `${hh}h ${t("tomorrowShort")}`;
    return `${hh}h`;
  });

  const observedData = series.map((r) => (!r.is_forecast ? r[metric] : null));
  const forecastData = series.map((r, i) => {
    if (r.is_forecast) return r[metric];
    const next = series[i + 1];
    return next && next.is_forecast ? r[metric] : null;
  });

  const datasets = [
    {
      label: state.lang === "vi" ? "Thực tế đã đo" : "Measured",
      data: observedData,
      borderColor: "#0284c7",
      backgroundColor: "rgba(2, 132, 199, 0.12)",
      fill: true,
      tension: 0.35,
      pointRadius: 2.5,
      borderWidth: 2.8,
    },
    {
      label: state.lang === "vi" ? "Dự báo sắp tới" : "Forecast",
      data: forecastData,
      borderColor: "#7c3aed",
      backgroundColor: "rgba(124, 58, 237, 0.06)",
      borderDash: [6, 5],
      fill: false,
      tension: 0.35,
      pointRadius: 2,
      borderWidth: 2.2,
    },
  ];

  if (metric === "pm25") {
    datasets.push({
      label: state.lang === "vi" ? "Ngưỡng an toàn WHO (15)" : "WHO Safe Limit (15)",
      data: series.map(() => 15),
      borderColor: "#059669",
      borderDash: [4, 4],
      borderWidth: 1.8,
      pointRadius: 0,
      fill: false,
    });
  }

  const cs = getComputedStyle(document.documentElement);
  const gridColor = cs.getPropertyValue("--chart-grid").trim() || "rgba(148,163,184,0.25)";
  const tickColor = cs.getPropertyValue("--chart-tick").trim() || "#475569";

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
          labels: { color: tickColor, font: { family: "Inter", size: 13, weight: 600 } },
        },
      },
      scales: {
        x: {
          ticks: { color: tickColor, maxTicksLimit: 10, font: { family: "Inter", size: 12 } },
          grid: { color: gridColor },
        },
        y: {
          beginAtZero: true,
          ticks: { color: tickColor, font: { family: "Inter", size: 12 } },
          grid: { color: gridColor },
        },
      },
    },
  });
}

function renderZoneGrid() {
  const grid = document.getElementById("zone-grid");
  const summaryEl = document.getElementById("hcmc-summary-strip");
  const allZones = state.payload.latest || [];

  const validPm = allZones.filter((z) => z.pm25 !== null && z.pm25 !== undefined);
  if (summaryEl && validPm.length > 0) {
    const sorted = [...validPm].sort((a, b) => a.pm25 - b.pm25);
    const cleanest = sorted[0];
    const highest = sorted[sorted.length - 1];
    const avgPm = (validPm.reduce((s, z) => s + Number(z.pm25), 0) / validPm.length).toFixed(1);
    summaryEl.innerHTML = `
      <span class="summary-chip">${t("cityAvgLabel")} <strong>${avgPm}</strong></span>
      <span class="summary-chip">🟢 ${t("cleanestLabel")} <strong>${districtLabel(cleanest)}</strong> (${cleanest.pm25})</span>
      <span class="summary-chip">🟠 ${t("highestLabel")} <strong>${districtLabel(highest)}</strong> (${highest.pm25})</span>
    `;
  }

  const q = state.searchQuery.trim().toLowerCase();
  const items = allZones.filter((z) => {
    const matchesRegion = state.region === "ALL" || z.region === state.region;
    if (!matchesRegion) return false;
    if (!q) return true;
    const hay = `${z.district} ${z.district_vi || ""} ${areaLabel(z.region)}`.toLowerCase();
    return hay.includes(q);
  });

  grid.innerHTML = items
    .map((z) => {
      const selectedClass = z.zone_id === state.selectedZoneId ? "selected" : "";
      return `
        <button class="zone-card ${selectedClass}" data-zone="${z.zone_id}" type="button">
          <div class="zone-card-top">
            <div>
              <span class="zone-area">${areaLabel(z.region)}</span>
              <span class="zone-district">${districtLabel(z)}</span>
            </div>
            <span class="aqi-chip" style="background:${z.aqi_color_hex}">AQI ${z.us_aqi ?? "-"}</span>
          </div>
          <div class="zone-card-bottom">
            <span>PM2.5 <span class="zone-pm">${z.pm25 ?? "-"}</span></span>
            <span>${categoryLabel(z.aqi_category)} · ${z.temperature_c ?? "-"}°C</span>
          </div>
        </button>
      `;
    })
    .join("");

  grid.querySelectorAll(".zone-card").forEach((btn) => {
    btn.addEventListener("click", () => {
      selectDistrict(btn.getAttribute("data-zone"), true);
    });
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
    const alpha = Math.min(0.6, Math.max(0.1, Number(pct) / 115));
    return `background: rgba(5, 150, 105, ${alpha.toFixed(2)}); color: var(--text);`;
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
  document.getElementById("lang-vi").addEventListener("click", () => {
    state.lang = "vi";
    applyTranslations();
  });
  document.getElementById("lang-en").addEventListener("click", () => {
    state.lang = "en";
    applyTranslations();
  });
  document.getElementById("theme-toggle").addEventListener("click", () => {
    state.theme = state.theme === "light" ? "dark" : "light";
    applyTheme();
  });

  document.getElementById("quick-district-select").addEventListener("change", (e) => {
    selectDistrict(e.target.value, false);
  });

  document.getElementById("open-tech-btn").addEventListener("click", () => {
    state.techMode = true;
    state.activeTab = "dq";
    applyTechMode();
    window.scrollTo({ top: 0, behavior: "smooth" });
  });

  document.getElementById("close-tech-btn").addEventListener("click", () => {
    state.techMode = false;
    state.activeTab = "live";
    applyTechMode();
  });

  ["live", "dq", "product"].forEach((key) => {
    document.getElementById(`tab-${key}`).addEventListener("click", () => {
      state.activeTab = key;
      applyTechMode();
    });
  });

  document.getElementById("district-search").addEventListener("input", (e) => {
    state.searchQuery = e.target.value || "";
    renderZoneGrid();
  });

  document.querySelectorAll(".filter-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".filter-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.region = btn.getAttribute("data-region");
      renderZoneGrid();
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
  applyTheme();
  applyTechMode();
  try {
    const resp = await fetch("./data/dashboard_payload.json", { cache: "no-store" });
    if (!resp.ok) {
      throw new Error(`HTTP ${resp.status}`);
    }
    state.payload = await resp.json();
    applyTranslations();
  } catch (err) {
    const banner = document.getElementById("error-banner");
    banner.classList.remove("hidden");
    banner.textContent =
      state.lang === "vi"
        ? `Không tải được dữ liệu không khí (${err.message}). Vui lòng thử tải lại trang.`
        : `Could not load air quality data (${err.message}). Please refresh.`;
  }
}

init();
