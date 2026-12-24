const API = "/api";
const state = {
  token: sessionStorage.getItem("agrosmart_token") || "",
  user: null,
  profile: {},
  language: "en",
  cropResult: null,
  weatherResult: null,
  irrigationResult: null,
  authMode: "login",
  imagePreviewUrl: null,
  toastTimer: null
};

const translations = {
  te: {
    workspace: "పని ప్రదేశం", dashboard: "డాష్‌బోర్డ్", cropGuide: "పంట మార్గదర్శి",
    diseaseScan: "వ్యాధి పరిశీలన", weather: "వాతావరణం", fertilizer: "ఎరువులు",
    irrigation: "నీటిపారుదల", history: "నా చరిత్ర", askAssistant: "సహాయకుడిని అడగండి",
    giveFeedback: "అభిప్రాయం ఇవ్వండి", signOut: "సైన్ అవుట్", fieldReady: "పొలానికి ఉపయోగకరమైన సమాచారం",
    supportCopy: "మీ పొలానికి అనుగుణమైన ఆచరణాత్మక మార్గదర్శకం.", yourFarm: "మీ పొలం",
    farmOverview: "పొలం సమీక్ష", goodDay: "పెరుగుదలకు మంచి రోజు,", welcomeSubtitle: "మీ పొలం తాజా సమాచారం ఒకేచోట.",
    newAnalysis: "కొత్త విశ్లేషణ", farmersNetwork: "నెట్‌వర్క్‌లో రైతులు", community: "పెరుగుతున్న సమూహం",
    cropChecks: "పంట విశ్లేషణలు", yourFarmData: "మీ పొలం రికార్డులు", healthChecks: "మొక్కల ఆరోగ్య పరీక్షలు",
    healthHistory: "విశ్లేషించిన చిత్రాలు", localConditions: "స్థానిక పరిస్థితులు", weatherToday: "నేటి వాతావరణం",
    fullForecast: "పూర్తి సూచన ↗", weatherWaiting: "స్థానిక వాతావరణం కోసం మీ ప్రాంతాన్ని నమోదు చేయండి",
    weatherSource: "Open-Meteo తాజా సమాచారం", addLocation: "ప్రాంతం జోడించండి",
    smartSupport: "స్మార్ట్ సహాయం", farmAssistant: "మీ వ్యవసాయ సహాయకుడు",
    agentCopy: "ఆచరణాత్మక మార్గదర్శకం కోసం ఏజెంట్‌ను ఎంచుకోండి.", cropMatch: "పంట అనుకూలత",
    cropMatchDesc: "మీ పొలానికి సరిపోయే పంటలను కనుగొనండి", checkLeaf: "ఆకును పరిశీలించండి",
    checkLeafDesc: "మొక్క లక్షణాలను సమీక్షించండి", planWatering: "నీటిపారుదల ప్రణాళిక",
    planWateringDesc: "తేమ, వర్షపు వివరాలను ఉపయోగించండి", recentActivity: "ఇటీవలి కార్యకలాపాలు",
    latestAdvice: "తాజా సలహా", viewAll: "అన్నీ చూడండి ↗", noAdvice: "మీ మొదటి విశ్లేషణ తర్వాత సిఫార్సులు ఇక్కడ కనిపిస్తాయి.",
    agenticWorkflow: "ఏజెంటిక్ వర్క్‌ఫ్లో", bringInsights: "మీ విశ్లేషణలను కలపండి",
    decisionCopy: "పంట, వాతావరణం, నీటిపారుదల ఫలితాలను కలిపి స్పష్టమైన కార్యాచరణ ప్రణాళికను పొందండి.",
    createPlan: "వ్యవసాయ ప్రణాళిక రూపొందించండి", cropAgent: "పంట సిఫార్సు ఏజెంట్",
    findBestCrop: "మీ పొలానికి సరైన పంటను కనుగొనండి",
    cropIntro: "మీ నేల, వాతావరణ వివరాలతో AI పంట అనుకూలత మార్గదర్శకాన్ని పొందండి.",
    fieldConditions: "పొలం పరిస్థితులు",
    cropInputsHint: "సాధ్యమైనంతవరకు తాజా వివరాలను ఉపయోగించండి. ఇవి సూచనలు మాత్రమే.",
    location: "ప్రాంతం", soilType: "నేల రకం", selectSoil: "నేల రకాన్ని ఎంచుకోండి",
    soilPH: "నేల pH", temperature: "ఉష్ణోగ్రత (°C)", humidity: "తేమ (%)", rainfall: "వర్షపాతం (mm)",
    getCropGuide: "పంట మార్గదర్శకం పొందండి", yourCropGuide: "మీ పంట మార్గదర్శకం",
    waitingCrop: "పంట సూచనలు ఇక్కడ కనిపిస్తాయి", waitingCropDesc: "పంట సిఫార్సు ఏజెంట్‌ను అడగడానికి పొలం వివరాలు నమోదు చేయండి.",
    analyzingField: "మీ పొలాన్ని విశ్లేషిస్తోంది…", plantHealthAgent: "మొక్క ఆరోగ్య ఏజెంట్",
    leafCheckTitle: "మీ పంటను దగ్గరగా పరిశీలించండి",
    leafCheckIntro: "ఆకులపై కనిపించే వ్యాధి లక్షణాలను పరిశీలించడానికి స్పష్టమైన ఫోటోను అప్‌లోడ్ చేయండి.",
    uploadLeaf: "ఆకు ఫోటోను అప్‌లోడ్ చేయండి",
    uploadHint: "ప్రభావిత భాగం స్పష్టంగా కనిపించే ఫోటో వాడండి. JPG, PNG, WEBP, గరిష్ఠం 8 MB.",
    cropOptional: "పంట (ఐచ్ఛికం)", chooseImage: "చిత్రాన్ని ఎంచుకోండి లేదా ఫోటో తీయండి",
    imageTypes: "JPG, PNG లేదా WEBP · గరిష్ఠం 8 MB", analyzeImage: "చిత్రాన్ని విశ్లేషించండి",
    imageReview: "చిత్ర సమీక్ష", waitingDisease: "చిత్ర సమీక్ష ఇక్కడ కనిపిస్తుంది",
    waitingDiseaseDesc: "వ్యాధి విశ్లేషణకు Gemini vision API key అవసరం.", reviewingImage: "చిత్రాన్ని పరిశీలిస్తోంది…",
    diseaseDisclaimer: "AI చిత్ర విశ్లేషణ ప్రాథమికమైనది; తప్పు కావచ్చు. చికిత్సకు ముందు స్థానిక వ్యవసాయ అధికారిని సంప్రదించండి.",
    weatherAgent: "వాతావరణ ఏజెంట్", weatherTitle: "వ్యవసాయ నిర్ణయాల కోసం వాతావరణం",
    weatherIntro: "పని ప్రణాళికకు తాజా పరిస్థితులు, వర్షపాతం అంచనా.",
    getWeather: "స్థానిక వాతావరణం పొందండి", weatherPrompt: "ప్రస్తుత పరిస్థితుల కోసం మీ ప్రాంతాన్ని నమోదు చేయండి",
    weatherCredit: "వాతావరణ సమాచారం Open-Meteo నుండి. ముఖ్యమైన పనికి ముందు ధృవీకరించండి.",
    nutrientAgent: "పోషక సహాయ ఏజెంట్", fertilizerTitle: "జాగ్రత్తగా పోషక ప్రణాళిక రూపొందించండి",
    fertilizerIntro: "మీ వివరాల ఆధారంగా పంటకు సంబంధించిన జాగ్రత్తతో కూడిన విద్యా మార్గదర్శకం పొందండి.",
    cropAndSoil: "పంట & నేల వివరాలు", crop: "పంట", soilPHOptional: "నేల pH (ఐచ్ఛికం)",
    growthStage: "పెరుగుదల దశ", soilTestNotes: "నేల పరీక్ష వివరాలు (ఐచ్ఛికం)",
    getFertilizer: "పోషక మార్గదర్శకం పొందండి", nutrientGuidance: "పోషక మార్గదర్శకం",
    waitingFertilizer: "పోషక సూచనలు ఇక్కడ కనిపిస్తాయి", fertilizerWaitDesc: "ప్రారంభించడానికి పంట, నేల వివరాలు ఇవ్వండి.",
    working: "మార్గదర్శకం సిద్ధమవుతోంది…",
    fertilizerDisclaimer: "ఉత్పత్తి లేబుల్, స్థానిక వ్యవసాయ సలహాను అనుసరించండి. నేల పరీక్ష లేకుండా ఎరువు వేయవద్దు.",
    waterAgent: "నీటి నిర్వహణ ఏజెంట్", irrigationTitle: "పొలానికి అవసరమైనప్పుడు నీరు పెట్టండి",
    irrigationIntro: "తేమ వివరాలు, వర్ష సూచనతో తదుపరి నీటిపారుదల ప్రణాళిక చేయండి.",
    fieldReadings: "పొలం రీడింగ్‌లు", moisture: "నేల తేమ (%)",
    rainExpected: "అంచనా వర్షపాతం (mm, ఐచ్ఛికం)", planIrrigation: "నీటిపారుదల ప్రణాళిక చూడండి",
    waterPlan: "మీ నీటి ప్రణాళిక", waitingIrrigation: "నీటిపారుదల మార్గదర్శకం ఇక్కడ కనిపిస్తుంది",
    waitingIrrigationDesc: "తాజా నేల తేమ వివరాన్ని నమోదు చేయండి.",
    irrigationDisclaimer: "ఇది ప్రాథమిక మార్గదర్శకం మాత్రమే; సెన్సార్ ఆధారిత నియంత్రణ కాదు. పంట దశ, నేల పరిస్థితులు పరిశీలించండి.",
    yourRecords: "మీ పొలం రికార్డులు", historyTitle: "మీ విశ్లేషణ చరిత్ర",
    historyIntro: "మీ ఖాతాలో సేవ్ చేసిన పంట విశ్లేషణలు, సలహాలను శోధించండి.",
    allActivity: "అన్ని కార్యకలాపాలు", searchHistory: "శోధించండి", historyEmpty: "మీ సేవ్ చేసిన విశ్లేషణలు ఇక్కడ కనిపిస్తాయి.",
    farmChat: "వ్యవసాయ ప్రశ్నలు", chatTitle: "మీ వ్యవసాయ సహాయకుడిని అడగండి",
    chatIntro: "ప్రశ్న అడిగి ఆచరణాత్మక, జాగ్రత్తతో కూడిన విద్యా మార్గదర్శకం పొందండి.",
    assistantHello: "నమస్కారం! మీ పొలం గురించి ఏమి తెలుసుకోవాలనుకుంటున్నారు?",
    assistantDisclaimer: "సమాచార ప్రయోజనాల కోసం మాత్రమే. అత్యవసర సమస్యలకు స్థానిక వ్యవసాయ అధికారిని సంప్రదించండి.",
    yourVoice: "మీ అభిప్రాయం ముఖ్యం", feedbackTitle: "మాతో కలిసి మెరుగుపరచండి",
    feedbackIntro: "AgroSmart AI మీకు ఎలా ఉపయోగపడుతుందో చెప్పండి.", rating: "మీ రేటింగ్",
    feedbackMessage: "మీ అభిప్రాయం", sendFeedback: "అభిప్రాయం పంపండి",
    footerNote: "మంచి సమాచారంతో ఆలోచనాత్మక వ్యవసాయం మొదలవుతుంది.",
    about: "మా గురించి", contact: "సంప్రదించండి", farmBasics: "వ్యవసాయ ప్రాథమికాలు",
    farmingTips: "పొలం సూచనలు", tipSoil: "నేల పరీక్షలను నమోదు చేసి, కాలాల మధ్య పోల్చండి.",
    tipWater: "నీరు పెట్టే ముందు నేల తేమను పరిశీలించండి.",
    tipExpert: "కొత్త లక్షణాలపై స్థానిక వ్యవసాయ అధికారిని అడగండి.",
    season: "పంట కాలం", sevenDay: "7 రోజుల సూచన", forecastTitle: "వచ్చే వారానికి ప్రణాళిక",
    chatHistorySaved: "మీ ప్రశ్నలు, సమాధానాలు మీ ఖాతాలో భద్రపరచబడతాయి.",
    aboutTitle: "వ్యవసాయ నిర్ణయాలకు మరింత స్పష్టత.",
    aboutIntro: "రైతులు, వ్యవసాయ సమూహాల కోసం AgroSmart AI ఆచరణాత్మక డిజిటల్ సాధనాలను కలుపుతుంది.",
    aboutMission: "ప్రతి పంట కాలానికి ఉపయోగకరమైన సహాయకుడు",
    aboutCopy: "ఉపయోగకరమైన వ్యవసాయ సమాచారాన్ని సులభంగా అందించడమే మా లక్ష్యం. పంట, వాతావరణం, మొక్కల ఆరోగ్య సాధనాలు స్థానిక నిపుణులతో చర్చించడానికి తోడ్పడతాయి.",
    exploreTools: "వ్యవసాయ సాధనాలు చూడండి",
    aboutPractical: "ఆచరణకు అనుకూలంగా", aboutPracticalCopy: "స్పష్టమైన వివరాలు, చదవగల మార్గదర్శకం, పరిమితులపై నిజాయితీ.",
    aboutCareful: "జాగ్రత్తతో కూడిన సలహా", aboutCarefulCopy: "AI సూచనలు ప్రారంభం మాత్రమే; స్థానిక నిపుణుల సలహాకు ప్రత్యామ్నాయం కాదు.",
    aboutPrivate: "మీ ఖాతా గోప్యం", aboutPrivateCopy: "మీ రికార్డులు మీ ఖాతాకు మాత్రమే సంబంధించినవి.",
    contactTitle: "AgroSmart బృందంతో మాట్లాడండి",
    contactIntro: "ప్రశ్న అడగండి, సమస్య తెలియజేయండి లేదా మీ సూచనలు పంచుకోండి.",
    contactSubject: "విషయం", contactMessage: "సందేశం", sendMessage: "సందేశం పంపండి"
  }
};

