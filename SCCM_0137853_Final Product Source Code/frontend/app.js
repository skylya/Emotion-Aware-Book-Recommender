// ===============================
// Application State Variables
// ===============================
let currentDetectedEmotion = "Sadness";
let currentConfidence = 0;
let chosenStrategy = "match";
let currentViewPath = "landing";
let savedInputCache = "";

// Router mount point
const routerMount = document.getElementById('view-router-mount');


// ===============================
// LOAD VIEW SYSTEM
// ===============================
async function loadView(viewName) {
    currentViewPath = viewName;

    if (["about-placeholder", "contact-placeholder"].includes(viewName)) {
        renderPlaceholder(viewName);
        updateNavbarHighlighter(viewName);
        return;
    }

    try {
        const response = await fetch(`./views/${viewName}.html`);
        if (!response.ok) throw new Error(`View load error: ${viewName}`);

        const htmlContent = await response.text();
        routerMount.innerHTML = htmlContent;

        initializeComponentBehaviors(viewName);
        updateNavbarHighlighter(viewName);

        const injectedView = routerMount.querySelector('.view-state');
        if (injectedView) {
            setTimeout(() => injectedView.classList.add('active'), 50);
        }

        window.scrollTo(0, 0);

    } catch (err) {
        console.error(err);
        routerMount.innerHTML = `
            <div class='card-form-container text-center'>
                <h2>404 Component Fault</h2>
                <p>Could not load view.</p>
            </div>
        `;
    }
}


// ===============================
// BACKEND API CALL (RECOMMENDATION)
// ===============================
async function fetchRecommendations(payload) {
    const response = await fetch("http://127.0.0.1:5000/recommend", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(payload)
    });

    const data = await response.json();

    console.log("Backend response:", data);

    if (!response.ok) {
        throw new Error(data.error || "Backend error");
    }

    return data.results || [];
}


// ===============================
// EMOTION PREDICTION API CALL
// ===============================
async function predictEmotion(text) {
    const response = await fetch("http://127.0.0.1:5000/predict", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ text })
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Emotion prediction failed");
    }

    return data;
}


// ===============================
// COMPONENT BEHAVIOR SYSTEM
// ===============================
function initializeComponentBehaviors(view) {
    switch (view) {

        case 'landing':
            document.getElementById('btn-get-started')
                .addEventListener('click', () => loadView('input'));
            break;
        
        case 'input':
            const textInputNode = document.getElementById('user-emotion-input');
            const charCounter = document.getElementById('charCount');

            if (savedInputCache) {
                textInputNode.value = savedInputCache;
            }
            
            // Initialize counter
            charCounter.textContent = textInputNode.value.length;

            // Update counter while typing
            textInputNode.addEventListener('input', () => {
                charCounter.textContent = textInputNode.value.length;
            });

            document.getElementById('btn-analyze-emotion')
                .addEventListener('click', async () => {

                    savedInputCache = textInputNode.value.trim();
                    if (!savedInputCache) return;

                    try {
                        const result = await predictEmotion(savedInputCache);

                        currentDetectedEmotion = result.emotion;
                        currentConfidence = result.confidence;

                        loadView('result');

                    } catch (err) {
                        console.error("Emotion prediction failed:",err);
                        alert("Failed to analyze emotion. Please try again.");
                    }
                 });
            break;
    
        case 'result':
            document.getElementById('detected-emotion-display').innerText =
                currentDetectedEmotion.charAt(0).toUpperCase() +
                currentDetectedEmotion.slice(1);

            document.getElementById('btn-match-emotion')
                .addEventListener('click', () => {
                    chosenStrategy = "match";
                    loadView('recommendation');
                });

            document.getElementById('btn-uplift-emotion')
                .addEventListener('click', () => {
                    chosenStrategy = "uplift";
                    loadView('recommendation');
                });
            break;

        case 'recommendation':
            buildRecommendationsGrid();

            document.getElementById('btn-reset-emotion')
                .addEventListener('click', () => {
                    savedInputCache = "";
                    loadView('input');
                });
            break;

        case 'details':
            document.getElementById('btn-back-to-results')
                .addEventListener('click', () => loadView('recommendation'));

            document.getElementById('nav-logo-alt')
                .addEventListener('click', () => loadView('landing'));
            break;
    }
}


