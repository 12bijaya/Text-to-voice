const form = document.getElementById("tts-form");
const textArea = document.getElementById("text");
const charCount = document.getElementById("char-count");
const submitBtn = document.getElementById("submit-btn");
const statusEl = document.getElementById("status");
const playerWrap = document.getElementById("player-wrap");
const player = document.getElementById("player");
const downloadLink = document.getElementById("download-link");
const voiceGroup = document.getElementById("voice-group");
const voiceInput = document.getElementById("voice");
const moodSelect = document.getElementById("mood");

let currentUrl = null;

textArea.addEventListener("input", () => {
  charCount.textContent = textArea.value.length;
  renderCountUnit();
});

voiceGroup.addEventListener("click", (e) => {
  const btn = e.target.closest(".pill");
  if (!btn) return;
  voiceGroup.querySelectorAll(".pill").forEach((p) => p.classList.remove("active"));
  btn.classList.add("active");
  voiceInput.value = btn.dataset.voice;
});

form.addEventListener("submit", async (e) => {
  e.preventDefault();

  const text = textArea.value.trim();
  if (!text) {
    setStatus("empty", true);
    return;
  }

  submitBtn.disabled = true;
  setStatus("working", false);
  playerWrap.classList.add("hidden");

  try {
    const res = await fetch("/synthesize", {
      method: "POST",
      body: new URLSearchParams({
        text,
        voice: voiceInput.value,
        mood: moodSelect.value,
      }),
    });

    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      throw new Error(data.error || `Request failed (${res.status})`);
    }

    const blob = await res.blob();
    if (currentUrl) URL.revokeObjectURL(currentUrl);
    currentUrl = URL.createObjectURL(blob);

    player.src = currentUrl;
    downloadLink.href = currentUrl;
    playerWrap.classList.remove("hidden");
    setStatus("ready", false);
    player.play().catch(() => {});
  } catch (err) {
    setStatus(err.message || "failed", true);
  } finally {
    submitBtn.disabled = false;
  }
});

function setStatus(message, isError) {
  statusMessage = message;
  renderStatus();
  statusEl.classList.toggle("error", Boolean(isError));
}

