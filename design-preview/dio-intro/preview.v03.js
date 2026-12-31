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
      copy: 'Hluboká navy, modrá a kontrolovaná zelená. Pozadí kombinuje několik hloubkových vrstev: rozptýlené světlo, organická vlákna, nepravidelné lokální vazby a jemné světelné body. Bez uzavřené sféry a pravidelné mřížky.'
    },
    contrast: {
      title: '04 · High-contrast current',
      copy: 'Téměř inkoustový základ, výraznější modrý fokus a zelená jako řízený světelný zdroj. Zachovává stejnou vícevrstvou organickou síť jako směr 03, jen s vyšším kontrastem a zřetelnějšími světelnými akcenty.'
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