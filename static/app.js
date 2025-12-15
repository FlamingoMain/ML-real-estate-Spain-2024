// =====================================================
// HELPERS
// =====================================================

const sortAZ = (arr) => arr.slice().sort((a, b) => a.localeCompare(b));

function renderOptions(container, list, onSelect) {
    container.innerHTML = "";

    if (!list.length) {
        const empty = document.createElement("div");
        empty.textContent = "No results";
        empty.style.opacity = "0.6";
        container.appendChild(empty);
        return;
    }

    list.forEach(item => {
        const div = document.createElement("div");
        div.className = "select-option";
        div.textContent = item;
        div.onclick = () => onSelect(item);
        container.appendChild(div);
    });
}

function setupDropdown({
    box,
    dropdown,
    filter,
    options,
    getData,
    onSelect,
    otherwise = null, // 👈 NEW
}) {
    box.addEventListener("click", (e) => {
        e.stopPropagation();
        dropdown.classList.toggle("hidden");
        renderOptions(options, sortAZ(getData()), onSelect);
        filter?.focus();
    });

    filter?.addEventListener("input", () => {
        const q = filter.value.toLowerCase();

        let filtered = getData().filter(x =>
            x.toLowerCase().includes(q)
        );

        // 👇 jei nieko nerasta – rodom otherwise
        if (filtered.length === 0 && otherwise) {
            filtered = [otherwise];
        }

        renderOptions(options, sortAZ(filtered), onSelect);
    });
}


// close all dropdowns
document.addEventListener("click", () => {
    document.querySelectorAll(".select-dropdown").forEach(d =>
        d.classList.add("hidden")
    );
});
window.addEventListener("scroll", () => {
    document.querySelectorAll(".select-dropdown").forEach(d =>
        d.classList.add("hidden")
    );
});


// =====================================================
// REGION → CITY DROPDOWNS
// =====================================================

const regionBox = document.getElementById("region-select");
const regionDropdown = document.getElementById("region-dropdown");
const regionFilter = document.getElementById("region-filter");
const regionOptions = document.getElementById("region-options");
const regionHidden = document.getElementById("region-hidden");

const cityBox = document.getElementById("location-select");
const cityDropdown = document.getElementById("location-dropdown");
const cityFilter = document.getElementById("location-filter");
const cityOptions = document.getElementById("location-options");
const cityHidden = document.getElementById("location-hidden");

const regions = sortAZ(Object.keys(REGION_MAP));
let activeCities = [];

setupDropdown({
    box: regionBox,
    dropdown: regionDropdown,
    filter: regionFilter,
    options: regionOptions,
    getData: () => regions,
    onSelect: (region) => {
        regionBox.textContent = region;
        regionHidden.value = region;
        regionDropdown.classList.add("hidden");

        activeCities = REGION_MAP[region] || [];
        cityBox.textContent = "Select city / area";
        cityHidden.value = "";
        cityFilter.value = "";
    }
});

setupDropdown({
    box: cityBox,
    dropdown: cityDropdown,
    filter: cityFilter,
    options: cityOptions,
    getData: () => activeCities,
    onSelect: (city) => {
        cityBox.textContent = city;
        cityHidden.value = city;
        cityDropdown.classList.add("hidden");
    }
});


// =====================================================
// PROPERTY TYPE DROPDOWN
// =====================================================

const typeBox = document.getElementById("type-select");
const typeDropdown = document.getElementById("type-dropdown");
const typeFilter = document.getElementById("type-filter");
const typeOptions = document.getElementById("type-options");
const typeHidden = document.getElementById("type-hidden");

const types = sortAZ(TYPES_LIST || []);

setupDropdown({
    box: typeBox,
    dropdown: typeDropdown,
    filter: typeFilter,
    options: typeOptions,
    getData: () => types,
    otherwise: "Other",
    onSelect: (t) => {
        typeBox.textContent = t;
        typeHidden.value = t;
        typeDropdown.classList.add("hidden");
    }
});



// =====================================================
// FEATURES (SEARCH + CLICK + CUSTOM)
// =====================================================

