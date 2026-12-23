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
  "Unhealthy for Sensitive Groups": "Hơi bụi",
  Unhealthy: "Ô nhiễm",
  "Very Unhealthy": "Rất ô nhiễm",
  Hazardous: "Nguy hại",
  Unknown: "Đang cập nhật",
};

const I18N = {
  vi: {
    brandName: "Không Khí TP.HCM",
    brandTag: "22 Quận & Huyện",
    cityLabel: "TP. Hồ Chí Minh",
    tabLive: "Giao diện Người dùng",
    tabDq: "Data Quality & Lakehouse",
    tabProduct: "Product Analytics & CDC",
    closeTech: "Đóng góc kỹ sư",
    pm25Inline: "Bụi mịn PM2.5:",
    whoInline: "Chuẩn WHO < 15",
    scaleGood: "Tốt",
    actionMaskTitle: "Khẩu trang",
    actionSportTitle: "Thể thao & Trẻ nhỏ",
    actionWeatherTitle: "Thời tiết hiện tại",
    mapTitle: "Bản đồ 22 Quận/Huyện TP.HCM",
    mapSub: "Chạm trực tiếp vào chấm AQI trên bản đồ để xem chi tiết từng khu vực",
    legGood: "Tốt",
    legMod: "TB",
    legSens: "Kém",
    mapReset: "Toàn TP",
    windowsTitle: "Khung giờ sạch nhất 24h tới",
    windowsSub: "Ước tính từ dự báo bụi mịn, nhiệt độ và lượng mưa (05:00 – 21:00)",
    chartSub: "Nét liền: đã đo · Nét đứt: dự báo sắp tới · Vạch xanh mảnh: chuẩn an toàn WHO (15 µg/m³)",
    metricPm25: "PM2.5",
    metricAqi: "Chỉ số AQI",
    metricScore: "Thể thao",
    allDistrictsTitle: "Xếp hạng 22 Quận/Huyện TP.HCM",
    filterAll: "Tất cả (22)",
    filterCentral: "Trung tâm",
    filterEast: "Khu Đông",
    filterSouth: "Khu Nam",
    filterWest: "Khu Tây",
    filterNorth: "Khu Bắc",
    filterSuburban: "Ngoại thành",
    searchPlaceholder: "Tìm quận (vd: Quận 7, Thủ Đức, Cần Giờ)...",
    sortCleanest: "Sạch nhất",
    sortDustiest: "Bụi cao nhất",
    thDistrict: "Quận / Huyện",
    thArea: "Khu vực",
    thSource: "Nguồn đo",
    thPm25: "PM2.5 (µg/m³)",
    thTemp: "Nhiệt độ",
    thAqi: "AQI",
    srcGroundShort: "Trạm đo thật",
    srcSatShort: "Vệ tinh CAMS",
    srcGroundPrefix: "Trạm đo thực địa:",
    srcSatFull: "Vệ tinh ECMWF CAMS · chưa có trạm mặt đất trong 15 km",
    updatedAt: "Cập nhật",
    measuredAt: "Đo lúc",
    today: "hôm nay",
    tomorrow: "mai",
    dryWeather: "Khô ráo",
    rainWeather: "Có mưa",
    avoidPrefix: "Bụi cao nhất vào",
    avoidSuffix: "— Nên ưu tiên khung giờ sáng sớm nếu tập thể dục ngoài trời.",
    footerCredit: "Không Khí TP.HCM · Gộp trạm đo thực địa (WAQI) & vệ tinh châu Âu (ECMWF CAMS) · Cập nhật mỗi giờ",
    footerTechBtn: "Góc Kỹ sư / Tuyển dụng",
    installAppBtn: "Cài lên màn hình chính",
    pinnedLabel: "Đã ghim",
    nearMeBtn: "Gần tôi",
    locatingBtn: "Đang định vị...",
    pinBtn: "Ghim",
    pinnedBtn: "Đã ghim",
    shareBtn: "Chia sẻ",
    nowLabel: "Hiện tại",
    noQuarantine: "0 bản ghi lỗi trong snapshot hiện tại.",
    advice: {
      Good: "Không khí sạch và dễ chịu. Lý tưởng để chạy bộ, đạp xe hoặc cho trẻ nhỏ ra công viên.",
      Moderate: "Chất lượng không khí chấp nhận được. Sinh hoạt bình thường; người nhạy cảm nên theo dõi thêm.",
      "Unhealthy for Sensitive Groups": "Không khí hơi bụi. Trẻ nhỏ, người lớn tuổi và người dễ dị ứng nên giảm vận động mạnh ngoài trời.",
      Unhealthy: "Không khí đang ô nhiễm. Hạn chế tập thể dục cường độ cao ngoài trời và đeo khẩu trang lọc bụi.",
      "Very Unhealthy": "Ô nhiễm mức cao. Nên tập thể dục trong nhà và đóng kín cửa sổ.",
      Hazardous: "Cảnh báo nguy hại cho sức khỏe. Hạn chế tối đa việc ra ngoài.",
      Unknown: "Đang cập nhật dữ liệu không khí.",
    },
    maskAdvice: {
      Good: "Không bắt buộc khi ra ngoài",
      Moderate: "Nên đeo khi đi xe máy giờ cao điểm",
      "Unhealthy for Sensitive Groups": "Trẻ nhỏ & người nhạy cảm nên đeo khẩu trang",
      Unhealthy: "Nên đeo khẩu trang lọc bụi mịn (N95 / KF94)",
      "Very Unhealthy": "Bắt buộc đeo khẩu trang lọc bụi mịn",
      Hazardous: "Ở trong nhà; đeo N95 nếu bắt buộc ra ngoài",
      Unknown: "--",
    },
    sportAdvice: {
      Good: "Chạy bộ & công viên thoải mái",
      Moderate: "Vận động bình thường · ưu tiên sáng sớm",
      "Unhealthy for Sensitive Groups": "Tập nhẹ · tránh giờ cao điểm bụi",
      Unhealthy: "Nên chuyển sang tập trong nhà hôm nay",
      "Very Unhealthy": "Không nên tập thể dục ngoài trời",
      Hazardous: "Tránh hoàn toàn vận động ngoài trời",
      Unknown: "--",
    },
  },
  en: {
    brandName: "AeroPulse HCMC",
    brandTag: "All 22 Districts",
    cityLabel: "Ho Chi Minh City",
    tabLive: "User View",
    tabDq: "Data Quality & Lakehouse",
    tabProduct: "Product Analytics & CDC",
    closeTech: "Exit Engineering View",
    pm25Inline: "Fine dust PM2.5:",
    whoInline: "WHO limit < 15",
    scaleGood: "Good",
    actionMaskTitle: "Mask",
    actionSportTitle: "Exercise & Kids",
    actionWeatherTitle: "Current Weather",
    mapTitle: "Ho Chi Minh City 22-District Map",
    mapSub: "Click any live AQI pin on the map to inspect that district",
    legGood: "Good",
    legMod: "Mod",
    legSens: "Sens",
    mapReset: "All HCMC",
    windowsTitle: "Cleanest Outdoor Hours (Next 24h)",
    windowsSub: "Ranked by forecast dust, temperature & rain (05:00 – 21:00)",
    chartSub: "Solid: measured · Dashed: forecast · Green dotted line: WHO guideline (15 µg/m³)",
    metricPm25: "PM2.5",
    metricAqi: "US AQI",
    metricScore: "Outdoor",
    allDistrictsTitle: "All 22 HCMC Districts Ranked",
    filterAll: "All (22)",
    filterCentral: "Central",
    filterEast: "East",
    filterSouth: "South",
    filterWest: "West",
    filterNorth: "North",
    filterSuburban: "Suburban",
    searchPlaceholder: "Search district (e.g. District 7, Thu Duc)...",
    sortCleanest: "Cleanest",
    sortDustiest: "Most dusty",
    thDistrict: "District",
    thArea: "Area",
    thSource: "Source",
    thPm25: "PM2.5 (µg/m³)",
    thTemp: "Temp",
    thAqi: "AQI",
    srcGroundShort: "Ground sensor",
    srcSatShort: "CAMS Satellite",
    srcGroundPrefix: "Ground sensor:",
    srcSatFull: "ECMWF CAMS satellite · no ground station within 15 km",
    updatedAt: "Updated",
    measuredAt: "Measured",
    today: "today",
    tomorrow: "tmrw",
    dryWeather: "Dry",
    rainWeather: "Rain",
    avoidPrefix: "Peak dust around",
    avoidSuffix: "— Early morning hours are cleaner for outdoor workouts.",
    footerCredit: "AeroPulse HCMC · Ground sensors (WAQI) + ECMWF CAMS satellite · Refreshed hourly",
    footerTechBtn: "Engineering / Recruiter View",
    installAppBtn: "Install App",
    pinnedLabel: "Pinned",
    nearMeBtn: "Near me",
    locatingBtn: "Locating...",
    pinBtn: "Pin",
    pinnedBtn: "Pinned",
    shareBtn: "Share",
    nowLabel: "Now",
    noQuarantine: "0 anomalies quarantined in current snapshot.",
    advice: {
      Good: "Clean, fresh air. Ideal for running, cycling, and outdoor family activities.",
      Moderate: "Acceptable air quality. Great for most people; sensitive groups should monitor comfort.",
      "Unhealthy for Sensitive Groups": "Slightly dusty. Kids, older adults, and sensitive runners should keep workouts light.",
      Unhealthy: "Polluted air. Limit prolonged outdoor exercise and wear a PM2.5 mask when commuting.",
      "Very Unhealthy": "Heavy pollution. Exercise indoors and keep windows closed.",
      Hazardous: "Health alert: stay indoors and avoid all outdoor exertion.",
      Unknown: "Updating air quality metrics.",
    },
    maskAdvice: {
      Good: "Not required outdoors",
      Moderate: "Recommended in motorbike traffic",
      "Unhealthy for Sensitive Groups": "Recommended for kids & sensitive groups",
      Unhealthy: "Wear a PM2.5 / KF94 / N95 mask",
      "Very Unhealthy": "Strongly wear an N95 mask outdoors",
      Hazardous: "Stay indoors; N95 required if going out",
      Unknown: "--",
    },
    sportAdvice: {
      Good: "Great for running & parks",
      Moderate: "Normal workouts · prefer early morning",
      "Unhealthy for Sensitive Groups": "Keep exercise light · skip peak hours",
      Unhealthy: "Better to work out indoors today",
      "Very Unhealthy": "Avoid outdoor exercise",
      Hazardous: "Avoid all outdoor physical activity",
      Unknown: "--",
    },
  },
};

