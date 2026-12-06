/* Filter reference sections and source definitions without network requests. */
const searchInput = document.getElementById("reference-search");
const resultCount = document.getElementById("reference-count");
const entries = [...document.querySelectorAll(".reference-entry")];

searchInput.addEventListener("input", function () {
  const words = searchInput.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
  let matches = 0;
  entries.forEach(function (entry) {
    const text = entry.textContent.toLowerCase();
    const shown = words.every(word => text.includes(word));
    entry.hidden = !shown;
    if (shown) matches += 1;
  });
  resultCount.hidden = words.length === 0;
  resultCount.textContent = matches === 1 ? "1 result" : matches + " results";
});
