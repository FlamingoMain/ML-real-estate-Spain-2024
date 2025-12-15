// =====================================================
// REGION → LOCATION (UNCHANGED LOGIC)
// =====================================================

const regionSelect = document.getElementById("region");
const selectBox = document.getElementById("location-select");
const dropdown = document.getElementById("location-dropdown");
const filterInput = document.getElementById("location-filter");
const optionsBox = document.getElementById("location-options");
const hiddenLocation = document.getElementById("location-hidden");

let activeLocations = [];

regionSelect.addEventListener("change", () => {
    activeLocations = REGION_MAP[regionSelect.value] || [];
    selectBox.textContent = "Select city / area";
    hiddenLocation.value = "";
    filterInput.value = "";
    renderOptions(activeLocations);
});

selectBox.addEventListener("click", (e) => {
    e.stopPropagation();
    if (activeLocations.length === 0) return;
    dropdown.classList.toggle("hidden");
    filterInput.focus();
});

filterInput.addEventListener("input", () => {
    const q = filterInput.value.toLowerCase();
    renderOptions(
        activeLocations.filter(loc => loc.toLowerCase().includes(q))
    );
});

function renderOptions(list) {
    optionsBox.innerHTML = "";

    if (list.length === 0) {
        const empty = document.createElement("div");
        empty.textContent = "No results";
        empty.style.opacity = "0.6";
        optionsBox.appendChild(empty);
        return;
    }

    list.forEach(loc => {
        const div = document.createElement("div");
        div.textContent = loc;
        div.addEventListener("click", () => {
            selectBox.textContent = loc;
            hiddenLocation.value = loc;
            dropdown.classList.add("hidden");
        });
        optionsBox.appendChild(div);
    });
}

// Close dropdown on outside click or scroll
document.addEventListener("click", () => dropdown.classList.add("hidden"));
window.addEventListener("scroll", () => dropdown.classList.add("hidden"));


// =====================================================
// FEATURES INPUT (ENTER → TAGS, | SPLIT, NO SUBMIT)
// =====================================================

const featureInput = document.getElementById("feature-text");
const featureTagsBox = document.getElementById("feature-tags");
const featureHidden = document.getElementById("features-hidden");

let features = [];

// Handle Enter ONLY inside features input
featureInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
        e.preventDefault(); // ⛔ prevent form submit

        const text = featureInput.value.trim();
        if (!text) return;

        processFeatureText(text);
        featureInput.value = "";
    }
});

// Split text by | ONLY when Enter is pressed
function processFeatureText(text) {
    const parts = text
        .split("|")
        .map(t => t.trim())
        .filter(t => t.length > 0);

    parts.forEach(addFeature);
    updateFeatures();
}

function addFeature(text) {
    if (!features.includes(text)) {
        features.push(text);
    }
}

function removeFeature(text) {
    features = features.filter(f => f !== text);
    updateFeatures();
}

function updateFeatures() {
    featureHidden.value = features.join("|");
    featureTagsBox.innerHTML = "";

    features.forEach(f => {
        const tag = document.createElement("div");
        tag.className = "feature-tag";
        tag.innerHTML = `${f} <span>×</span>`;
        tag.querySelector("span").onclick = () => removeFeature(f);
        featureTagsBox.appendChild(tag);
    });
}


// =====================================================
// IMAGE DROPZONE (UNCHANGED)
// =====================================================

const dropzone = document.getElementById("dropzone");
const imageInput = document.getElementById("images");
const preview = document.getElementById("preview");

dropzone.addEventListener("click", () => imageInput.click());

dropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropzone.classList.add("dragover");
});

dropzone.addEventListener("dragleave", () => {
    dropzone.classList.remove("dragover");
});

dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropzone.classList.remove("dragover");
    imageInput.files = e.dataTransfer.files;
    showPreviews();
});

imageInput.addEventListener("change", showPreviews);

function showPreviews() {
    preview.innerHTML = "";
    Array.from(imageInput.files).forEach(file => {
        if (!file.type.startsWith("image/")) return;
        const img = document.createElement("img");
        img.src = URL.createObjectURL(file);
        preview.appendChild(img);
    });
}


// =====================================================
// FORM SUBMIT → FETCH → SHOW RESULT (UNCHANGED)
// =====================================================

const form = document.getElementById("predict-form");
const result = document.getElementById("result");
const priceEl = document.getElementById("price");

form.addEventListener("submit", async (e) => {
    e.preventDefault();

    if (!hiddenLocation.value) {
        alert("Please select a city / area.");
        return;
    }

    result.classList.remove("hidden");
    priceEl.textContent = "Calculating…";

    try {
        const response = await fetch("/predict", {
            method: "POST",
            body: new FormData(form)
        });

        if (!response.ok) {
            throw new Error("Prediction failed");
        }

        const data = await response.json();
        priceEl.textContent = "€" + data.price.toLocaleString();
    } catch (err) {
        priceEl.textContent = "Error calculating price";
        console.error(err);
    }
});