const STORAGE_KEYS = {
  district: "aeropulse_hcmc_district",
  theme: "aeropulse_hcmc_theme",
  lang: "aeropulse_hcmc_lang",
  pinned: "aeropulse_hcmc_pinned",
};

function loadPinnedZones() {
  try {
    const raw = JSON.parse(localStorage.getItem(STORAGE_KEYS.pinned) || "[]");
    return Array.isArray(raw) ? raw.filter((x) => typeof x === "string").slice(0, 5) : [];
  } catch {
    return [];
  }
}

const HCMC_CENTER = [10.772, 106.695];
const HCMC_DEFAULT_ZOOM = 11;

// Outer / large-area districts whose micro-labels are always clear even at zoom 11
const ALWAYS_VISIBLE_PIN_LABELS = new Set([
  "hcmc-thu-duc",
  "hcmc-district-7",
  "hcmc-nha-be",
  "hcmc-can-gio",
  "hcmc-cu-chi",
  "hcmc-hoc-mon",
  "hcmc-binh-chanh",
  "hcmc-district-12",
  "hcmc-go-vap",
  "hcmc-binh-tan",
]);

const urlParams = new URLSearchParams(window.location.search);
const initialTechMode = urlParams.get("view") === "tech";
const initialDistrictParam = urlParams.get("district");

const state = {
  payload: null,
  boundariesGeoJson: null,
  coordsByZone: {},
  shortLabelsByZone: {},
  pinnedZones: loadPinnedZones(),
  toastTimer: null,
  deferredInstallPrompt: null,
  lang: initialTechMode ? "en" : localStorage.getItem(STORAGE_KEYS.lang) || "vi",
  theme: localStorage.getItem(STORAGE_KEYS.theme) || "light",
  techMode: initialTechMode,
  activeTab: initialTechMode ? "dq" : "live",
  region: "ALL",
  searchQuery: "",
  sortAsc: true,
  selectedZoneId:
    initialDistrictParam || localStorage.getItem(STORAGE_KEYS.district) || "hcmc-district-1",
  chartMetric: "pm25",
  chartInstance: null,
  mapInstance: null,
  tileLayer: null,
  boundariesLayer: null,
  markersLayer: null,
};

function showToast(msg) {
  const el = document.getElementById("ux-toast");
  if (!el) return;
  el.textContent = msg;
  el.classList.remove("hidden");
  if (state.toastTimer) clearTimeout(state.toastTimer);
  state.toastTimer = setTimeout(() => el.classList.add("hidden"), 2800);
}

function haversineKm(lat1, lon1, lat2, lon2) {
  const R = 6371.0;
  const toRad = (d) => (d * Math.PI) / 180;
  const dLat = toRad(lat2 - lat1);
  const dLon = toRad(lon2 - lon1);
  const a =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(a));
}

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

function aqiTint(aqi) {
  if (aqi === null || aqi === undefined) return "transparent";
  if (aqi <= 50) return "rgba(16, 185, 129, 0.07)";
  if (aqi <= 100) return "rgba(217, 119, 6, 0.08)";
  if (aqi <= 150) return "rgba(234, 88, 12, 0.09)";
  return "rgba(220, 38, 38, 0.09)";
}

function scoreWord(score) {
  if (state.lang === "vi") {
    if (score >= 75) return "Rất sạch";
    if (score >= 55) return "Tốt";
    if (score >= 35) return "Dễ chịu";
    return "Nên tránh";
  }
  if (score >= 75) return "Cleanest";
  if (score >= 55) return "Good";
  if (score >= 35) return "Fair";
  return "Poor";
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
    return `${label} ${t("tomorrow")}`;
  }
  return `${label} ${t("today")}`;
}

