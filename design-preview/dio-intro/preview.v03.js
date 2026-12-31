(() => {
  const root = document.getElementById('preview');
  const tabs = [...document.querySelectorAll('[data-theme-choice]')];
  const title = document.getElementById('direction-title');
  const copy = document.getElementById('direction-copy');
  const vertices = [...document.querySelectorAll('.hex-vertex')];
  const edges = [...document.querySelectorAll('.hexagon-active-edge [data-edge]')];
  const vertexNames = [
    'Entity','Representation','Interpretation','Trust','Relationship','Reconstruction'
  ];
  const descriptions = {
    dio4oss: {
      title: '03 · DIO 4 OSS palette',
      copy: 'Navy, blue and controlled green. The background combines several depth layers: diffuse light, organic filaments, irregular local connections and sparse luminous points. No enclosing sphere or regular grid.'
    },
    contrast: {
      title: '04 · High-contrast current',
      copy: 'Ink-dark foundation, stronger blue focus and green as a deliberate light source. It preserves the same layered organic network grammar as direction 03, with greater contrast and more defined light.'
    }
  };

  function selectTheme(theme) {
    if (!Object.prototype.hasOwnProperty.call(descriptions, theme)) return;
    root.dataset.theme = theme;
    title.textContent = descriptions[theme].title;
    copy.textContent = descriptions[theme].copy;
    tabs.forEach(tab => {
      const active = tab.dataset.themeChoice === theme;
      tab.classList.toggle('is-active', active);
      tab.setAttribute('aria-pressed', String(active));
    });
  }

  function selectVertex(index) {
    if (!Number.isInteger(index) || index < 0 || index >= vertices.length) return;
    vertices.forEach((vertex, i) => {
      const active = i === index;
      vertex.classList.toggle('is-active', active);
      vertex.setAttribute('aria-pressed', String(active));
      vertex.setAttribute('aria-label', vertexNames[i] + (active ? ' — active vertex' : ''));
    });
    edges.forEach((edge, i) => edge.classList.toggle('is-active', i === index));
  }

  tabs.forEach(tab => tab.addEventListener('click', () => selectTheme(tab.dataset.themeChoice)));
  vertices.forEach(vertex => {
    vertex.setAttribute('aria-pressed', String(vertex.classList.contains('is-active')));
    vertex.addEventListener('click', () => selectVertex(Number(vertex.dataset.vertex)));
    vertex.addEventListener('keydown', event => {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        selectVertex(Number(vertex.dataset.vertex));
      }
      if (event.key === 'ArrowRight' || event.key === 'ArrowDown') {
        event.preventDefault();
        const next = (Number(vertex.dataset.vertex) + 1) % vertices.length;
        vertices[next].focus();
        selectVertex(next);
      }
      if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') {
        event.preventDefault();
        const next = (Number(vertex.dataset.vertex) + vertices.length - 1) % vertices.length;
        vertices[next].focus();
        selectVertex(next);
      }
    });
  });

  selectTheme(root.dataset.theme || 'dio4oss');
  selectVertex(0);
})();