const translations = {
  en: {
    language: "Interface language", title: "Nepali Text to Speech",
    subtitle: "Generate speech offline. Type Nepali in Devanagari or Latin letters (e.g. kasto chha).",
    placeholder: "Enter Nepali text here. Long passages are automatically split into sentences.",
    characters: "characters", character: "character", voice: "Voice", mood: "Mood",
    female_natural: "Female (natural)", female: "Female (fast)", male: "Male",
    neutral: "Neutral", cute: "Cute", energetic: "Energetic", happy: "Happy", sad: "Sad", calm: "Calm", angry: "Angry",
    note: "Mood simulates emotion by adjusting speed and pitch. The natural female voice takes a little longer to generate.",
    generate: "Generate speech", download: "Download MP3",
    empty: "Please enter some text.", working: "Generating speech…", ready: "Speech is ready.",
    failed: "Request failed", network: "Could not connect to the server.",
    long: "Text exceeds the 200,000-character limit.", invalidVoice: "Unknown voice.", invalidMood: "Unknown mood.",
    encode: "Failed to encode audio.", silent: "The model produced no audible speech for this text.",
    unsupported: "The Nepali voice cannot read these characters",
    noNepali: "The Nepali voice cannot read any characters in this text.",
    noEnglish: "The English voice cannot read any characters in this text.",
  },
  "zh-Hant": {
    language: "介面語言", title: "尼泊爾語文字轉語音",
    subtitle: "離線合成尼泊爾語語音。可使用天城文或拉丁字母（例如 kasto chha）輸入。",
    placeholder: "請在這裡輸入尼泊爾語文字。系統會自動將長文分成句子。",
    characters: "字", voice: "聲音", mood: "語氣",
    female_natural: "女聲（自然）", female: "女聲（快速）", male: "男聲",
    neutral: "平常", cute: "可愛", energetic: "有活力", happy: "開心", sad: "難過", calm: "平靜", angry: "生氣",
    note: "語氣效果透過調整語速和音高來模擬情緒。自然女聲的合成時間稍長。",
    generate: "產生語音", download: "下載 MP3",
    empty: "請輸入文字。", working: "正在合成語音…", ready: "語音已產生。",
    failed: "請求失敗", network: "無法連線至伺服器。",
    long: "文字超過 200,000 字的上限。", invalidVoice: "找不到所選的聲音。", invalidMood: "找不到所選的語氣。",
    encode: "音訊編碼失敗。", silent: "模型未能為這段文字產生可聽見的語音。",
    unsupported: "尼泊爾語語音不支援以下字元",
    noNepali: "尼泊爾語語音無法朗讀這段文字中的任何字元。",
    noEnglish: "英語語音無法朗讀這段文字中的任何字元。",
  },
  "zh-Hans": {
    language: "界面语言", title: "尼泊尔语文字转语音",
    subtitle: "离线合成尼泊尔语语音。可使用天城文或拉丁字母（例如 kasto chha）输入。",
    placeholder: "请在这里输入尼泊尔语文字。系统会自动将长文分成句子。",
    characters: "字", voice: "声音", mood: "语气",
    female_natural: "女声（自然）", female: "女声（快速）", male: "男声",
    neutral: "平常", cute: "可爱", energetic: "有活力", happy: "开心", sad: "难过", calm: "平静", angry: "生气",
    note: "语气效果通过调整语速和音高来模拟情绪。自然女声的合成时间稍长。",
    generate: "生成语音", download: "下载 MP3",
    empty: "请输入文字。", working: "正在合成语音…", ready: "语音已生成。",
    failed: "请求失败", network: "无法连接到服务器。",
    long: "文字超过 200,000 字的上限。", invalidVoice: "找不到所选的声音。", invalidMood: "找不到所选的语气。",
    encode: "音频编码失败。", silent: "模型未能为这段文字生成可听到的语音。",
    unsupported: "尼泊尔语语音不支持以下字符",
    noNepali: "尼泊尔语语音无法朗读这段文字中的任何字符。",
    noEnglish: "英语语音无法朗读这段文字中的任何字符。",
  },
  ja: {
    language: "表示言語", title: "ネパール語の読み上げ",
    subtitle: "オフラインで音声を合成します。ネパール語をデーヴァナーガリー文字またはローマ字（例：kasto chha）で入力できます。",
    placeholder: "ここにネパール語の文章を入力してください。長い文章は自動的に一文ずつに分割されます。",
    characters: "文字", voice: "声", mood: "話し方",
    female_natural: "女性（自然）", female: "女性（高速）", male: "男性",
    neutral: "標準", cute: "かわいく", energetic: "元気に", happy: "嬉しそうに", sad: "悲しそうに", calm: "穏やかに", angry: "怒って",
    note: "話す速さと声の高さを変えて感情を表現します。「女性（自然）」は音声の生成に少し時間がかかります。",
    generate: "音声を生成", download: "MP3 をダウンロード",
    empty: "文章を入力してください。", working: "音声を生成しています…", ready: "音声ができました。",
    failed: "リクエストに失敗しました", network: "サーバーに接続できません。",
    long: "入力できるのは 200,000 文字までです。", invalidVoice: "選択した声が見つかりません。", invalidMood: "選択した話し方が見つかりません。",
    encode: "音声のエンコードに失敗しました。", silent: "この文章から音声を生成できませんでした。",
    unsupported: "ネパール語の音声で読み上げられない文字",
    noNepali: "ネパール語の音声で読み上げられる文字がありません。",
    noEnglish: "英語の音声で読み上げられる文字がありません。",
  },
};

const heading = document.querySelector("h1");
const subtitle = document.querySelector(".subtitle");
const [voiceLabel, moodLabel] = form.querySelectorAll(".option-group label");
const note = form.querySelector(".mood-note");
const voices = voiceGroup.querySelectorAll("[data-voice]");
const countUnit = charCount.nextSibling;

