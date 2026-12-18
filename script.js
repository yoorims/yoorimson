const fallbackData = {
  "profile": {
    "name": "Yoorim Son",
    "initials": "YS",
    "photo": "./assets/profile.png",
    "role": "M.A. Student in Economics",
    "tagline": "Development Economics and Digital Infrastructure",
    "bio": "I am an M.A. student in Economics at Sogang University, advised by Professor Hyunjoo Yang. My research interests lie in development economics and applied microeconomics, with a focus on digital infrastructure, local economic development, spatial inequality, and economic measurement using geospatial and satellite data. My current research, supervised by Hyunjoo Yang, compares municipal broadband upgrading by initial quality, baseline poverty, and regulatory priority using quarterly Ookla data from South Africa's 2021–2024 spectrum transition. Reduced low-speed disadvantage can coexist with widening absolute speed gaps. I work as a Research Assistant to Hyunjoo Yang at the Sogang Spatial Economics & AI Lab and to BooKang Seol at the London School of Economics (LSE) on MIRACLE , contributing to research using satellite imagery, geospatial data, and historical records.",
    "affiliation": "M.A. in Economics, Sogang University",
    "location": "Seoul, Korea",
    "email": "yoorim0917@gmail.com",
    "scholar": "https://scholar.google.com/"
  },
  "projects": [
    {
      "title": "Satellite-Based Crop Mapping and Yield Prediction",
      "state": "Research Assistant to Hyunjoo Yang | Sogang University",
      "period": "Sogang Spatial Economics & AI Lab | Apr 2026–Present",
      "summary": "Prepared maize and rice reference data, geospatial panels, and rice sampling frames. Built features and evaluated XGBoost models to predict rice cultivation area in an Indonesian pilot.",
      "url": "https://hy263.github.io/projects/",
      "linkLabel": "Lab website",
      "tags": [
        "remote sensing",
        "machine learning",
        "agriculture"
      ]
    },
    {
      "title": "North Korean Industrial Production and Economic Activity",
      "state": "Research Assistant to Hyunjoo Yang | Sogang University",
      "period": "Bank of Korea collaboration",
      "summary": "Built pilot geospatial panels and satellite-based indicators for a Bank of Korea collaboration on North Korean manufacturing activity. Evaluated measurement models and checked sensor coverage and sample sensitivity.",
      "tags": [
        "economic measurement",
        "satellite data"
      ]
    },
    {
      "title": "Project MIRACLE: Subnational Economic Data for South Korea, 1960–1989",
      "state": "Research Assistant to BooKang Seol | London School of Economics (LSE)",
      "period": "LSE Department of International Development | Nov 2025–Present",
      "summary": "Organised historical municipal statistical yearbooks and administrative-area records. Digitised and checked population, administrative-area, and rice-production tables against the original records.",
      "url": "https://miracle.bookangseol.com/",
      "linkLabel": "Project website",
      "tags": [
        "historical records",
        "data validation"
      ]
    }
  ],
  "research": [
    {
      "title": "Digital Infrastructure and Development",
      "summary": "I am interested in how improvements in digital connectivity and other forms of infrastructure shape local economic development, particularly when the benefits of new infrastructure are distributed unevenly across space."
    },
    {
      "title": "Spatial Development and Inequality",
      "summary": "I study spatial differences in access to infrastructure and economic opportunities, and how these differences contribute to uneven patterns of local and regional development."
    },
    {
      "title": "Remote Sensing and Economic Measurement",
      "summary": "I am interested in combining conventional economic data with satellite imagery, geospatial information, and other nontraditional data sources to measure economic activity where standard administrative or survey data are limited."
    },
    {
      "title": "African Development",
      "summary": "My regional interests center on African economies, with particular attention to infrastructure, technological change, local development, and spatial inequality."
    }
  ]
};

async function getJson(path, key) {
  try {
    const response = await fetch(path, { cache: "no-store" });
    if (!response.ok) throw new Error(`Could not load ${path}`);
    return response.json();
  } catch {
    return fallbackData[key];
  }
}

function renderProfile(profile) {
  document.querySelectorAll("[data-profile]").forEach((element) => {
    const key = element.dataset.profile;
    if (profile[key]) element.textContent = profile[key];
  });

  document.querySelectorAll("[data-profile-link='email']").forEach((element) => {
    element.setAttribute("href", `mailto:${profile.email}`);
  });

  document.querySelectorAll("[data-profile-link='scholar']").forEach((element) => {
    element.setAttribute("href", profile.scholar);
  });

  document.querySelectorAll("[data-profile-image]").forEach((image) => {
    const fallback = image.nextElementSibling;
    if (!profile.photo) {
      image.hidden = true;
      if (fallback) fallback.hidden = false;
      return;
    }

    image.src = profile.photo;
    image.hidden = false;
    if (fallback) fallback.hidden = true;
    image.addEventListener("error", () => {
      image.hidden = true;
      if (fallback) fallback.hidden = false;
    });
  });

  if (profile.name) {
    document.title = document.title.replace(/Yoorim Son|Yoori/g, profile.name);
  }
}

function renderResearch(items) {
  const researchList = document.querySelector("#research-list");
  if (!researchList) return;

  researchList.innerHTML = items
    .map(
      (item) => `
        <article class="research-topic">
          <h3>${item.title}</h3>
          <p>${item.summary}</p>
        </article>
      `
    )
    .join("");
}

function renderProjects(items) {
  const projectList = document.querySelector("#project-list");
  if (!projectList) return;

  projectList.innerHTML = items
    .map(
      (item) => `
        <article class="project-card">
          <div>
            <span class="project-state">${item.state}</span>
            <h3>${item.title}</h3>
            ${item.period ? `<p class="meta-line">${item.period}</p>` : ""}
            <p>${item.summary}</p>
            ${item.url ? `<p><a href="${item.url}">${item.linkLabel}</a></p>` : ""}
          </div>
          <footer>
            ${item.tags.map((tag) => `<span class="tag">${tag}</span>`).join("")}
          </footer>
        </article>
      `
    )
    .join("");
}

function updateYear() {
  const year = document.querySelector("#year");

  if (year) year.textContent = new Date().getFullYear();
}

async function init() {
  const [profile, projects, research] = await Promise.all([
    getJson("./content/profile.json", "profile"),
    getJson("./content/projects.json", "projects"),
    getJson("./content/research.json", "research")
  ]);

  renderProfile(profile);
  renderResearch(research);
  renderProjects(projects);
  updateYear();
}

init();
