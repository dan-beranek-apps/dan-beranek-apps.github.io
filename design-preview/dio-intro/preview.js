(() => {
  const root = document.getElementById('preview');
  const tabs = [...document.querySelectorAll('[data-theme-choice]')];
  const title = document.getElementById('direction-title');
  const copy = document.getElementById('direction-copy');
  const vertices = [...document.querySelectorAll('.hex-vertex')];
  const edges = [...document.querySelectorAll('.hexagon-active-edge [data-edge]')];
  const vertexNames = ['Entity','Representation','Interpretation','Trust','Relationship','Reconstruction'];
  const descriptions = {
    original: {
      title: '01 · Luminous Connectome',
      copy: 'Původní návrh: hluboká modř, kontrolovaný zelený přesah a jemná síťová textura rozptýlená do celé plochy pozadí. Connectome zůstává jedinou záměrně čitelnou sítí.'
    },
    qwen: {
      title: '02 · Graphite / Petrol',
      copy: 'Interpretace Qwen reference: grafitový základ, tlumená petrolejová a chladná mint. Atmosférická síť je součástí pozadí, nikoli samostatnou grafikou; výraz stojí na jemném kontrastu a světle.'
    },
    dio4oss: {
      title: '03 · DIO 4 OSS palette',
      copy: 'Paleta DIO for Open-Source Projects: navy, blue, green, amber a violet. Konektom je dynamický šestiúhelník se šesti světelnými vrcholy; jediný právě aktivní vrchol získává zelenou světelnou a pulzní odezvu. Nepravidelná prostorová síť zůstává jen velmi slabou atmosférickou vrstvou v pozadí.'
    },
    contrast: {
      title: '04 · High-contrast current',
      copy: 'Vlastní směr: téměř inkoustové pozadí, výraznější modrý fokus a zelená jako řízený světelný zdroj. Nepravidelná síť zůstává rozptýlenou texturou pozadí; samostatnou geometrii tvoří jen Connectome.'
    }
  };
  function selectTheme(theme) {
    if (!descriptions[theme]) return;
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
  selectVertex(0);
})();