function applyTheme() {
  document.documentElement.setAttribute("data-theme", state.theme);
  document.getElementById("theme-icon-moon").classList.toggle("hidden", state.theme === "dark");
  document.getElementById("theme-icon-sun").classList.toggle("hidden", state.theme === "light");
  localStorage.setItem(STORAGE_KEYS.theme, state.theme);
  updateMapTiles();
  if (state.payload) {
    renderMapBoundaries();
    renderChart();
  }
}

function updateBrandHeader() {
  const nameEl = document.getElementById("brand-name");
  const tagEl = document.getElementById("brand-tag");
  if (state.techMode && state.activeTab !== "live") {
    nameEl.textContent = "AeroPulse HCMC";
    tagEl.textContent = "Engineering Inspector";
  } else {
    nameEl.textContent = t("brandName");
    tagEl.textContent = t("brandTag");
  }
}

function applyTechMode() {
  const tabBar = document.getElementById("tech-tab-bar");
  const panels = {
    live: document.getElementById("panel-live"),
    dq: document.getElementById("panel-dq"),
    product: document.getElementById("panel-product"),
  };
  const btns = {
    live: document.getElementById("tab-live"),
    dq: document.getElementById("tab-dq"),
    product: document.getElementById("tab-product"),
  };

  if (!state.techMode) {
    tabBar.classList.add("hidden");
    panels.live.classList.remove("hidden");
    panels.dq.classList.add("hidden");
    panels.product.classList.add("hidden");
    state.activeTab = "live";
  } else {
    tabBar.classList.remove("hidden");
    Object.keys(panels).forEach((k) => {
      panels[k].classList.toggle("hidden", k !== state.activeTab);
      btns[k].classList.toggle("active", k === state.activeTab);
    });
  }
  updateBrandHeader();
  if (state.activeTab === "live") {
    setTimeout(() => {
      if (!state.mapInstance && state.payload) {
        renderMapMarkers(false);
      } else if (state.mapInstance) {
        state.mapInstance.invalidateSize();
      }
    }, 60);
  }
}

function applyTranslations() {
  document.documentElement.lang = state.lang;
  localStorage.setItem(STORAGE_KEYS.lang, state.lang);
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.getAttribute("data-i18n");
    if (I18N[state.lang][key]) el.textContent = I18N[state.lang][key];
  });
  document.getElementById("lang-vi").classList.toggle("active", state.lang === "vi");
  document.getElementById("lang-en").classList.toggle("active", state.lang === "en");
  document.getElementById("hero-city-label").textContent = t("cityLabel");
  document.getElementById("district-search").placeholder = t("searchPlaceholder");
  document.getElementById("sort-label").textContent = state.sortAsc
    ? t("sortCleanest")
    : t("sortDustiest");
  updateBrandHeader();
  if (state.payload) renderAll();
}

/* ============================================================================
   Interactive Leaflet Map: Esri Gray Canvas Base + Official 22-District GeoJSON
   ============================================================================ */
function updateMapTiles() {
  if (!state.mapInstance || typeof L === "undefined") return;
  const isDark = state.theme === "dark";
  // Base canvas only (roads, rivers, Saigon River) — we render accurate post-2021
  // 22-district GeoJSON polygons & synchronized labels ourselves instead of Esri's legacy text.
  const baseUrl = isDark
    ? "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}"
    : "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}";

  if (state.tileLayer) {
    state.mapInstance.removeLayer(state.tileLayer);
  }

  state.tileLayer = L.tileLayer(baseUrl, {
    attribution: "&copy; Esri · GADM",
    maxZoom: 15,
    minZoom: 9,
    zIndex: 1,
  }).addTo(state.mapInstance);
}

function updateZoomClass() {
  const box = document.getElementById("hcmc-leaflet-map");
  if (!box || !state.mapInstance) return;
  box.classList.toggle("map-zoomed", state.mapInstance.getZoom() >= 12);
}

function initMapIfNeeded() {
  if (state.mapInstance || typeof L === "undefined") return;
  const panelLive = document.getElementById("panel-live");
  if (panelLive && panelLive.classList.contains("hidden")) return;
  state.mapInstance = L.map("hcmc-leaflet-map", {
    center: HCMC_CENTER,
    zoom: HCMC_DEFAULT_ZOOM,
    scrollWheelZoom: false,
    zoomControl: true,
  });
  state.mapInstance.attributionControl.setPrefix(false);
  updateMapTiles();
  state.markersLayer = L.layerGroup().addTo(state.mapInstance);
  state.mapInstance.on("zoomend", updateZoomClass);
  updateZoomClass();
}

function shortSourceLabel(z) {
  if (z.data_source_type !== "GROUND_SENSOR") return t("srcSatShort");
  const n = Number(z.stations_used_count || 1);
  if (n >= 2) {
    return state.lang === "vi" ? `Gộp ${n} trạm` : `${n} sensors`;
  }
  return t("srcGroundShort");
}

function renderMapBoundaries() {
  initMapIfNeeded();
  if (!state.mapInstance || !state.boundariesGeoJson || !state.payload) return;

  if (state.boundariesLayer) {
    state.mapInstance.removeLayer(state.boundariesLayer);
  }

  const latestByZone = {};
  (state.payload.latest || []).forEach((z) => {
    latestByZone[z.zone_id] = z;
  });
  const isDark = state.theme === "dark";

  const styleForZone = (zoneId, hovered = false) => {
    const z = latestByZone[zoneId];
    const isSel = zoneId === state.selectedZoneId;
    const fill = (z && z.aqi_color_hex) || "#10b981";
    const strokeDefault = isDark ? "rgba(148, 163, 184, 0.5)" : "rgba(71, 85, 105, 0.42)";
    const strokeSelected = isDark ? "#38bdf8" : "#0284c7";
    return {
      fillColor: fill,
      fillOpacity: isSel ? 0.3 : hovered ? 0.24 : 0.13,
      color: isSel ? strokeSelected : strokeDefault,
      weight: isSel ? 2.4 : hovered ? 1.8 : 1.0,
      opacity: 1,
    };
  };

  state.boundariesLayer = L.geoJSON(state.boundariesGeoJson, {
    style: (feature) => styleForZone(feature.properties.zone_id, false),
    onEachFeature: (feature, layer) => {
      const zoneId = feature.properties.zone_id;
      const z = latestByZone[zoneId];
      if (z) {
        const srcShort = shortSourceLabel(z);
        layer.bindTooltip(
          `<strong>${districtLabel(z)}</strong><br/>AQI ${z.us_aqi ?? "-"} · PM2.5 ${z.pm25 ?? "-"} µg/m³ · ${srcShort}`,
          { sticky: true, direction: "top", offset: [0, -8] }
        );
      }
      layer.on("mouseover", () => {
        layer.setStyle(styleForZone(zoneId, true));
        if (zoneId !== state.selectedZoneId) layer.bringToFront();
      });
      layer.on("mouseout", () => {
        layer.setStyle(styleForZone(zoneId, false));
      });
      layer.on("click", () => {
        selectDistrict(zoneId, { scrollTop: false, panMap: false });
      });
    },
  }).addTo(state.mapInstance);

  // Keep selected district border cleanly on top
  state.boundariesLayer.eachLayer((layer) => {
    if (layer.feature && layer.feature.properties.zone_id === state.selectedZoneId) {
      layer.bringToFront();
    }
  });
}