const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
const escapeHTML = value => String(value ?? "").replace(/[&<>"']/g, char => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
})[char]);

async function api(path, options = {}) {
  const headers = new Headers(options.headers || {});
  if (state.token) headers.set("Authorization", `Bearer ${state.token}`);
  if (options.body && !(options.body instanceof FormData)) headers.set("Content-Type", "application/json");
  let response;
  try {
    response = await fetch(`${API}${path}`, { ...options, headers });
  } catch {
    throw new Error("Could not reach AgroSmart AI. Check that the Flask server is running.");
  }
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    if (response.status === 401 && state.token) {
      state.token = "";
      sessionStorage.removeItem("agrosmart_token");
      showAuth();
    }
    throw new Error(payload.error || `Request failed (${response.status}).`);
  }
  return payload;
}

function toast(message) {
  const element = $("#toast");
  element.textContent = message;
  element.classList.add("show");
  clearTimeout(state.toastTimer);
  state.toastTimer = setTimeout(() => element.classList.remove("show"), 3600);
}

function showAuth() {
  $("#auth-overlay").classList.remove("hidden");
  $("#auth-error").classList.add("hidden");
  document.body.classList.add("auth-open");
}

function hideAuth() {
  $("#auth-overlay").classList.add("hidden");
  document.body.classList.remove("auth-open");
}

