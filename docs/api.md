---
html_theme.sidebar_secondary.remove: true
---

# API schema

The measurement computer controls the driver through an HTTP API. This page lists all of its endpoints. A running driver shows the same list under `/docs`, where you can also send requests.

The endpoints that start with `/debug` only exist if the driver was started with `--debug`. They access the registers of the FPGA directly. The [gateware documentation](https://bmespintro.github.io/spin-console-gateware/registers.html) explains what each register does.

The link below the title leads to the schema itself, a JSON file in the [OpenAPI](https://www.openapis.org/) format. Other tools can use it, for example to generate code for a client.

<div id="swagger-ui"></div>

<script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.36.0/swagger-ui-bundle.js"></script>

<script>
  // In a shadow DOM, the styles of this website and of Swagger UI don't affect each other. It
  // gets its own <html> element, because Swagger UI looks for "html.dark-mode" in dark mode.
  const shadow = document.getElementById("swagger-ui").attachShadow({ mode: "open" });
  const root = shadow.appendChild(document.createElement("html"));
  root.innerHTML = `
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.36.0/swagger-ui.css">
    <div></div>`;

  SwaggerUIBundle({
    domNode: root.querySelector("div"),
    url: "openapi.json",
    deepLinking: true, // the address of this page changes with the selected endpoint
    supportedSubmitMethods: [], // no "Try it out" buttons, because there is no server here
  });

  // Follow the light/dark switch of the website
  const website = document.documentElement;
  const updateTheme = () => root.classList.toggle("dark-mode", website.dataset.theme === "dark");
  new MutationObserver(updateTheme).observe(website, { attributeFilter: ["data-theme"] });
  updateTheme();
</script>
