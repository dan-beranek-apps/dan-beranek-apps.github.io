# DIO Intro — visual direction sandbox

Isolated design preview for the AK-01.1 front page. This folder is not imported by the application and does not change the production \`/dio-intro/\` experience.

- Two retained visual directions (03 · DIO 4 OSS and 04 · Contrast), one shared above-the-fold layout.
- Connectome is represented only by luminous points and connecting traces; no pictograms inside the graph.
- Navigation uses a monochrome adaptation of the DIO/ODI six-node brand mark.
- Typography follows the existing concept-site stack: Inter for UI/body and Georgia for display headings.
- No external runtime dependencies or font requests.
- \`noindex,nofollow,noarchive\`; intentionally absent from sitemap, ARD and discovery catalogs.

Open \`index.html\` in a browser to compare the four directions. The preview is a visual mockup, not production copy or a functional app.


## Background treatment — iteration 0.2

The ambient network is integrated into the full-stage background as a diffuse, irregular texture. It has no enclosing sphere, boundary, focal cage, or polygonal surface. The six-node Semantic Connectome is the only deliberately legible network geometry in the composition.


## Preview 0.3 — layered background

- The switcher keeps only directions 03 and 04. Directions 01 and 02 are retired.
- The new `styles.v03.css`, `preview.v03.js` and `ambient-network.v03.svg` are versioned so stale browser caches cannot combine old markup and styles.
- The atmospheric background is built from six independent visual depth layers: diffuse light haze, blurred distant filaments, middle-distance strands, irregular local connections, sharper foreground filaments, and sparse soft luminous points.
- The background is full-stage and has no enclosing sphere, regular lattice, or central mesh object.
- Connectome node fills and outline strokes have inline SVG fallbacks so a missing stylesheet cannot turn its six nodes black.
- Desktop and mobile Chromium screenshots are captured from the deployed public preview by GitHub Actions; the report records loaded assets, computed fills, layout width, and network failures.


### Mobile-specific composition — portrait

The mobile stage uses a native portrait SVG (`ambient-network-mobile.v03.svg`) instead of stretching the landscape background. The same six-layer grammar is retained, but its paths, clusters and light fields are composed directly for a tall viewport. The desktop artwork remains unchanged.


## Preview 0.4 — irregular polygonal web

- Replaced curved decorative filaments with three overlapping irregular triangulated point networks.
- Every network connection is a straight segment. Unequal node spacing creates non-uniform triangles and open polygonal fragments.
- Density varies across the backdrop: the mesh is distributed across the full field, with denser local clusters behind the Semantic Connectome and lighter traces toward the copy column.
- Desktop and portrait assets are separately composed. No enclosing circle, sphere outline, regular grid, concentric rings, or wave-like Bézier strands are used.
- Asset query strings are versioned to avoid reusing cached 0.3 artwork.