function setAuthMode(mode) {
  state.authMode = mode;
  const registering = mode === "register";
  $("#auth-title").textContent = registering ? "Create your farmer account" : "Welcome to your farm desk";
  $("#auth-description").textContent = registering
    ? "Save your farm details and keep all your advice in one place."
    : "Sign in to see your farm insights and personalized tools.";
  $("#auth-name-wrap").classList.toggle("hidden", !registering);
  $("#auth-location-wrap").classList.toggle("hidden", !registering);
  $("#auth-name-wrap input").required = registering;
  $("#auth-submit").innerHTML = registering ? "Create account <span>→</span>" : "Sign in <span>→</span>";
  $("#auth-switch-text").textContent = registering ? "Already have an account?" : "New to AgroSmart?";
  $("#auth-switch").textContent = registering ? "Sign in" : "Create an account";
  $("#auth-form [name=password]").autocomplete = registering ? "new-password" : "current-password";
  $("#auth-error").classList.add("hidden");
}

async function startSession(payload) {
  state.token = payload.token;
  state.user = payload.user;
  sessionStorage.setItem("agrosmart_token", state.token);
  $("#profile-name").textContent = payload.user.name;
  $("#welcome-name").textContent = payload.user.name.split(/\s+/)[0];
  $("#avatar").textContent = payload.user.name.charAt(0).toUpperCase();
  hideAuth();
  try {
    const data = await api("/auth/me");
    state.profile = data.profile || {};
    state.language = state.profile.language || "en";
    applyLanguage();
    if (state.profile.location) {
      $("#weather-location").value = state.profile.location;
      $("#crop-form [name=location]").value = state.profile.location;
      loadWeather(state.profile.location, true);
    }
  } catch (error) {
    toast(error.message);
  }
  await loadDashboard();
}