// ===============================
// REAL RECOMMENDATION GRID
// ===============================
async function buildRecommendationsGrid() {

    const grid = document.getElementById("recommendations-grid");
    const skeleton = document.getElementById("skeleton-loader");
    const badge = document.getElementById("strategy-display-tag");

    badge.innerText =
        chosenStrategy === "match"
            ? "Align With Match Emotion"
            : "Align With Uplift Emotion";

    badge.className =
        chosenStrategy === "match"
            ? "strategy-badge badge-match"
            : "strategy-badge badge-uplift";

    const payload = {
        query: savedInputCache,
        emotion: currentDetectedEmotion,
        mode: chosenStrategy,
        top_k: 3
    };

    skeleton.style.display = "flex";
    grid.style.display = "none";
    grid.innerHTML = "";

    try {

        const [recommendations] = await Promise.all([
            fetchRecommendations(payload),
            new Promise(resolve => setTimeout(resolve, 1000))
        ]);

        skeleton.style.display = "none";
        grid.style.display = "flex";

        grid.innerHTML = recommendations.map(book => {

            const recommendationText =
                chosenStrategy === "match"
                    ? "Emotionally Similar Recommendation"
                    : "Mood-Lifting Recommendation";

            return `
                <div class="book-card card-inner-layout">

                    <div class="book-card-info">
                        <h3 class="book-title">${book.title}</h3>

                        <p class="book-author"
                           style="color: var(--text-muted);
                                  font-size: 1.2rem;
                                  font-weight: 500;">
                            ${recommendationText}
                        </p>
                    </div>

                    <button
                        class="btn btn-sm btn-view-details"
                        data-id="${book.book_id}">
                        VIEW DETAILS
                    </button>

                </div>
            `;
        }).join("");

        grid.querySelectorAll(".btn-view-details").forEach(button => {
            button.addEventListener("click", async () => {
                const id = button.getAttribute("data-id");
                await renderDetailedTargetCard(id);
            });
        });

    } catch (err) {
        console.error(err);

        skeleton.style.display = "none";
        grid.style.display = "block";

        grid.innerHTML = `
            <p>Failed to load recommendations.</p>
        `;
    }
}

// ===============================
// DETAILS PAGE
// ===============================
async function renderDetailedTargetCard(bookId) {
    await loadView('details');

    try {
        const response = await fetch(`http://127.0.0.1:5000/book/${bookId}`);
        const item = await response.json();

        document.getElementById('detail-title').innerText = item.title;
        document.getElementById('detail-author').innerText = `by ${item.author}`;

        document.getElementById('detail-genre').innerText = 
            item.genres
                .replace(/[\[\]"]/g, "")   // remove [ ] and '
                .replace(/\s*,\s*/g, ", ") // clean spacing around commas
                .trim();

        document.getElementById('detail-description').innerText = item.description;

    } catch (err) {
        console.error(err);
    }
}

// ===============================
// PLACEHOLDERS + NAV
// ===============================
function renderPlaceholder(name) {
    const context = {
        'about-placeholder': [
            "About SereneShelf",
            "SereneShelf is an emotion-aware book recommendation system developed to support personalized reading experiences. The system analyzes user's emotional expression using a fine-tuned DistilBERT Natural Language Processing (NLP) model and recommends books through semantic similarity. Users can choose between Match Emotion, which recommends books that align with their current emotional state, or Uplift Emotion, which recommends books intended to improve their mood using a hybrid recommendation strategy."
        ],
        'contact-placeholder': [
            "Contact System Admins",
            "contact nurliyanabalqis17@gmail.com"
        ]
    }[name];

    routerMount.innerHTML = `
        <section class="view-state active" style="opacity:1;">
            <div class="card-form-container text-center">
                <h2>${context[0]}</h2>
                <p>${context[1]}</p>
            </div>
        </section>
    `;
}

function updateNavbarHighlighter(activeTarget) {
    document.querySelectorAll('.nav-item').forEach(link => {
        if (link.getAttribute('data-target') === activeTarget) {
            link.classList.add('active');
        } else {
            link.classList.remove('active');
        }
    });
}

// ===============================
// INITIAL LOAD
// ===============================
document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('nav-logo')
        .addEventListener('click', () => loadView('landing'));

    document.querySelectorAll('.nav-item').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            loadView(link.getAttribute('data-target'));
        });
    });

    loadView('landing');
});