// Keep the original template and server-provided Nepali mood labels.
translations.ne = {
  language: "इन्टरफेसको भाषा", title: heading.textContent, subtitle: subtitle.textContent,
  placeholder: textArea.placeholder, characters: countUnit.textContent.trim(),
  voice: voiceLabel.textContent, mood: moodLabel.textContent, note: note.textContent,
  ...Object.fromEntries(Array.from(voices, btn => [btn.dataset.voice, btn.textContent])),
  ...Object.fromEntries(Array.from(moodSelect.options, opt => [opt.value, opt.textContent])),
  generate: "आवाज बनाउनुहोस्", download: "MP3 डाउनलोड गर्नुहोस्",
  empty: "कृपया केही पाठ लेख्नुहोस्।", working: "आवाज बनाइँदैछ...", ready: "तयार भयो।",
  failed: "अनुरोध असफल भयो", network: "सर्भरसँग जडान हुन सकेन।",
  long: "पाठ २००,००० अक्षरभन्दा लामो छ।", invalidVoice: "अज्ञात आवाज।", invalidMood: "अज्ञात मूड।",
  encode: "अडियो इन्कोड गर्न सकिएन।", silent: "यो पाठबाट सुन्न सकिने आवाज बनेन।",
  unsupported: "नेपाली आवाजले यी अक्षरहरू पढ्न सक्दैन",
  noNepali: "नेपाली आवाजले पढ्न सक्ने अक्षर छैन।", noEnglish: "अङ्ग्रेजी आवाजले पढ्न सक्ने अक्षर छैन।",
};

const language = document.createElement("select");
language.id = "language";
for (const [code, name] of Object.entries({
  en: "English", "zh-Hant": "繁體中文", "zh-Hans": "简体中文", ja: "日本語", ne: "नेपाली",
})) {
  const option = new Option(name, code);
  option.lang = code;
  language.add(option);
}
heading.before(language);

const errorKeys = new Map([
  ["Please enter some Nepali text.", "empty"],
  ["Text is empty.", "empty"],
  ["Text is too long (max " + textArea.maxLength + " characters).", "long"],
  ["Unknown voice.", "invalidVoice"],
  ["Unknown mood.", "invalidMood"],
  ["Failed to encode audio.", "encode"],
  ["The model produced empty/silent audio for this text.", "silent"],
  ["Text contains no characters supported by the English voice model.", "noEnglish"],
  ["Text contains no characters supported by the Nepali voice model.", "noNepali"],
  ["Failed to fetch", "network"], ["Load failed", "network"],
  ["NetworkError when attempting to fetch resource.", "network"],
]);

let statusMessage = "";
function renderStatus() {
  const t = translations[language.value];
  const prefix = "Text contains characters unsupported by the Nepali voice model: ";
  if (statusMessage.startsWith(prefix)) {
    statusEl.textContent = t.unsupported + ": " + statusMessage.slice(prefix.length);
  } else if (/^Request failed \(\d+\)$/.test(statusMessage)) {
    statusEl.textContent = statusMessage.replace("Request failed", t.failed);
  } else {
    const key = errorKeys.get(statusMessage) || statusMessage;
    statusEl.textContent = Object.hasOwn(t, key) ? t[key] : statusMessage;
  }
}

function renderCountUnit() {
  const t = translations[language.value];
  countUnit.textContent = " " + (textArea.value.length === 1 && t.character || t.characters);
}

function applyLanguage() {
  const t = translations[language.value];
  document.documentElement.lang = language.value;
  language.setAttribute("aria-label", t.language);
  document.title = heading.textContent = t.title;
  subtitle.textContent = t.subtitle;
  textArea.placeholder = t.placeholder;
  voiceLabel.textContent = t.voice;
  moodLabel.textContent = t.mood;
  for (const btn of voices) btn.textContent = t[btn.dataset.voice];
  for (const opt of moodSelect.options) opt.textContent = t[opt.value] || translations.ne[opt.value];
  note.textContent = t.note;
  submitBtn.textContent = "🔊 " + t.generate;
  downloadLink.textContent = t.download;
  renderCountUnit();
  renderStatus();
}

const storageKey = "nepali-tts.language";
try {
  const saved = localStorage.getItem(storageKey);
  if (Object.hasOwn(translations, saved)) language.value = saved;
} catch { /* Storage may be disabled. */ }
language.addEventListener("change", () => {
  applyLanguage();
  try { localStorage.setItem(storageKey, language.value); } catch { /* Session only. */ }
});
applyLanguage();