function applyLanguage() {
  const language = state.language;
  document.documentElement.lang = language === "te" ? "te" : "en";
  const dictionary = translations[language] || {};
  $$("[data-i18n]").forEach(node => {
    const key = node.dataset.i18n;
    const textNode = Array.from(node.childNodes).find(child =>
      child.nodeType === Node.TEXT_NODE && child.textContent.trim()
    );
    const setText = value => {
      if (textNode) textNode.textContent = value;
      else node.textContent = value;
    };
    if (language === "en") {
      if (node.dataset.en) setText(node.dataset.en);
    } else if (dictionary[key]) {
      if (!node.dataset.en) node.dataset.en = textNode ? textNode.textContent.trim() : node.textContent;
      setText(dictionary[key]);
    }
  });
  $("#language-toggle").innerHTML = language === "en" ? "తెలుగు <span>⌄</span>" : "English <span>⌄</span>";
}

function navigate(view) {
  const target = $(`#view-${view}`);
  if (!target) return;
  $$(".view").forEach(section => section.classList.toggle("active", section === target));
  $$(".nav-link[data-view]").forEach(link => link.classList.toggle("active", link.dataset.view === view));
  $("#current-page").textContent = $(".nav-link.active span:last-child")?.textContent || "Dashboard";
  $("#sidebar").classList.remove("open");
  if (view === "history") loadHistory();
  if (view === "dashboard") loadDashboard();
  if (view === "chat") loadChatHistory();
  if (view === "weather" && state.profile.location) $("#weather-location").value = state.profile.location;
}

function setLoading(id, loading) {
  $(`#${id}-loading`)?.classList.toggle("hidden", !loading);
  $(`#${id}-result`)?.classList.toggle("hidden", loading);
}

function showResult(id, html) {
  const result = $(`#${id}-result`);
  result.innerHTML = html;
  result.classList.remove("hidden");
  $(`#${id}-loading`)?.classList.add("hidden");
}

function renderList(items) {
  if (!Array.isArray(items) || !items.length) return "<p>No items provided.</p>";
  return `<ul>${items.map(item => `<li>${escapeHTML(item)}</li>`).join("")}</ul>`;
}

function renderCrop(data) {
  const recommendations = data.recommendations || [];
  const cards = recommendations.map(item => `
    <article class="crop-option">
      <div class="crop-option-head"><h3>${escapeHTML(item.crop || "Suggested crop")}</h3>
      ${item.suitability ? `<span class="suitability">${escapeHTML(item.suitability)}</span>` : ""}</div>
      ${item.reasons?.length ? renderList(item.reasons) : ""}
      ${item.cautions?.length ? `<div class="result-alert result-danger">${escapeHTML(item.cautions.join(" "))}</div>` : ""}
    </article>`).join("");
  return `${cards || '<div class="result-alert">No crop suggestions were returned. Please try again.</div>'}
    ${data.note ? `<div class="result-alert">${escapeHTML(data.note)}</div>` : ""}
    <div class="result-alert">AI-generated guidance can be incomplete. Confirm crop suitability with local agricultural experts.</div>`;
}

function renderDisease(data) {
  const confidence = data.confidence !== null && data.confidence !== undefined && Number.isFinite(Number(data.confidence))
    ? `<div class="result-section"><h3>Model confidence (not independently validated)</h3><p>${Math.round(Number(data.confidence) * 100)}%</p></div>` : "";
  const disease = data.possible_disease
    ? `<div class="result-section"><h3>Possible match</h3><p>${escapeHTML(data.possible_disease)}</p></div>`
    : `<div class="result-alert result-danger">No disease name could be confidently identified from this image.</div>`;
  const symptoms = data.visible_symptoms?.length
    ? `<div class="result-section"><h3>Visible signs</h3>${renderList(data.visible_symptoms)}</div>` : "";
  const actions = data.preventive_measures?.length
    ? `<div class="result-section"><h3>General prevention</h3>${renderList(data.preventive_measures)}</div>` : "";
  return `${disease}${confidence}${symptoms}${actions}
    ${data.image_quality ? `<div class="result-section"><h3>Image notes</h3><p>${escapeHTML(data.image_quality)}</p></div>` : ""}
    <div class="result-alert result-danger">Preliminary AI review only — expert verification is required before treatment.</div>
    ${data.report_id ? `<button class="button button-primary report-download-result" data-report-id="${escapeHTML(data.report_id)}">Download PDF report</button>` : ""}`;
}