function renderMapMarkers(panToSelected = false) {
  initMapIfNeeded();
  if (!state.mapInstance || !state.markersLayer) return;

  renderMapBoundaries();
  state.markersLayer.clearLayers();
  const latest = state.payload.latest || [];

  latest.forEach((z) => {
    const coord = state.coordsByZone[z.zone_id];
    if (!coord) return;
    const isSel = z.zone_id === state.selectedZoneId;
    const size = isSel ? 32 : 26;
    const shortName = state.shortLabelsByZone[z.zone_id] || districtLabel(z);
    const alwaysLabel = isSel || ALWAYS_VISIBLE_PIN_LABELS.has(z.zone_id);
    const icon = L.divIcon({
      className: "aqi-map-marker",
      html: `<div class="aqi-pin-wrap ${isSel ? "selected" : ""}">
        <div class="aqi-pin-bubble ${isSel ? "selected" : ""}" style="background:${
          z.aqi_color_hex || "#10b981"
        }">${z.us_aqi ?? "-"}</div>
        <span class="pin-label ${alwaysLabel ? "pin-label-always" : ""}">${shortName}</span>
      </div>`,
      iconSize: [size, size],
      iconAnchor: [size / 2, size / 2],
    });

    const marker = L.marker([coord.lat, coord.lon], {
      icon,
      zIndexOffset: isSel ? 600 : 120,
    });

    const srcShort = shortSourceLabel(z);
    marker.bindTooltip(
      `<strong>${districtLabel(z)}</strong><br/>AQI ${z.us_aqi ?? "-"} · PM2.5 ${z.pm25 ?? "-"} µg/m³ · ${srcShort}`,
      { direction: "top", offset: [0, -14] }
    );

    marker.on("click", () => {
      selectDistrict(z.zone_id, { scrollTop: false, panMap: false });
    });

    marker.addTo(state.markersLayer);
  });

  if (panToSelected && state.coordsByZone[state.selectedZoneId]) {
    const c = state.coordsByZone[state.selectedZoneId];
    state.mapInstance.panTo([c.lat, c.lon], { animate: true, duration: 0.4 });
  }
}

/* ============================================================================
   Core Render Functions
   ============================================================================ */
function selectDistrict(zoneId, opts = { scrollTop: false, panMap: true }) {
  state.selectedZoneId = zoneId;
  localStorage.setItem(STORAGE_KEYS.district, zoneId);
  const sel = document.getElementById("quick-district-select");
  if (sel) sel.value = zoneId;
  renderPinnedBar();
  renderHero();
  renderWindows();
  renderChart();
  renderMapMarkers(Boolean(opts.panMap));
  renderRankingTable();
  if (opts.scrollTop) {
    window.scrollTo({ top: 0, behavior: "smooth" });
  }
}

function renderPinnedBar() {
  const bar = document.getElementById("pinned-bar");
  const chipsEl = document.getElementById("pinned-chips");
  if (!bar || !chipsEl || !state.payload) return;

  const latestById = {};
  (state.payload.latest || []).forEach((z) => {
    latestById[z.zone_id] = z;
  });
  const validPinned = state.pinnedZones.filter((id) => latestById[id]);

  if (validPinned.length === 0) {
    bar.classList.add("hidden");
    chipsEl.innerHTML = "";
    return;
  }

  bar.classList.remove("hidden");
  chipsEl.innerHTML = validPinned
    .map((id) => {
      const z = latestById[id];
      const active = id === state.selectedZoneId;
      const col = z.aqi_color_hex || "#10b981";
      return `
        <button class="pinned-chip ${active ? "active" : ""}" data-zone="${id}" type="button">
          <span class="dot" style="background:${col}"></span>
          <span>${districtLabel(z)}</span>
          <span class="pinned-chip-aqi tabular-nums" style="color:${col}">${z.us_aqi ?? "-"}</span>
        </button>
      `;
    })
    .join("");

  chipsEl.querySelectorAll(".pinned-chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      selectDistrict(btn.getAttribute("data-zone"), { scrollTop: false, panMap: true });
    });
  });
}

function updatePinButtonState() {
  const btn = document.getElementById("pin-district-btn");
  const lbl = document.getElementById("pin-btn-label");
  if (!btn || !lbl) return;
  const pinned = state.pinnedZones.includes(state.selectedZoneId);
  btn.classList.toggle("is-pinned", pinned);
  lbl.textContent = pinned ? t("pinnedBtn") : t("pinBtn");
}

function togglePinCurrent() {
  const id = state.selectedZoneId;
  const z = (state.payload?.latest || []).find((x) => x.zone_id === id);
  if (!z) return;
  const idx = state.pinnedZones.indexOf(id);
  if (idx >= 0) {
    state.pinnedZones.splice(idx, 1);
    showToast(
      state.lang === "vi" ? `Đã bỏ ghim ${districtLabel(z)}` : `Unpinned ${districtLabel(z)}`
    );
  } else {
    if (state.pinnedZones.length >= 5) {
      state.pinnedZones.shift();
    }
    state.pinnedZones.push(id);
    showToast(
      state.lang === "vi"
        ? `Đã ghim ${districtLabel(z)} để chuyển nhanh 1 chạm`
        : `Pinned ${districtLabel(z)} for 1-tap switching`
    );
  }
  localStorage.setItem(STORAGE_KEYS.pinned, JSON.stringify(state.pinnedZones));
  updatePinButtonState();
  renderPinnedBar();
}

function handleLocateMe() {
  const btn = document.getElementById("locate-btn");
  if (!navigator.geolocation) {
    showToast(
      state.lang === "vi"
        ? "Trình duyệt chưa hỗ trợ định vị GPS."
        : "Geolocation is not supported by this browser."
    );
    return;
  }
  const span = btn.querySelector("span");
  btn.disabled = true;
  if (span) span.textContent = t("locatingBtn");

  navigator.geolocation.getCurrentPosition(
    (pos) => {
      btn.disabled = false;
      if (span) span.textContent = t("nearMeBtn");
      const { latitude, longitude } = pos.coords;
      let bestId = null;
      let bestDist = Infinity;
      Object.entries(state.coordsByZone).forEach(([zoneId, c]) => {
        const d = haversineKm(latitude, longitude, c.lat, c.lon);
        if (d < bestDist) {
          bestDist = d;
          bestId = zoneId;
        }
      });
      if (!bestId) return;
      const z = (state.payload?.latest || []).find((x) => x.zone_id === bestId);
      selectDistrict(bestId, { scrollTop: false, panMap: true });
      const distStr = bestDist.toFixed(1);
      if (bestDist > 45) {
        showToast(
          state.lang === "vi"
            ? `Bạn đang ở ngoài TP.HCM — hiển thị gần nhất: ${districtLabel(z)}`
            : `Outside HCMC — showing nearest district: ${districtLabel(z)}`
        );
      } else {
        showToast(
          state.lang === "vi"
            ? `Đã chọn ${districtLabel(z)} (cách ${distStr} km)`
            : `Selected ${districtLabel(z)} (${distStr} km away)`
        );
      }
    },
    () => {
      btn.disabled = false;
      if (span) span.textContent = t("nearMeBtn");
      showToast(
        state.lang === "vi"
          ? "Chưa có quyền vị trí — bạn có thể chọn quận trực tiếp trên bản đồ."
          : "Location permission declined — pick any district on the map."
      );
    },
    { enableHighAccuracy: false, timeout: 8000, maximumAge: 300000 }
  );
}

