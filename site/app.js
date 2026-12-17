(async function () {
  const elements = {
    search: document.getElementById("search"),
    category: document.getElementById("filter-category"),
    hosting: document.getElementById("filter-hosting"),
    engine: document.getElementById("filter-engine"),
    ecad: document.getElementById("filter-ecad"),
    stage: document.getElementById("filter-stage"),
    reset: document.getElementById("reset-filters"),
    count: document.getElementById("result-count"),
    grid: document.getElementById("grid"),
    entryCount: document.getElementById("entry-count"),
    lastVerified: document.getElementById("last-verified"),
  };

  let data;
  const filters = ["category", "hosting", "engine", "ecad", "stage"];

  function node(tag, className, text) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (text !== undefined) element.textContent = text;
    return element;
  }

  function addOptions(select, options) {
    const fragment = document.createDocumentFragment();
    for (const [value, label] of options) {
      const option = document.createElement("option");
      option.value = value;
      option.textContent = label;
      fragment.appendChild(option);
    }
    select.appendChild(fragment);
  }

  function restoreUrlState() {
    const params = new URLSearchParams(window.location.search);
    elements.search.value = params.get("q") || "";
    for (const name of filters) {
      const value = params.get(name) || "";
      elements[name].value = [...elements[name].options].some((option) => option.value === value) ? value : "";
    }
  }

  function syncUrl() {
    const params = new URLSearchParams();
    const query = elements.search.value.trim();
    if (query) params.set("q", query);
    for (const name of filters) {
      if (elements[name].value) params.set(name, elements[name].value);
    }
    const queryString = params.toString();
    history.replaceState(null, "", queryString ? `${window.location.pathname}?${queryString}` : window.location.pathname);
  }

  function resetFilters() {
    elements.search.value = "";
    for (const name of filters) elements[name].value = "";
    render();
    elements.search.focus();
  }

  function renderCard(tool) {
    const labels = data.labels;
    const category = data.categories.find((item) => item.id === tool.category);
    const card = node("article", "card");
    const top = node("div", "card-top");
    const headingGroup = node("div");
    headingGroup.append(
      node("p", "card-kicker", category ? category.title : tool.category),
    );
    const heading = node("h3");
    const link = node("a", "", tool.name + " ");
    link.href = tool.url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.appendChild(node("span", "", "↗"));
    heading.appendChild(link);
    headingGroup.appendChild(heading);
    const hostClass = tool.hosting === "local-first" ? "hosting hosting-local" : "hosting";
    top.append(headingGroup, node("span", hostClass, labels[tool.hosting] || tool.hosting));

    const summary = node("p", "card-summary", tool.summary);
    const note = node("p", "card-note");
    note.append(node("strong", "", "Good to know"), document.createElement("br"), document.createTextNode(tool.caveat));

    const tags = node("div", "tags");
    tags.setAttribute("aria-label", "Approach and ECAD support");
    tags.appendChild(node("span", "tag", labels[tool.engine] || tool.engine));
    const ecad = tool.ecad.slice(0, 3);
    for (const value of ecad) tags.appendChild(node("span", "tag", value));
    if (tool.ecad.length > 3) tags.appendChild(node("span", "tag", `+${tool.ecad.length - 3} more`));

    const stageNames = tool.stages.slice(0, 5).map((stage) => data.stageLabels[stage] || stage);
    if (tool.stages.length > 5) stageNames.push(`+${tool.stages.length - 5} more`);
    const stages = node("p", "stages");
    stages.append(node("span", "", "Workflow: "), document.createTextNode(stageNames.join(" · ")));

    const footer = node("div", "card-footer");
    footer.append(
      node("span", "", `Design writes: ${labels[tool.edit_safety] || tool.edit_safety}`),
      node("span", "", tool.license),
    );
    card.append(top, summary, note, tags, stages, footer);
    return card;
  }

  function renderMessage(title, body, actionLabel, action) {
    const wrapper = node("div", "message");
    wrapper.append(node("h3", "", title), node("p", "", body));
    if (actionLabel && action) {
      const button = node("button", "button button-quiet", actionLabel);
      button.type = "button";
      button.addEventListener("click", action);
      wrapper.appendChild(button);
    }
    elements.grid.replaceChildren(wrapper);
  }

  function render() {
    if (!data) return;
    syncUrl();
    const query = elements.search.value.trim().toLocaleLowerCase();
    const filtered = data.tools.filter((tool) => {
      if (elements.category.value && tool.category !== elements.category.value) return false;
      if (elements.hosting.value && tool.hosting !== elements.hosting.value) return false;
      if (elements.engine.value && tool.engine !== elements.engine.value) return false;
      if (elements.ecad.value && !tool.ecad.includes(elements.ecad.value)) return false;
      if (elements.stage.value && !tool.stages.includes(elements.stage.value)) return false;
      if (!query) return true;
      const category = data.categories.find((item) => item.id === tool.category);
      const searchable = [
        tool.name, tool.summary, tool.caveat, tool.license,
        category ? category.title : "",
        data.labels[tool.hosting], data.labels[tool.engine],
        ...tool.ecad, ...tool.stages, ...tool.stages.map((stage) => data.stageLabels[stage] || stage),
      ].join(" ").toLocaleLowerCase();
      return searchable.includes(query);
    });

    elements.count.textContent = `Showing ${filtered.length} of ${data.tools.length} entries`;
    elements.grid.setAttribute("aria-busy", "false");
    if (!filtered.length) {
      renderMessage("No entries match.", "Try a broader term or clear the current filters.", "Clear filters", resetFilters);
      return;
    }
    const fragment = document.createDocumentFragment();
    for (const tool of filtered) fragment.appendChild(renderCard(tool));
    elements.grid.replaceChildren(fragment);
  }

  async function load() {
    elements.grid.setAttribute("aria-busy", "true");
    elements.count.textContent = "Loading the directory…";
    renderMessage("Loading entries…", "The catalog is being read from this site’s local data file.");
    try {
      const response = await fetch("./tools.json");
      if (!response.ok) throw new Error(`Catalog request returned ${response.status}`);
      data = await response.json();
      if (!Array.isArray(data.tools) || !Array.isArray(data.categories)) throw new Error("Catalog format is invalid");

      addOptions(elements.category, data.categories.map((category) => [category.id, category.title]));
      const unique = (key) => [...new Set(data.tools.map((tool) => tool[key]))].sort();
      addOptions(elements.hosting, unique("hosting").map((value) => [value, data.labels[value] || value]));
      addOptions(elements.engine, unique("engine").map((value) => [value, data.labels[value] || value]));
      addOptions(elements.ecad, [...new Set(data.tools.flatMap((tool) => tool.ecad))].sort().map((value) => [value, value]));
      addOptions(elements.stage, [...new Set(data.tools.flatMap((tool) => tool.stages))].sort().map((value) => [value, data.stageLabels[value] || value]));

      elements.entryCount.textContent = String(data.entryCount);
      elements.lastVerified.textContent = `Sources checked through ${data.lastVerified}.`;
      restoreUrlState();
      render();
    } catch (error) {
      console.error("Unable to load the PCB directory:", error);
      elements.count.textContent = "The directory could not be loaded";
      elements.grid.setAttribute("aria-busy", "false");
      renderMessage("The catalog did not load.", "Check the connection, then try again. No design data leaves your browser.", "Try again", load);
    }
  }

  elements.search.addEventListener("input", render);
  for (const name of filters) elements[name].addEventListener("change", render);
  elements.reset.addEventListener("click", resetFilters);
  await load();
})();