function renderFertilizer(data) {
  const suggestions = (data.suggestions || []).map(item => `
    <div class="result-section"><h3>${escapeHTML(item.nutrient_or_product || "Nutrient guidance")}</h3>
      <p>${escapeHTML(item.purpose || "")}</p>
      ${item.safe_use ? `<p><strong>Safe use:</strong> ${escapeHTML(item.safe_use)}</p>` : ""}
    </div>`).join("");
  return `${suggestions || '<div class="result-alert">No suggestions were returned.</div>'}
    ${data.missing_information?.length ? `<div class="result-section"><h3>Information that would help</h3>${renderList(data.missing_information)}</div>` : ""}
    <div class="result-alert result-danger">${escapeHTML(data.disclaimer || "Follow product labels and local agronomist guidance. Use soil test results for application decisions.")}</div>`;
}

function renderIrrigation(data) {
  state.irrigationResult = data;
  return `<div class="result-section"><h3>Suggested next step</h3><p>${escapeHTML(data.action)}</p></div>
    <div class="result-section"><h3>Readings used</h3><p>Soil moisture: ${escapeHTML(data.soil_moisture_percent)}% · Forecast rain: ${data.forecast_rainfall_mm == null ? "not supplied" : `${escapeHTML(data.forecast_rainfall_mm)} mm`}</p></div>
    <div class="result-alert">${escapeHTML(data.guidance)}</div>`;
}

function resultError(id, error) {
  showResult(id, `<div class="result-alert result-danger">${escapeHTML(error.message)}</div>`);
}

async function loadDashboard() {
  if (!state.token) return;
  try {
    const data = await api("/dashboard");
    $("#farmer-count").textContent = Number(data.registered_farmers || 0).toLocaleString();
    $("#crop-count").textContent = data.crop_analyses ?? 0;
    $("#disease-count").textContent = data.disease_reports ?? 0;
    if (data.name) {
      $("#profile-name").textContent = data.name;
      $("#welcome-name").textContent = data.name.split(/\s+/)[0];
      $("#avatar").textContent = data.name.charAt(0).toUpperCase();
    }
    renderRecent(data.recent_recommendations || []);
    if (!state.profile.location && data.location) state.profile.location = data.location;
  } catch (error) {
    toast(error.message);
  }
}

function renderRecent(items) {
  const list = $("#recent-list");
  if (!items.length) {
    list.innerHTML = `<div class="empty-state">${escapeHTML(translations[state.language]?.noAdvice || "Your recommendations will appear here after your first analysis.")}</div>`;
    return;
  }
  const symbols = { crop: "♧", fertilizer: "✿", irrigation: "◉", disease: "⌕", decision: "✧" };
  list.innerHTML = items.map(item => {
    const label = item.type === "crop"
      ? item.result?.recommendations?.[0]?.crop || "Crop recommendations"
      : item.type === "decision" ? item.result?.summary || "Farm plan" : `${item.type || "Farm"} guidance`;
    const date = item.created_at ? new Date(item.created_at).toLocaleDateString() : "";
    return `<div class="recent-item"><span class="recent-icon">${symbols[item.type] || "✧"}</span><div class="recent-details"><strong>${escapeHTML(label)}</strong><span>${escapeHTML(date)}</span></div><span class="recent-kind">${escapeHTML(item.type || "")}</span></div>`;
  }).join("");
}

async function loadWeather(location, quiet = false) {
  if (!location) return;
  const formButton = $("#weather-form button");
  formButton.disabled = true;
  try {
    const data = await api(`/weather?location=${encodeURIComponent(location)}`);
    state.weatherResult = data;
    renderWeather(data);
    if (!quiet) toast(`Weather updated for ${data.location}.`);
    const existing = (state.profile.location || "").toLowerCase();
    if (data.location && existing !== location.toLowerCase()) {
      state.profile.location = location;
      api("/auth/profile", {
        method: "PUT",
        body: JSON.stringify({ location, language: state.language })
      }).catch(error => toast(error.message));
    }
  } catch (error) {
    if (!quiet) toast(error.message);
    $("#weather-results").innerHTML = `<div class="result-alert result-danger">${escapeHTML(error.message)}</div>`;
  } finally {
    formButton.disabled = false;
  }
}