async function handleShare() {
  const z = (state.payload?.latest || []).find((x) => x.zone_id === state.selectedZoneId);
  if (!z) return;
  const windows = (state.payload?.running_windows_by_zone || {})[z.zone_id] || [];
  const bestWin = windows.find((w) => w.window_type === "RECOMMENDED");
  const latestDateStr = (z.observed_at_local || "").slice(0, 10);
  const shareUrl = `${window.location.origin}${window.location.pathname}?district=${encodeURIComponent(
    z.zone_id
  )}`;
  const rainTxt = Number(z.precipitation_mm || 0) > 0.2 ? t("rainWeather") : t("dryWeather");

  const text =
    state.lang === "vi"
      ? `${districtLabel(z)} (${formatVnTime(z.observed_at_utc)}): AQI ${z.us_aqi ?? "-"} — ${categoryLabel(
          z.aqi_category || "Unknown"
        )} · PM2.5 ${z.pm25 ?? "-"} µg/m³ · ${z.temperature_c ?? "-"}°C ${rainTxt}.${
          bestWin ? ` Giờ sạch nhất: ${formatLocalWindow(bestWin, latestDateStr)}.` : ""
        }`
      : `${districtLabel(z)} (${formatVnTime(z.observed_at_utc)}): AQI ${z.us_aqi ?? "-"} — ${
          z.aqi_category || "Unknown"
        } · PM2.5 ${z.pm25 ?? "-"} µg/m³ · ${z.temperature_c ?? "-"}°C ${rainTxt}.${
          bestWin ? ` Cleanest hour: ${formatLocalWindow(bestWin, latestDateStr)}.` : ""
        }`;

  if (navigator.share) {
    try {
      await navigator.share({
        title: `${districtLabel(z)} — ${t("brandName")}`,
        text,
        url: shareUrl,
      });
      return;
    } catch {
      // User cancelled native share or fallback to clipboard
    }
  }

  try {
    await navigator.clipboard.writeText(`${text}\n${shareUrl}`);
    showToast(
      state.lang === "vi"
        ? "Đã chép bản tin — dán ngay vào Zalo hoặc Messenger!"
        : "Copied air quality summary & link to clipboard!"
    );
  } catch {
    showToast(shareUrl);
  }
}

function renderTrendDelta(zoneId) {
  const el = document.getElementById("spot-trend-line");
  if (!el || !state.payload) return;
  const series = (state.payload.series_by_zone || {})[zoneId] || [];
  let lastObsIdx = -1;
  for (let i = 0; i < series.length; i += 1) {
    if (!series[i].is_forecast && series[i].pm25 != null) {
      lastObsIdx = i;
    }
  }
  if (lastObsIdx < 1) {
    el.classList.add("hidden");
    return;
  }
  const lookback = Math.min(2, lastObsIdx);
  const currPm = Number(series[lastObsIdx].pm25);
  const prevPm = Number(series[lastObsIdx - lookback].pm25);
  if (Number.isNaN(currPm) || Number.isNaN(prevPm)) {
    el.classList.add("hidden");
    return;
  }
  const delta = currPm - prevPm;
  el.classList.remove("hidden", "trend-down", "trend-up");

  if (delta <= -1.5) {
    el.classList.add("trend-down");
    el.textContent =
      state.lang === "vi"
        ? `↓ Bụi giảm ${Math.abs(delta).toFixed(1)} µg/m³ so với ${lookback}h trước · Đang sạch dần`
        : `↓ PM2.5 down ${Math.abs(delta).toFixed(1)} µg/m³ vs ${lookback}h ago · Clearing up`;
  } else if (delta >= 1.5) {
    el.classList.add("trend-up");
    el.textContent =
      state.lang === "vi"
        ? `↑ Bụi tăng ${delta.toFixed(1)} µg/m³ so với ${lookback}h trước · Đang tăng nhẹ`
        : `↑ PM2.5 up ${delta.toFixed(1)} µg/m³ vs ${lookback}h ago · Rising`;
  } else {
    el.textContent =
      state.lang === "vi"
        ? `→ Ổn định trong ${lookback} giờ qua`
        : `→ Steady over the past ${lookback}h`;
  }
}

