(() => {
  const root = document.getElementById('preview');
  const tabs = [...document.querySelectorAll('[data-theme-choice]')];
  const title = document.getElementById('direction-title');
  const copy = document.getElementById('direction-copy');
  const descriptions = {
    original: {
      title: '01 · Luminous Connectome',
      copy: 'Původní návrh: hluboká modř, kontrolovaný zelený přesah a prostorová světelná síť. Zelená tvoří přibližně pětinu barevné atmosféry; body konektomu zůstávají světelné a jednotné.'
    },
    qwen: {
      title: '02 · Graphite / Petrol',
      copy: 'Interpretace Qwen reference: grafitový základ, tlumená petrolejová a chladná mint. Výraz stojí na jemném kontrastu teplého světlého textu vůči tmavému prostoru, nikoli na množství barevných prvků.'
    },
    dio4oss: {
      title: '03 · DIO 4 OSS palette',
      copy: 'Paleta DIO for Open-Source Projects: navy, blue, green, amber a violet. Barvy jsou přeneseny do světelných vrstev a jemných stop sítě — nikoli do šesti velkých barevných bodů.'
    },
    contrast: {
      title: '04 · High-contrast current',
      copy: 'Vlastní směr: téměř inkoustové pozadí, výraznější modrý fokus, zelená jako řízený světelný zdroj a ostřejší hrany. Nestřídmost vzniká intenzitou světla, hloubkou a kontrastem, ne počtem barev.'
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
  tabs.forEach(tab => tab.addEventListener('click', () => selectTheme(tab.dataset.themeChoice)));
})();