function renderWeather(data) {
  const temperature = data.temperature_c == null ? "—" : `${escapeHTML(data.temperature_c)}°`;
  const condition = escapeHTML(data.condition || "Current conditions");
  const rain = data.rainfall_mm == null ? "—" : `${escapeHTML(data.rainfall_mm)} mm`;
  const humidity = data.humidity_percent == null ? "—" : `${escapeHTML(data.humidity_percent)}%`;
  const forecastRainfall = data.forecast_rainfall_mm == null ? "—" : `${escapeHTML(data.forecast_rainfall_mm)} mm`;
  const probability = data.rain_probability_percent == null ? "—" : `${escapeHTML(data.rain_probability_percent)}%`;
  $("#weather-results").innerHTML = `
    <div class="weather-big"><span class="weather-sun">☀</span><div><h2>${escapeHTML(data.location)}</h2><p class="weather-location">${condition} · ${escapeHTML(data.observed_at || "")}</p></div><span class="temp">${temperature}</span></div>
    <div class="weather-cards">
      <div class="weather-stat"><span>Humidity</span><strong>${humidity}</strong></div>
      <div class="weather-stat"><span>Current rainfall</span><strong>${rain}</strong></div>
      <div class="weather-stat"><span>Rain forecast</span><strong>${forecastRainfall}</strong></div>
      <div class="weather-stat"><span>Rain probability</span><strong>${probability}</strong></div>
    </div>
    ${(data.alerts || []).map(alert => `<div class="weather-alert">⚑ ${escapeHTML(alert)}</div>`).join("")}`;
  if (data.farming_suggestions?.length) {
    $("#weather-results").insertAdjacentHTML("beforeend", `
      <div class="result-section"><h3>Farming notes</h3>${renderList(data.farming_suggestions)}</div>`);
  }
  const forecastDays = data.forecast || [];
  $("#forecast-wrap").classList.toggle("hidden", forecastDays.length === 0);
  $("#forecast-grid").innerHTML = forecastDays.map(day => `
    <article class="forecast-card">
      <span>${escapeHTML(new Date(`${day.date}T12:00:00`).toLocaleDateString(undefined, { weekday: "short" }))}</span>
      <strong>${escapeHTML(day.condition)}</strong>
      <div>${day.temperature_max_c == null ? "—" : `${escapeHTML(day.temperature_max_c)}°`} / ${day.temperature_min_c == null ? "—" : `${escapeHTML(day.temperature_min_c)}°`}</div>
      <small>${day.rainfall_mm == null ? "—" : `${escapeHTML(day.rainfall_mm)} mm rain`} · ${day.rain_probability_percent == null ? "—" : `${escapeHTML(day.rain_probability_percent)}%`}</small>
    </article>`).join("");
  $("#dashboard-weather").innerHTML = `
    <div class="weather-actual"><div><div class="weather-degree">${temperature}</div><div class="weather-location">${escapeHTML(data.location)}</div></div>
      <div><strong style="font-size:11px;color:#42583f">${condition}</strong><div class="weather-meta">
        <div><span>Humidity</span><strong>${humidity}</strong></div><div><span>Rain now</span><strong>${rain}</strong></div>
        <div><span>Rain chance</span><strong>${probability}</strong></div></div></div></div>
    ${(data.alerts || []).map(alert => `<div class="weather-alert">${escapeHTML(alert)}</div>`).join("")}`;
}

async function loadHistory() {
  if (!state.token) return;
  const query = new URLSearchParams();
  if ($("#history-type").value) query.set("type", $("#history-type").value);
  if ($("#history-search").value.trim()) query.set("q", $("#history-search").value.trim());
  $("#history-list").innerHTML = '<div class="empty-state">Loading your saved analyses…</div>';
  try {
    const data = await api(`/history?${query.toString()}`);
    if (!data.items.length) {
      $("#history-list").innerHTML = '<div class="empty-state">No matching records yet. Start an analysis and it will be saved here.</div>';
      return;
    }
    const symbols = { crop: "♧", disease: "⌕", fertilizer: "✿", irrigation: "◉", decision: "✧" };
    $("#history-list").innerHTML = data.items.map(item => {
      const label = item.label || item.result?.summary || item.result?.possible_disease || `${item.type} analysis`;
      const date = item.created_at ? new Date(item.created_at).toLocaleString() : "";
      const report = item.type === "disease" && item.id
        ? `<button class="small-outline report-download" data-report-id="${escapeHTML(item.id)}">Download report</button>` : "";
      return `<article class="history-item"><span class="recent-icon">${symbols[item.type] || "✧"}</span><div class="history-copy"><strong>${escapeHTML(label)}</strong><span>${escapeHTML(date)}</span></div><span class="history-badge">${escapeHTML(item.type)}</span>${report}</article>`;
    }).join("");
    $$(".report-download", $("#history-list")).forEach(button =>
      button.addEventListener("click", () => downloadDiseaseReport(button.dataset.reportId))
    );
  } catch (error) {
    $("#history-list").innerHTML = `<div class="result-alert result-danger">${escapeHTML(error.message)}</div>`;
  }
}

async function loadChatHistory() {
  if (!state.token) return;
  const messages = $("#chat-messages");
  messages.innerHTML = '<div class="empty-state">Loading your recent conversation…</div>';
  try {
    const data = await api("/chat/history?limit=50");
    messages.innerHTML = "";
    for (const item of data.items) {
      messages.insertAdjacentHTML("beforeend", `<div class="chat-bubble user">${escapeHTML(item.question)}</div><div class="chat-bubble assistant">${escapeHTML(item.answer)}</div>`);
    }
    if (!data.items.length) messages.innerHTML = "";
    messages.scrollTop = messages.scrollHeight;
  } catch (error) {
    messages.innerHTML = `<div class="result-alert result-danger">${escapeHTML(error.message)}</div>`;
  }
}

