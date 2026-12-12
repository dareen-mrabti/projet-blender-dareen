document.addEventListener('DOMContentLoaded', () => {
  const slides = Array.from(document.querySelectorAll('.slide'));
  const wrapper = document.getElementById('slidesWrapper');
  const prevBtn = document.getElementById('prevBtn');
  const nextBtn = document.getElementById('nextBtn');
  const counterEl = document.getElementById('slideCounter');
  const overviewBtn = document.getElementById('overviewBtn');
  const overviewModal = document.getElementById('overviewModal');
  const closeOverviewBtn = document.getElementById('closeOverviewBtn');
  const overviewGrid = document.getElementById('overviewGrid');
  const fullscreenBtn = document.getElementById('fullscreenBtn');
  const printBtn = document.getElementById('printBtn');
  const playDemoBtn = document.getElementById('playDemoBtn');

  let current = 0;
  const total = slides.length;

  function fitStage() {
    const scaleX = window.innerWidth / 1280;
    const scaleY = window.innerHeight / 720;
    const scale = Math.min(scaleX, scaleY) * 0.96;
    wrapper.style.transform = `scale(${scale})`;
  }

  function buildOverview() {
    overviewGrid.innerHTML = '';
    slides.forEach((slide, idx) => {
      const title = slide.dataset.title || `Diapositive ${idx + 1}`;
      const card = document.createElement('div');
      card.className = 'overview-thumb' + (idx === current ? ' current' : '');
      card.innerHTML = `
        <div class="overview-thumb-num">${String(idx + 1).padStart(2, '0')} / ${total}</div>
        <div class="overview-thumb-title">${title}</div>
      `;
      card.addEventListener('click', () => {
        goToSlide(idx);
        overviewModal.classList.remove('open');
      });
      overviewGrid.appendChild(card);
    });
  }

  function goToSlide(index) {
    if (index < 0 || index >= total) return;
    current = index;
    slides.forEach((s, i) => {
      s.classList.remove('active', 'prev');
      if (i === current) s.classList.add('active');
      else if (i < current) s.classList.add('prev');
    });
    counterEl.textContent = `${String(current + 1).padStart(2, '0')} / ${total}`;
    prevBtn.disabled = current === 0;
    nextBtn.disabled = current === total - 1;
    buildOverview();
  }

  window.goToSlide = goToSlide;

  prevBtn.addEventListener('click', () => goToSlide(current - 1));
  nextBtn.addEventListener('click', () => goToSlide(current + 1));

  overviewBtn.addEventListener('click', () => {
    overviewModal.classList.toggle('open');
  });

  closeOverviewBtn.addEventListener('click', () => {
    overviewModal.classList.remove('open');
  });

  fullscreenBtn.addEventListener('click', () => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen().catch(() => {});
    } else {
      document.exitFullscreen().catch(() => {});
    }
  });

  printBtn.addEventListener('click', () => window.print());

  if (playDemoBtn) {
    playDemoBtn.addEventListener('click', () => {
      const status = document.getElementById('demoStatus');
      if (status) {
        status.textContent = 'Prêt pour lecture vidéo externe (render_final_1080p.mp4)';
        status.style.color = '#e5a5a0';
      }
    });
  }

  document.addEventListener('keydown', (e) => {
    if (overviewModal.classList.contains('open')) {
      if (e.key === 'Escape') overviewModal.classList.remove('open');
      return;
    }
    if (e.key === 'ArrowRight' || e.key === 'PageDown' || e.key === ' ') {
      e.preventDefault();
      goToSlide(current + 1);
    } else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {
      e.preventDefault();
      goToSlide(current - 1);
    } else if (e.key === 'Home') {
      goToSlide(0);
    } else if (e.key === 'End') {
      goToSlide(total - 1);
    } else if (e.key.toLowerCase() === 'g') {
      overviewModal.classList.toggle('open');
    } else if (e.key.toLowerCase() === 'f') {
      fullscreenBtn.click();
    }
  });

  window.addEventListener('resize', fitStage);
  fitStage();
  goToSlide(0);
});
