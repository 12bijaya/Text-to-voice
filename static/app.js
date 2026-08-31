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
    setStatus("कृपया केही पाठ लेख्नुहोस्।", true);
    return;
  }

  submitBtn.disabled = true;
  setStatus("आवाज बनाइँदैछ...", false);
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
    setStatus("तयार भयो।", false);
    player.play().catch(() => {});
  } catch (err) {
    setStatus(err.message || "केही गडबड भयो।", true);
  } finally {
    submitBtn.disabled = false;
  }
});

function setStatus(message, isError) {
  statusEl.textContent = message;
  statusEl.classList.toggle("error", Boolean(isError));
}