async function downloadDiseaseReport(reportId) {
  try {
    const headers = new Headers();
    headers.set("Authorization", `Bearer ${state.token}`);
    const response = await fetch(`${API}/disease/reports/${encodeURIComponent(reportId)}/download`, { headers });
    if (!response.ok) {
      const error = await response.json().catch(() => ({}));
      throw new Error(error.error || "Could not download the report.");
    }
    const objectUrl = URL.createObjectURL(await response.blob());
    const link = document.createElement("a");
    link.href = objectUrl;
    link.download = `agrosmart-report-${reportId}.pdf`;
    document.body.append(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(objectUrl);
  } catch (error) {
    toast(error.message);
  }
}

function formObject(form) {
  return Object.fromEntries(new FormData(form).entries());
}

$("#auth-switch").addEventListener("click", () => setAuthMode(state.authMode === "login" ? "register" : "login"));
$("#auth-form").addEventListener("submit", async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const data = formObject(form);
  const registering = state.authMode === "register";
  $("#auth-submit").disabled = true;
  $("#auth-error").classList.add("hidden");
  try {
    const result = await api(`/auth/${registering ? "register" : "login"}`, {
      method: "POST",
      body: JSON.stringify(data)
    });
    await startSession(result);
    form.reset();
  } catch (error) {
    $("#auth-error").textContent = error.message;
    $("#auth-error").classList.remove("hidden");
  } finally {
    $("#auth-submit").disabled = false;
  }
});

$$("[data-view]").forEach(button => button.addEventListener("click", event => {
  event.preventDefault();
  navigate(button.dataset.view);
}));
$$("[data-go]").forEach(button => button.addEventListener("click", () => navigate(button.dataset.go)));
$("#mobile-menu").addEventListener("click", () => $("#sidebar").classList.toggle("open"));
$(".notification-button").addEventListener("click", () => {
  const alerts = state.weatherResult?.alerts;
  toast(alerts?.length ? alerts.join(" ") : "Load your local forecast to see weather alerts.");
});
$("#logout-button").addEventListener("click", () => {
  state.token = "";
  state.user = null;
  state.profile = {};
  sessionStorage.removeItem("agrosmart_token");
  showAuth();
  setAuthMode("login");
});
$("#feedback-nav").addEventListener("click", () => navigate("feedback"));
$("#language-toggle").addEventListener("click", async () => {
  state.language = state.language === "en" ? "te" : "en";
  applyLanguage();
  if (state.token) {
    try {
      await api("/auth/profile", {
        method: "PUT",
        body: JSON.stringify({ location: state.profile.location || "", language: state.language })
      });
    } catch (error) {
      toast(error.message);
    }
  }
});
$("#profile-button").addEventListener("click", () => {
  const location = prompt("Update your farm location (town or district):", state.profile.location || "");
  if (location === null) return;
  const cleaned = location.trim();
  api("/auth/profile", {
    method: "PUT",
    body: JSON.stringify({ location: cleaned, language: state.language })
  }).then(() => {
    state.profile.location = cleaned;
    $("#weather-location").value = cleaned;
    if (cleaned) loadWeather(cleaned);
    toast("Farm profile updated.");
  }).catch(error => toast(error.message));
});

$("#crop-form").addEventListener("submit", async event => {
  event.preventDefault();
  const form = event.currentTarget;
  setLoading("crop", true);
  try {
    const data = await api("/crop/recommend", { method: "POST", body: JSON.stringify(formObject(form)) });
    state.cropResult = data;
    showResult("crop", renderCrop(data));
    toast("Crop guide ready.");
    form.location.value && (state.profile.location = form.location.value);
    loadDashboard();
  } catch (error) {
    resultError("crop", error);
  }
});

$("#leaf-image").addEventListener("change", event => {
  const file = event.target.files[0];
  $("#file-name").textContent = file?.name || "Choose an image or take a photo";
  const preview = $("#image-preview");
  if (state.imagePreviewUrl) URL.revokeObjectURL(state.imagePreviewUrl);
  state.imagePreviewUrl = file ? URL.createObjectURL(file) : null;
  preview.src = state.imagePreviewUrl || "";
  preview.classList.toggle("hidden", !file || !file.type.startsWith("image/"));
});
$("#disease-form").addEventListener("submit", async event => {
  event.preventDefault();
  const form = event.currentTarget;
  setLoading("disease", true);
  try {
    const data = await api("/disease/analyze", { method: "POST", body: new FormData(form) });
    showResult("disease", renderDisease(data));
    $(".report-download-result", $("#disease-result"))?.addEventListener("click", event =>
      downloadDiseaseReport(event.currentTarget.dataset.reportId)
    );
    toast(data.status === "possible_match" ? "Image review complete — please verify with an expert." : "Image review could not identify a confident match.");
    loadDashboard();
  } catch (error) {
    resultError("disease", error);
  }
});

$("#weather-form").addEventListener("submit", event => {
  event.preventDefault();
  loadWeather($("#weather-location").value.trim());
});

$("#fertilizer-form").addEventListener("submit", async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const data = formObject(form);
  if (!data.soil_ph) delete data.soil_ph;
  setLoading("fertilizer", true);
  try {
    const result = await api("/fertilizer/recommend", { method: "POST", body: JSON.stringify(data) });
    showResult("fertilizer", renderFertilizer(result));
    toast("Nutrient guidance ready.");
  } catch (error) {
    resultError("fertilizer", error);
  }
});

$("#irrigation-form").addEventListener("submit", async event => {
  event.preventDefault();
  const data = formObject(event.currentTarget);
  if (!data.forecast_rainfall_mm) delete data.forecast_rainfall_mm;
  try {
    const result = await api("/irrigation/recommend", { method: "POST", body: JSON.stringify(data) });
    showResult("irrigation", renderIrrigation(result));
    toast("Irrigation guidance ready.");
  } catch (error) {
    showResult("irrigation", `<div class="result-alert result-danger">${escapeHTML(error.message)}</div>`);
  }
});

