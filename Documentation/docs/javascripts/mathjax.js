/* MathJax configuration for Material instant navigation.
 * Integration pattern: https://squidfunk.github.io/mkdocs-material/reference/math/
 */
window.MathJax = {
  tex: {
    inlineMath: [["\\(", "\\)"]],
    displayMath: [["\\[", "\\]"]],
    processEscapes: true,
    processEnvironments: true
  },
  options: {
    ignoreHtmlClass: ".*|",
    processHtmlClass: "arithmatex"
  }
};

// MathJax typesets the first page at startup. Re-typeset after instant navigation.
// An initial event before the CDN script loads is safe to skip.
if (typeof document$ !== "undefined") {
  document$.subscribe(() => {
    const math = window.MathJax;
    if (!math.startup || !math.startup.promise) return;
    math.startup.promise.then(() => {
      math.typesetClear();
      math.texReset();
      return math.typesetPromise();
    }).catch(error => console.warn("Spikeling math rendering:", error));
  });
}