const featureInput = document.getElementById("feature-text");
const featureTagsBox = document.getElementById("feature-tags");
const featureHidden = document.getElementById("features-hidden");
const allFeaturesBox = document.getElementById("all-features");

const FEATURES_SET = new Set(FEATURES_LIST);
let availableFeatures = sortAZ([...FEATURES_LIST]);
let selectedFeatures = [];

function updateSelectedFeatures() {
    featureHidden.value = selectedFeatures.join("|");
    featureTagsBox.innerHTML = "";

    selectedFeatures.forEach(f => {
        const tag = document.createElement("div");
        tag.className = "feature-tag";
        tag.innerHTML = `${f} <span>×</span>`;
        tag.querySelector("span").onclick = () => removeFeature(f);
        featureTagsBox.appendChild(tag);
    });
}

function renderAvailableFeatures(list = availableFeatures) {
    allFeaturesBox.innerHTML = "";

    list.forEach(f => {
        const btn = document.createElement("div");
        btn.className = "feature-tag clickable";
        btn.textContent = f;
        btn.onclick = () => addFeature(f);
        allFeaturesBox.appendChild(btn);
    });
}

function addFeature(text) {
    if (selectedFeatures.includes(text)) return;

    selectedFeatures.push(text);

    if (FEATURES_SET.has(text)) {
        availableFeatures = availableFeatures.filter(f => f !== text);
    }

    updateSelectedFeatures();
    renderAvailableFeatures();
}

function removeFeature(text) {
    selectedFeatures = selectedFeatures.filter(f => f !== text);

    if (FEATURES_SET.has(text) && !availableFeatures.includes(text)) {
        availableFeatures.push(text);
        availableFeatures = sortAZ(availableFeatures);
    }

    updateSelectedFeatures();
    renderAvailableFeatures();
}

featureInput.addEventListener("input", () => {
    const q = featureInput.value.toLowerCase();
    if (!q) {
        renderAvailableFeatures();
        return;
    }

    renderAvailableFeatures(
        availableFeatures.filter(f =>
            f.toLowerCase().includes(q)
        )
    );
});

featureInput.addEventListener("keydown", (e) => {
    if (e.key !== "Enter") return;
    e.preventDefault();

    const text = featureInput.value.trim();
    if (!text) return;

    const match = availableFeatures.find(
        f => f.toLowerCase() === text.toLowerCase()
    );

    addFeature(match || text);
    featureInput.value = "";
});

renderAvailableFeatures();


// =====================================================
// IMAGE DROPZONE
// =====================================================

const dropzone = document.getElementById("dropzone");
const imageInput = document.getElementById("images");
const preview = document.getElementById("preview");

dropzone.addEventListener("click", () => imageInput.click());
dropzone.addEventListener("dragover", e => {
    e.preventDefault();
    dropzone.classList.add("dragover");
});
dropzone.addEventListener("dragleave", () =>
    dropzone.classList.remove("dragover")
);
dropzone.addEventListener("drop", e => {
    e.preventDefault();
    dropzone.classList.remove("dragover");
    imageInput.files = e.dataTransfer.files;
    showPreviews();
});
imageInput.addEventListener("change", showPreviews);

function showPreviews() {
    preview.innerHTML = "";
    [...imageInput.files].forEach(file => {
        if (!file.type.startsWith("image/")) return;
        const img = document.createElement("img");
        img.src = URL.createObjectURL(file);
        preview.appendChild(img);
    });
}


// =====================================================
// FORM SUBMIT
// =====================================================

const form = document.getElementById("predict-form");
const result = document.getElementById("result");
const priceEl = document.getElementById("price");

form.addEventListener("submit", async (e) => {
    e.preventDefault();

    if (!cityHidden.value) {
        alert("Please select a city / area.");
        return;
    }

    result.classList.remove("hidden");
    priceEl.textContent = "Calculating…";

    try {
        const res = await fetch("/predict", {
            method: "POST",
            body: new FormData(form)
        });

        if (!res.ok) throw new Error();

        const data = await res.json();
        priceEl.textContent = "€" + data.price.toLocaleString();
    } catch {
        priceEl.textContent = "Error calculating price";
    }
});