$("#decision-button").addEventListener("click", async () => {
  const button = $("#decision-button");
  button.disabled = true;
  try {
    const result = await api("/decision", {
      method: "POST",
      body: JSON.stringify({
        crop_result: state.cropResult,
        weather_result: state.weatherResult,
        irrigation_result: state.irrigationResult
      })
    });
    $("#decision-result").innerHTML = `<div class="result-section"><h3>Farm action plan</h3><p>${escapeHTML(result.summary)}</p></div>
      ${result.priorities?.length ? `<div class="result-section"><h3>Priorities</h3>${renderList(result.priorities)}</div>` : ""}
      ${result.safety_notes?.length ? `<div class="result-alert result-danger">${escapeHTML(result.safety_notes.join(" "))}</div>` : ""}`;
    $("#decision-result").classList.remove("hidden");
    toast("Your combined farm plan is ready.");
  } catch (error) {
    $("#decision-result").innerHTML = `<div class="result-alert result-danger">${escapeHTML(error.message)}</div>`;
    $("#decision-result").classList.remove("hidden");
  } finally {
    button.disabled = false;
  }
});

$("#history-refresh").addEventListener("click", loadHistory);
$("#history-search").addEventListener("keydown", event => {
  if (event.key === "Enter") loadHistory();
});
$("#history-type").addEventListener("change", loadHistory);

$("#chat-form").addEventListener("submit", async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const input = form.elements.message;
  const message = input.value.trim();
  if (!message) return;
  const messages = $("#chat-messages");
  const submitButton = $('button[type="submit"]', form);
  submitButton.disabled = true;
  messages.insertAdjacentHTML("beforeend", `<div class="chat-bubble user">${escapeHTML(message)}</div>`);
  input.value = "";
  try {
    const route = await api("/agent/route", { method: "POST", body: JSON.stringify({ message }) });
    if (route.destination !== "chat") {
      messages.insertAdjacentHTML("beforeend", `<div class="chat-bubble assistant">I’ve routed this to the ${escapeHTML(route.intent)} tool. Add the field details there for tailored guidance.</div>`);
      navigate(route.destination);
      if (route.destination === "crop" || route.destination === "weather") {
        $(`#view-${route.destination} [name=location]`).value = state.profile.location || "";
      }
      return;
    }
    messages.insertAdjacentHTML("beforeend", '<div class="chat-bubble assistant" data-pending="true"><span class="spinner"></span> Thinking…</div>');
    messages.scrollTop = messages.scrollHeight;
    const result = await api("/chat", {
      method: "POST",
      body: JSON.stringify({ message, language: state.language })
    });
    $('[data-pending="true"]', messages)?.remove();
    messages.insertAdjacentHTML("beforeend", `<div class="chat-bubble assistant">${escapeHTML(result.answer)}</div>`);
  } catch (error) {
    $('[data-pending="true"]', messages)?.remove();
    messages.insertAdjacentHTML("beforeend", `<div class="chat-bubble assistant">${escapeHTML(error.message)}</div>`);
  } finally {
    submitButton.disabled = false;
    messages.scrollTop = messages.scrollHeight;
  }
});

$("#feedback-form").addEventListener("submit", async event => {
  event.preventDefault();
  const data = formObject(event.currentTarget);
  data.rating = Number(data.rating);
  try {
    await api("/feedback", { method: "POST", body: JSON.stringify(data) });
    event.currentTarget.reset();
    toast("Thanks — your feedback was saved.");
  } catch (error) {
    toast(error.message);
  }
});

$("#contact-form").addEventListener("submit", async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const errorElement = $("#contact-error");
  errorElement.classList.add("hidden");
  try {
    const result = await api("/contact", {
      method: "POST",
      body: JSON.stringify(formObject(form))
    });
    form.reset();
    toast(result.message);
  } catch (error) {
    errorElement.textContent = error.message;
    errorElement.classList.remove("hidden");
  }
});

async function initialize() {
  const requestedMode = new URLSearchParams(window.location.search).get("auth");
  setAuthMode(requestedMode === "register" ? "register" : "login");
  const requestedView = new URLSearchParams(window.location.search).get("view");
  if (requestedView && $(`#view-${requestedView}`)) navigate(requestedView);
  applyLanguage();
  if (!state.token) {
    showAuth();
    return;
  }
  try {
    const data = await api("/auth/me");
    state.user = data.user;
    state.profile = data.profile || {};
    state.language = state.profile.language || "en";
    $("#profile-name").textContent = data.user.name;
    $("#welcome-name").textContent = data.user.name.split(/\s+/)[0];
    $("#avatar").textContent = data.user.name.charAt(0).toUpperCase();
    applyLanguage();
    hideAuth();
    if (state.profile.location) {
      $("#weather-location").value = state.profile.location;
      $("#crop-form [name=location]").value = state.profile.location;
      loadWeather(state.profile.location, true);
    }
    await loadDashboard();
  } catch (error) {
    if (!state.token) {
      showAuth();
      $("#auth-error").textContent = error.message;
      $("#auth-error").classList.remove("hidden");
    } else {
      hideAuth();
      toast(error.message);
    }
  }
}

initialize();