function renderQuickSelect() {
  const sel = document.getElementById("quick-district-select");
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
              `<option value="${z.zone_id}" ${
                z.zone_id === state.selectedZoneId ? "selected" : ""
              }>${districtLabel(z)} (AQI ${z.us_aqi ?? "-"})</option>`
          )
          .join("")}
      </optgroup>
    `
    )
    .join("");
}

function renderHero() {
  const z = state.payload.latest.find((x) => x.zone_id === state.selectedZoneId);
  if (!z) return;

  const color = z.aqi_color_hex || "#10b981";
  document.getElementById("brand-status-dot").style.backgroundColor = color;
  document.getElementById("hero-tint").style.backgroundColor = aqiTint(z.us_aqi);

  document.getElementById("spot-area-badge").textContent = areaLabel(z.region);
  document.getElementById("spot-title").textContent = districtLabel(z);
  document.getElementById("spot-observed").textContent = `${t("measuredAt")} ${formatVnTime(
    z.observed_at_utc
  )}`;

  const aqiNum = document.getElementById("spot-aqi-num");
  aqiNum.textContent = z.us_aqi ?? "--";
  aqiNum.style.color = color;

  const cat = z.aqi_category || "Unknown";
  document.getElementById("spot-category").textContent = categoryLabel(cat);
  document.getElementById("spot-pm25").textContent = z.pm25 ?? "--";
  document.getElementById("spot-advice").textContent =
    I18N[state.lang].advice[cat] || I18N[state.lang].advice.Unknown;

  // Exact 0–250+ US EPA scale alignment (50 = 20%, 100 = 40%, 150 = 60%, 200 = 80%, 250+ = 100%)
  const pct = Math.max(1, Math.min(99, (Number(z.us_aqi || 0) / 250) * 100));
  const pointerEl = document.getElementById("aqi-pointer");
  pointerEl.style.left = `${pct}%`;
  pointerEl.style.borderColor = color;

  // Source provenance pill
  const srcPill = document.getElementById("spot-source-pill");
  const srcText = document.getElementById("spot-source-text");
  const isGround = z.data_source_type === "GROUND_SENSOR";
  srcPill.classList.toggle("ground", isGround);
  document.getElementById("source-icon-ground").classList.toggle("hidden", !isGround);
  document.getElementById("source-icon-sat").classList.toggle("hidden", isGround);

  if (isGround) {
    const stName = z.source_station_name || "WAQI";
    const dist = z.source_distance_km;
    const count = Number(z.stations_used_count || 1);
    if (count >= 2) {
      srcText.textContent =
        state.lang === "vi"
          ? `Gộp ${count} trạm quanh khu vực · gần nhất ${stName} (${dist} km)`
          : `IDW blend of ${count} nearby sensors · closest ${stName} (${dist} km)`;
    } else {
      srcText.textContent =
        state.lang === "vi"
          ? `${t("srcGroundPrefix")} ${stName} (cách ${dist} km)`
          : `${t("srcGroundPrefix")} ${stName} (${dist} km away)`;
    }
    srcPill.title = srcText.textContent;
  } else {
    srcText.textContent = t("srcSatFull");
    srcPill.title = srcText.textContent;
  }

  // 3-Column Guidance Strip
  document.getElementById("action-mask-text").textContent =
    I18N[state.lang].maskAdvice[cat] || "--";
  document.getElementById("action-sport-text").textContent =
    I18N[state.lang].sportAdvice[cat] || "--";
  const rainTxt =
    Number(z.precipitation_mm || 0) > 0.2
      ? `${t("rainWeather")} (${z.precipitation_mm} mm)`
      : t("dryWeather");
  document.getElementById("action-weather-text").textContent =
    state.lang === "vi"
      ? `${z.temperature_c ?? "-"}°C · ${rainTxt} · Độ ẩm ${z.relative_humidity_pct ?? "-"}%`
      : `${z.temperature_c ?? "-"}°C · ${rainTxt} · Humidity ${z.relative_humidity_pct ?? "-"}%`;

  updatePinButtonState();
  renderTrendDelta(z.zone_id);
}

function renderWindows() {
  const listEl = document.getElementById("windows-list");
  const avoidWrap = document.getElementById("avoid-window");
  const avoidText = document.getElementById("avoid-text");
  const z = state.payload.latest.find((x) => x.zone_id === state.selectedZoneId);
  const latestDateStr = z ? (z.observed_at_local || "").slice(0, 10) : "";
  const windows = state.payload.running_windows_by_zone[state.selectedZoneId] || [];

  const recommended = windows.filter((w) => w.window_type === "RECOMMENDED");
  const avoid = windows.find((w) => w.window_type === "AVOID_PEAK");

  listEl.innerHTML = recommended
    .map((w, idx) => {
      const rainTxt = Number(w.precipitation_mm || 0) > 0.2 ? t("rainWeather") : t("dryWeather");
      return `
        <div class="window-row">
          <div class="window-left">
            <span class="window-rank tabular-nums">${idx + 1}</span>
            <div>
              <div class="window-time tabular-nums">${formatLocalWindow(w, latestDateStr)}</div>
              <div class="window-meta tabular-nums">
                PM2.5 ${w.pm25} µg/m³ · ${w.temperature_c}°C · ${rainTxt}
              </div>
            </div>
          </div>
          <span class="window-status">${scoreWord(w.running_score)}</span>
        </div>
      `;
    })
    .join("");

  if (avoid) {
    avoidWrap.classList.remove("hidden");
    avoidText.innerHTML = `<strong>${t("avoidPrefix")} ${formatLocalWindow(
      avoid,
      latestDateStr
    )}</strong> (PM2.5 ${avoid.pm25} µg/m³) ${t("avoidSuffix")}`;
  } else {
    avoidWrap.classList.add("hidden");
  }
}

function renderChart() {
  const series = state.payload.series_by_zone[state.selectedZoneId] || [];
  const z = state.payload.latest.find((x) => x.zone_id === state.selectedZoneId);
  const latestDateStr = z ? (z.observed_at_local || "").slice(0, 10) : "";
  const metric = state.chartMetric;

  const mLabel =
    metric === "pm25" ? t("metricPm25") : metric === "us_aqi" ? t("metricAqi") : t("metricScore");
  document.getElementById("chart-title").textContent = z
    ? `${districtLabel(z)} — ${mLabel} (48h)`
    : mLabel;

  const labels = series.map((r) => {
    const local = r.observed_at_local || "";
    const dStr = local.slice(0, 10);
    const hh = local.slice(11, 13);
    return latestDateStr && dStr > latestDateStr ? `${hh}h ${t("tomorrow")}` : `${hh}h`;
  });

  const observedData = series.map((r) => (!r.is_forecast ? r[metric] : null));
  const forecastData = series.map((r, i) => {
    if (r.is_forecast) return r[metric];
    const next = series[i + 1];
    return next && next.is_forecast ? r[metric] : null;
  });

  const cs = getComputedStyle(document.documentElement);
  const gridColor = cs.getPropertyValue("--chart-grid").trim() || "rgba(148,163,184,0.22)";
  const tickColor = cs.getPropertyValue("--chart-tick").trim() || "#526071";
  const accentColor = cs.getPropertyValue("--accent").trim() || "#0284c7";

  const datasets = [
    {
      label: state.lang === "vi" ? "Đã đo" : "Measured",
      data: observedData,
      borderColor: accentColor,
      backgroundColor: "rgba(2, 132, 199, 0.1)",
      fill: true,
      tension: 0.35,
      pointRadius: 2,
      pointHoverRadius: 5,
      borderWidth: 2.5,
    },
    {
      label: state.lang === "vi" ? "Dự báo" : "Forecast",
      data: forecastData,
      borderColor: tickColor,
      borderDash: [5, 5],
      fill: false,
      tension: 0.35,
      pointRadius: 1.5,
      pointHoverRadius: 4,
      borderWidth: 2,
    },
  ];

  if (metric === "pm25") {
    datasets.push({
      label: state.lang === "vi" ? "Chuẩn WHO (15)" : "WHO Limit (15)",
      data: series.map(() => 15),
      borderColor: "#10b981",
      borderDash: [4, 4],
      borderWidth: 1.5,
      pointRadius: 0,
      fill: false,
    });
  }

  const ctx = document.getElementById("trend-chart").getContext("2d");
  if (state.chartInstance) state.chartInstance.destroy();

  let nowIdx = -1;
  for (let i = 0; i < series.length; i += 1) {
    if (!series[i].is_forecast) nowIdx = i;
  }

  const nowLabelText = t("nowLabel");
  const surfaceColor = cs.getPropertyValue("--surface").trim() || "#ffffff";
  const nowMarkerPlugin = {
    id: "nowMarker",
    afterDatasetsDraw(chart) {
      if (nowIdx < 0 || !chart.scales?.x) return;
      const x = chart.scales.x.getPixelForValue(nowIdx);
      const { top, bottom, left, right } = chart.chartArea;
      if (x < left || x > right) return;
      const c = chart.ctx;
      c.save();
      c.beginPath();
      c.setLineDash([4, 4]);
      c.strokeStyle = accentColor;
      c.globalAlpha = 0.65;
      c.lineWidth = 1.4;
      c.moveTo(x, top + 18);
      c.lineTo(x, bottom);
      c.stroke();

      c.setLineDash([]);
      c.globalAlpha = 1;
      c.font = '600 10.5px "Be Vietnam Pro", sans-serif';
      const padX = 7;
      const tw = c.measureText(nowLabelText).width;
      const bw = tw + padX * 2;
      const bh = 18;
      const bx = Math.min(Math.max(x - bw / 2, left + 2), right - bw - 2);
      const by = top;

      c.fillStyle = surfaceColor;
      c.strokeStyle = accentColor;
      c.lineWidth = 1.2;
      c.beginPath();
      if (c.roundRect) {
        c.roundRect(bx, by, bw, bh, 9);
      } else {
        c.rect(bx, by, bw, bh);
      }
      c.fill();
      c.stroke();

      c.fillStyle = accentColor;
      c.textAlign = "center";
      c.textBaseline = "middle";
      c.fillText(nowLabelText, bx + bw / 2, by + bh / 2 + 0.5);
      c.restore();
    },
  };

  state.chartInstance = new Chart(ctx, {
    type: "line",
    data: { labels, datasets },
    plugins: [nowMarkerPlugin],
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: "index", intersect: false },
      plugins: {
        legend: {
          align: "end",
          labels: {
            color: tickColor,
            boxWidth: 12,
            usePointStyle: true,
            font: { family: "Be Vietnam Pro", size: 12, weight: 500 },
          },
        },
      },
      scales: {
        x: {
          ticks: { color: tickColor, maxTicksLimit: 10, font: { family: "Be Vietnam Pro", size: 11 } },
          grid: { display: false },
        },
        y: {
          beginAtZero: true,
          ticks: { color: tickColor, font: { family: "JetBrains Mono", size: 11 } },
          grid: { color: gridColor },
          border: { display: false },
        },
      },
    },
  });
}

function renderRankingTable() {
  const all = state.payload.latest || [];
  const groundCount = all.filter((z) => z.data_source_type === "GROUND_SENSOR").length;
  const satCount = all.length - groundCount;

  const summaryEl = document.getElementById("hcmc-summary-text");
  if (summaryEl) {
    summaryEl.textContent =
      state.lang === "vi"
        ? `Tổng hợp trực tiếp ${groundCount} quận từ trạm đo thực địa và ${satCount} huyện ngoại thành từ vệ tinh ECMWF CAMS`
        : `Live fusion of ${groundCount} ground-sensor districts and ${satCount} outer-ring ECMWF CAMS satellite districts`;
  }

  const q = state.searchQuery.trim().toLowerCase();
  const rows = all.filter((z) => {
    if (state.region !== "ALL" && z.region !== state.region) return false;
    if (!q) return true;
    return `${z.district} ${z.district_vi || ""} ${areaLabel(z.region)}`.toLowerCase().includes(q);
  });

  rows.sort((a, b) => {
    const aAqi = Number(a.us_aqi ?? 999);
    const bAqi = Number(b.us_aqi ?? 999);
    const aPm = Number(a.pm25 ?? 999);
    const bPm = Number(b.pm25 ?? 999);
    return state.sortAsc ? aAqi - bAqi || aPm - bPm : bAqi - aAqi || bPm - aPm;
  });

  const maxPm = Math.max(30, ...all.map((z) => Number(z.pm25 || 0)));
  const tbody = document.getElementById("ranking-tbody");
  tbody.innerHTML = rows
    .map((z) => {
      const sel = z.zone_id === state.selectedZoneId;
      const barW = Math.max(6, Math.round((Number(z.pm25 || 0) / maxPm) * 100));
      const isGround = z.data_source_type === "GROUND_SENSOR";
      const srcDot = isGround ? "#10b981" : "#94a3b8";
      const srcTxt = shortSourceLabel(z);
      const col = z.aqi_color_hex || "#10b981";
      return `
        <tr data-zone="${z.zone_id}" class="clickable ${sel ? "row-selected" : ""}">
          <td><strong>${districtLabel(z)}</strong></td>
          <td class="hide-sm" style="color:var(--text-muted); font-size:0.82rem;">${areaLabel(z.region)}</td>
          <td>
            <span class="source-mini">
              <span class="dot" style="background:${srcDot}"></span>${srcTxt}
            </span>
          </td>
          <td>
            <div class="pm-bar-cell">
              <div class="pm-bar-track">
                <div class="pm-bar-fill" style="width:${barW}%; background:${col}"></div>
              </div>
              <span class="mono tabular-nums" style="font-size:0.8rem;">${z.pm25 ?? "-"}</span>
            </div>
          </td>
          <td class="hide-sm tabular-nums" style="color:var(--text-muted); font-size:0.82rem;">${z.temperature_c ?? "-"}°C</td>
          <td class="text-right">
            <span class="aqi-readout mono tabular-nums" style="color:${col}">
              <span class="dot" style="background:${col}"></span>${z.us_aqi ?? "-"}
            </span>
          </td>
        </tr>
      `;
    })
    .join("");

  tbody.querySelectorAll("tr").forEach((tr) => {
    tr.addEventListener("click", () => {
      selectDistrict(tr.getAttribute("data-zone"), { scrollTop: true, panMap: true });
    });
  });
}

/* ============================================================================
   Engineering Panels (Data Quality & Product Analytics / CDC)
   ============================================================================ */
function renderDqPanel() {
  const { meta, quality_sla, quarantine_breakdown } = state.payload;
  document.getElementById("kpi-pass-rate").textContent = `${meta.overall_quality_pass_rate_pct}%`;
  document.getElementById("kpi-ground-cov").textContent = `${meta.ground_sensor_districts ?? 0} / ${meta.total_zones}`;
  document.getElementById("kpi-quarantine").textContent = meta.total_quarantined_records.toLocaleString();
  document.getElementById("kpi-silver").textContent = meta.total_clean_records.toLocaleString();
  document.getElementById("kpi-scd-sub").textContent = `${meta.scd_type2_versions} SCD Type 2 versions tracked`;

  document.getElementById("sla-tbody").innerHTML = quality_sla
    .map((r) => {
      const tierCls =
        r.quality_tier === "EXCELLENT" ? "tag-ok" : r.quality_tier === "GOOD" ? "tag-warn" : "tag-bad";
      const slaCls = r.sla_status === "HEALTHY" ? "tag-ok" : "tag-warn";
      return `
        <tr>
          <td><strong>${districtLabel(r)}</strong></td>
          <td class="mono tabular-nums">${r.clean_records}</td>
          <td class="mono tabular-nums">${r.quarantined_records}</td>
          <td class="mono tabular-nums">${r.quality_pass_rate_pct}%</td>
          <td><span class="status-tag ${tierCls}">${r.quality_tier}</span></td>
          <td class="text-right"><span class="status-tag ${slaCls}">${r.sla_status}</span></td>
        </tr>
      `;
    })
    .join("");

  const qList = document.getElementById("quarantine-list");
  qList.innerHTML =
    !quarantine_breakdown || quarantine_breakdown.length === 0
      ? `<div class="info-row"><span>${t("noQuarantine")}</span></div>`
      : quarantine_breakdown
          .map(
            (q) => `
          <div class="info-row">
            <span class="mono">${q.failure_reason}</span>
            <span class="status-tag tag-warn mono">${q.record_count} rows</span>
          </div>
        `
          )
          .join("");

  document.getElementById("snapshots-list").innerHTML = (meta.iceberg_snapshots || [])
    .map(
      (s) => `
      <div class="info-row">
        <span class="mono">${s.table_name}</span>
        <span class="mono" style="color:var(--text-muted)">snap ${String(s.snapshot_id).slice(0, 10)}… · ${s.row_count}</span>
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
  const isLive = meta.data_mode === "live_postgres_cdc" || meta.data_mode === "live_sqlite_oltp";
  modeBadge.className = `status-tag mono ${isLive ? "tag-ok" : "tag-warn"}`;
  modeBadge.textContent = isLive ? `LIVE OLTP (${meta.data_mode})` : "CDC SIMULATION DATASET";

  document.getElementById("kpi-prod-users").textContent = (meta.total_users ?? 0).toLocaleString();
  document.getElementById("kpi-prod-subs").textContent = (meta.active_subscriptions ?? 0).toLocaleString();

  const subStage = funnel.find((f) => f.stage_name === "zone_subscribed");
  document.getElementById("kpi-prod-conv").textContent = subStage
    ? `${subStage.overall_conversion_pct}%`
    : "0%";

  const totalFb = precision.reduce((a, r) => a + Number(r.feedback_responses || 0), 0);
  const totalHelpful = precision.reduce((a, r) => a + Number(r.helpful_count || 0), 0);
  document.getElementById("kpi-prod-precision").textContent = `${
    totalFb > 0 ? ((100.0 * totalHelpful) / totalFb).toFixed(1) : "100.0"
  }%`;

  document.getElementById("funnel-bars").innerHTML = funnel
    .map(
      (f) => `
      <div class="funnel-row">
        <div class="funnel-meta">
          <span><strong>#${f.step_order}</strong> <code class="mono">${f.stage_name}</code></span>
          <span class="mono tabular-nums"><strong>${f.users_reached}</strong> (${f.overall_conversion_pct}%)</span>
        </div>
        <div class="funnel-track">
          <div class="funnel-fill" style="width:${Math.max(4, f.overall_conversion_pct)}%"></div>
        </div>
      </div>
    `
    )
    .join("");

  document.getElementById("precision-tbody").innerHTML = precision
    .map(
      (r) => `
      <tr>
        <td class="mono"><strong>${r.alert_type}</strong></td>
        <td class="mono tabular-nums">${r.total_deliveries}</td>
        <td class="mono tabular-nums">${r.feedback_ctr_pct}%</td>
        <td class="mono tabular-nums">${r.helpful_count} / ${r.feedback_responses}</td>
        <td class="text-right"><span class="status-tag tag-ok mono">${r.alert_precision_pct}%</span></td>
      </tr>
    `
    )
    .join("");

  const heatStyle = (pct) => {
    const alpha = Math.min(0.55, Math.max(0.09, Number(pct) / 115));
    return `background: rgba(5, 150, 105, ${alpha.toFixed(2)}); color: var(--text);`;
  };
  document.getElementById("cohort-tbody").innerHTML = cohorts
    .map(
      (c) => `
      <tr>
        <td class="mono tabular-nums">${c.cohort_date}</td>
        <td class="mono tabular-nums"><strong>${c.cohort_size}</strong></td>
        <td><span class="cohort-cell mono tabular-nums" style="${heatStyle(c.day_1_retention_pct)}">${c.day_1_retention_pct}%</span></td>
        <td><span class="cohort-cell mono tabular-nums" style="${heatStyle(c.day_3_retention_pct)}">${c.day_3_retention_pct}%</span></td>
        <td><span class="cohort-cell mono tabular-nums" style="${heatStyle(c.day_7_retention_pct)}">${c.day_7_retention_pct}%</span></td>
      </tr>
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
  renderPinnedBar();
  renderHero();
  renderWindows();
  renderChart();
  renderMapMarkers(false);
  renderRankingTable();
  renderDqPanel();
  renderProductPanel();
}

function registerPwa() {
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("./sw.js").catch(() => {});
  }
  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    state.deferredInstallPrompt = e;
    const btn = document.getElementById("install-pwa-btn");
    if (btn) btn.classList.remove("hidden");
  });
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
    selectDistrict(e.target.value, { scrollTop: false, panMap: true });
  });

  document.getElementById("locate-btn").addEventListener("click", handleLocateMe);
  document.getElementById("pin-district-btn").addEventListener("click", togglePinCurrent);
  document.getElementById("share-btn").addEventListener("click", handleShare);

  const installBtn = document.getElementById("install-pwa-btn");
  if (installBtn) {
    installBtn.addEventListener("click", async () => {
      if (!state.deferredInstallPrompt) return;
      state.deferredInstallPrompt.prompt();
      await state.deferredInstallPrompt.userChoice;
      state.deferredInstallPrompt = null;
      installBtn.classList.add("hidden");
    });
  }

  document.getElementById("map-reset-btn").addEventListener("click", () => {
    if (!state.mapInstance) return;
    if (state.boundariesLayer) {
      state.mapInstance.fitBounds(state.boundariesLayer.getBounds(), {
        padding: [16, 16],
        animate: true,
      });
    } else {
      state.mapInstance.setView(HCMC_CENTER, HCMC_DEFAULT_ZOOM, { animate: true });
    }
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
    renderRankingTable();
  });

  document.getElementById("sort-toggle").addEventListener("click", () => {
    state.sortAsc = !state.sortAsc;
    document.getElementById("sort-label").textContent = state.sortAsc
      ? t("sortCleanest")
      : t("sortDustiest");
    renderRankingTable();
  });

  document.querySelectorAll(".pill-filter").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".pill-filter").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.region = btn.getAttribute("data-region");
      renderRankingTable();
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
  registerPwa();
  applyTheme();
  applyTechMode();
  try {
    const [payloadResp, geoResp] = await Promise.all([
      fetch("./data/dashboard_payload.json", { cache: "no-store" }),
      fetch("./assets/hcmc_22_districts.geojson").catch(() => null),
    ]);
    if (!payloadResp.ok) throw new Error(`HTTP ${payloadResp.status}`);
    state.payload = await payloadResp.json();
    if (geoResp && geoResp.ok) {
      state.boundariesGeoJson = await geoResp.json();
    }

    // Build dynamic coordinate index (using verified polylabel interior centers when available)
    state.coordsByZone = {};
    state.shortLabelsByZone = {};
    (state.payload.zones || []).forEach((z) => {
      if (z.latitude != null && z.longitude != null) {
        state.coordsByZone[z.zone_id] = { lat: Number(z.latitude), lon: Number(z.longitude) };
      }
    });
    if (state.boundariesGeoJson && Array.isArray(state.boundariesGeoJson.features)) {
      state.boundariesGeoJson.features.forEach((f) => {
        const p = f.properties || {};
        if (p.zone_id && p.center_lat != null && p.center_lon != null) {
          state.coordsByZone[p.zone_id] = { lat: Number(p.center_lat), lon: Number(p.center_lon) };
        }
        if (p.zone_id && p.short_label) {
          state.shortLabelsByZone[p.zone_id] = p.short_label;
        }
      });
    }
    applyTranslations();
  } catch (err) {
    const banner = document.getElementById("error-banner");
    banner.classList.remove("hidden");
    banner.textContent =
      state.lang === "vi"
        ? `Không tải được dữ liệu không khí (${err.message}). Vui lòng tải lại trang.`
        : `Could not load air quality data (${err.message}). Please refresh.`;
  }
}

init();
