let isLoading = false;

/* =========================
LOADING EFFECT
========================= */
function setLoading(state){
    document.body.classList.toggle("loading", state);
}

/* =========================
ELEMENTS
========================= */
const input = document.getElementById("searchBox");
const box = document.getElementById("suggestions");
const resultsBox = document.getElementById("results");

/* =========================
BACK FROM SNIPPET
========================= */
window.addEventListener("load", function() {
    const urlParams = new URLSearchParams(window.location.search);
    const q = urlParams.get("q");
    if (q) {
        input.value = q;
        search();
    }
});

/* =========================
SEARCH FUNCTION
========================= */
function search(){

    let query = input.value.trim();
    if(!query || isLoading) return;

    setLoading(true);
    isLoading = true;

    box.style.display = "none";
    resultsBox.innerHTML = "";

    fetch(`/search?q=${encodeURIComponent(query)}`)
    .then(res => res.json())
    .then(data => {

        setLoading(false);
        isLoading = false;

        let results = data.results || [];

        if(results.length === 0){
            resultsBox.innerHTML = "<p>No results</p>";
            return;
        }

        let html = "";

        results.forEach((item, index) => {
            const snippetUrl = `/snippet?url=${encodeURIComponent(item.url)}&q=${encodeURIComponent(query)}`;
            html += `
<div class="card">
    <a href="${item.url}" target="_blank">${item.url}</a>
    <p style="color: white;">Score: ${item.score}</p>
    <a href="${snippetUrl}">🔍 See the word "${query}"</a>
</div>
`;
        });

        resultsBox.innerHTML = html;
    })
    .catch(() => {
        setLoading(false);
        isLoading = false;
        resultsBox.innerHTML = "<p>Error loading results</p>";
    });
}

/* =========================
SUGGESTIONS
========================= */
function handleSuggestions(){

    let q = input.value.trim();

    if(!q){
        box.style.display = "none";
        resultsBox.innerHTML = "";
        return;
    }

    box.style.display = "block";

    fetch(`/suggest?q=${encodeURIComponent(q)}`)
    .then(res => res.json())
    .then(data => {

        box.innerHTML = "";

        const fragment = document.createDocumentFragment();

        data.forEach(item => {
            let div = document.createElement("div");
            div.className = "suggestion-item";
            div.textContent = item;
            div.onclick = () => selectSuggestion(item);
            fragment.appendChild(div);
        });

        box.appendChild(fragment);
    });
}

/* =========================
EVENTS
========================= */
input.addEventListener("input", handleSuggestions);
input.addEventListener("focus", handleSuggestions);

input.addEventListener("keydown", function(e){
    if(e.key === "Enter"){
        e.preventDefault();
        search();
    }
});

function selectSuggestion(text){
    input.value = text;
    box.style.display = "none";
    search();
}

document.addEventListener("click", function(e){
    if(!box.contains(e.target) && e.target !== input){
        box.style.display = "none";
    }
});

/* =========================
VOICE
========================= */
let voiceLang = 'ar-SA';

function toggleLang() {
    voiceLang = voiceLang === 'ar-SA' ? 'en-US' : 'ar-SA';
    document.getElementById("langToggle").textContent = voiceLang === 'ar-SA' ? 'ع' : 'EN';
}

function startVoiceAuto() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) return;
    const recognition = new SpeechRecognition();
    recognition.lang = voiceLang;
    recognition.onresult = function(event) {
        input.value = event.results[0][0].transcript;
        search();
    };
    recognition.start();
}

/* =========================
TYPING ANIMATION
========================= */
const phrases = [
    "Search anything...",
    "ابحث عن أي كلمة...",
];

let phraseIndex = 0;
let charIndex = 0;
let isDeleting = false;

function typeEffect() {
    const current = phrases[phraseIndex];

    if (!isDeleting) {
        input.placeholder = current.substring(0, charIndex + 1);
        charIndex++;
        if (charIndex === current.length) {
            isDeleting = true;
            setTimeout(typeEffect, 1500);
            return;
        }
    } else {
        input.placeholder = current.substring(0, charIndex - 1);
        charIndex--;
        if (charIndex === 0) {
            isDeleting = false;
            phraseIndex = (phraseIndex + 1) % phrases.length;
        }
    }

    setTimeout(typeEffect, isDeleting ? 50 : 100);
}

typeEffect();