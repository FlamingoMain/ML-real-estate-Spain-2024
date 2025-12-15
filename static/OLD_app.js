// =====================================================
// REGION DROPDOWN (CUSTOM, LIKE CITY)
// =====================================================

const regionSelectBox = document.getElementById("region-select");
const regionDropdown = document.getElementById("region-dropdown");
const regionFilter = document.getElementById("region-filter");
const regionOptionsBox = document.getElementById("region-options");
const regionHidden = document.getElementById("region-hidden");

// city / area refs (jau egzistuojantys)
const selectBox = document.getElementById("location-select");
const dropdown = document.getElementById("location-dropdown");
const filterInput = document.getElementById("location-filter");
const optionsBox = document.getElementById("location-options");
const hiddenLocation = document.getElementById("location-hidden");

let activeLocations = [];

// all regions
const allRegions = Object.keys(REGION_MAP).sort((a, b) =>
    a.localeCompare(b)
);

// open region dropdown
regionSelectBox.addEventListener("click", (e) => {
    e.stopPropagation();
    regionDropdown.classList.toggle("hidden");
    renderRegionOptions(allRegions);
    regionFilter.focus();
});

// filter regions
regionFilter.addEventListener("input", () => {
    const q = regionFilter.value.toLowerCase();
    renderRegionOptions(
        allRegions.filter(r => r.toLowerCase().includes(q))
    );
});

// render regions
function renderRegionOptions(list) {
    regionOptionsBox.innerHTML = "";

    if (list.length === 0) {
        const empty = document.createElement("div");
        empty.textContent = "No results";
        empty.style.opacity = "0.6";
        regionOptionsBox.appendChild(empty);
        return;
    }

    list.forEach(region => {
        const div = document.createElement("div");
        div.className = "select-option";
        div.textContent = region;

        div.onclick = () => {
            // set region
            regionSelectBox.textContent = region;
            regionHidden.value = region;
            regionDropdown.classList.add("hidden");

            // reset city
            activeLocations = REGION_MAP[region] || [];
            selectBox.textContent = "Select city / area";
            hiddenLocation.value = "";
            filterInput.value = "";
            renderCityOptions(activeLocations.slice().sort((a, b) => a.localeCompare(b)));

        };

        regionOptionsBox.appendChild(div);
    });
}

// =====================================================
// CITY / AREA DROPDOWN (DEPENDS ON REGION)
// =====================================================

selectBox.addEventListener("click", (e) => {
    e.stopPropagation();
    if (activeLocations.length === 0) return;
    dropdown.classList.toggle("hidden");
    filterInput.focus();
});

filterInput.addEventListener("input", () => {
    const q = filterInput.value.toLowerCase();
    renderCityOptions(
        activeLocations.filter(loc =>
            loc.toLowerCase().includes(q)
        ).sort((a, b) => a.localeCompare(b))
    );
});

function renderCityOptions(list) {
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
        div.className = "select-option";
        div.textContent = loc;

        div.onclick = () => {
            selectBox.textContent = loc;
            hiddenLocation.value = loc;
            dropdown.classList.add("hidden");
        };

        optionsBox.appendChild(div);
    });
}

// close dropdowns on outside click
document.addEventListener("click", () => {
    regionDropdown.classList.add("hidden");
    dropdown.classList.add("hidden");
});

// close on scroll
window.addEventListener("scroll", () => {
    regionDropdown.classList.add("hidden");
    dropdown.classList.add("hidden");
});



// =====================================================
// FEATURES INPUT (ENTER → TAGS, | SPLIT, NO SUBMIT)
// =====================================================

const featureInput = document.getElementById("feature-text");
const featureTagsBox = document.getElementById("feature-tags");
const featureHidden = document.getElementById("features-hidden");

let features = [];

// Handle Enter ONLY inside features input
featureInput.addEventListener("keydown", (e) => {
    if (e.key !== "Enter") return;

    e.preventDefault();

    const text = featureInput.value.trim();
    if (!text) return;

    const exactMatch = availableFeatures.find(
        f => f.toLowerCase() === text.toLowerCase()
    );

    if (exactMatch) {
        addFeature(exactMatch);
    } else {
        addFeature(text); // custom
    }

    featureInput.value = "";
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

// function addFeature(text) {
//     if (!features.includes(text)) {
//         features.push(text);
//     }
// }

// function removeFeature(text) {
//     features = features.filter(f => f !== text);
//     updateFeatures();
// }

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



// =====================================================
// AVAILABLE FEATURES AS CLICKABLE TAGS
// =====================================================
let availableFeatures = [...FEATURES_LIST].sort((a, b) =>
    a.localeCompare(b)
);
const FEATURES_SET = new Set(FEATURES_LIST);



const allFeaturesBox = document.getElementById("all-features");

featureInput.addEventListener("input", () => {
    const q = featureInput.value.trim().toLowerCase();

    if (!q) {
        renderAllFeatures();
        return;
    }

    const filtered = availableFeatures.filter(f =>
        f.toLowerCase().includes(q)
    );

    renderAllFeatures(filtered);
});


function addFeature(text) {
    if (!features.includes(text)) {
        features.push(text);
        availableFeatures = availableFeatures.filter(f => f !== text);
        availableFeatures.sort((a, b) => a.localeCompare(b));
        updateFeatures();
        renderAllFeatures();
    }
}

function removeFeature(text) {
    features = features.filter(f => f !== text);

    // grąžinam tik jei tai buvo originalus feature
    if (FEATURES_SET.has(text) && !availableFeatures.includes(text)) {
        availableFeatures.push(text);
        availableFeatures.sort((a, b) => a.localeCompare(b));
    }

    updateFeatures();
    renderAllFeatures();
}




function renderAllFeatures(list = availableFeatures) {
    allFeaturesBox.innerHTML = "";

    list.forEach(f => {
        const btn = document.createElement("div");
        btn.className = "feature-tag";
        btn.textContent = f;

        btn.onclick = () => {
            addFeature(f);
            featureInput.value = "";
        };

        allFeaturesBox.appendChild(btn);
    });
}


renderAllFeatures();





// =====================================================
// PROPERTY TYPE DROPDOWN (same as city/area)
// =====================================================

const typeSelect = document.getElementById("type-select");
const typeDropdown = document.getElementById("type-dropdown");
const typeFilter = document.getElementById("type-filter");
const typeOptions = document.getElementById("type-options");
const typeHidden = document.getElementById("type-hidden");

let activeTypes = TYPES_LIST || [];

typeSelect.addEventListener("click", (e) => {
    e.stopPropagation();
    typeDropdown.classList.toggle("hidden");
    renderTypeOptions(activeTypes);
    typeFilter.focus();
});

typeFilter.addEventListener("input", () => {
    const q = typeFilter.value.toLowerCase();
    renderTypeOptions(
        activeTypes.filter(t => t.toLowerCase().includes(q))
    );
});

function renderTypeOptions(list) {
    const sorted = list
        .slice()
        .sort((a, b) => a.localeCompare(b));

    typeOptions.innerHTML = "";

    if (sorted.length === 0) {
        const empty = document.createElement("div");
        empty.textContent = "No results";
        empty.style.opacity = "0.6";
        typeOptions.appendChild(empty);
        return;
    }

    sorted.forEach(t => {
        const div = document.createElement("div");
        div.className = "select-option";
        div.textContent = t;
        div.onclick = () => {
            typeSelect.textContent = t;
            typeHidden.value = t;
            typeDropdown.classList.add("hidden");
        };
        typeOptions.appendChild(div);
    });
}

// close on outside click
document.addEventListener("click", () => {
    typeDropdown.classList.add("hidden");
});
