// The HTML includes every summary, link and citation, even with scripts disabled.
(() => {
  const pt = document.documentElement.lang === 'pt-BR';
  const select = document.querySelector('#filter');

  if (select) {
    const works = document.querySelectorAll('.publication');
    const filters = document.createElement('div');
    filters.className = 'filters';
    filters.setAttribute('role', 'group');
    filters.setAttribute('aria-label', select.getAttribute('aria-label'));

    function filterWorks() {
      let count = 0;
      for (const item of works) {
        item.hidden = select.value !== 'all' && !item.dataset.group.split(' ').includes(select.value);
        if (!item.hidden) count++;
      }
      for (const button of filters.children) {
        button.setAttribute('aria-pressed', String(button.value === select.value));
      }
      const unit = pt ? 'trabalho' : 'work';
      document.querySelector('.count').textContent = count + ' ' + unit + (count === 1 ? '' : 's');
    }

    for (const option of select.options) {
      const button = document.createElement('button');
      button.type = 'button';
      button.value = option.value;
      button.textContent = option.text;
      button.setAttribute('aria-controls', 'works');
      button.addEventListener('click', () => {
        select.value = button.value;
        filterWorks();
      });
      filters.append(button);
    }
    select.closest('.headline').after(filters);
    select.options[0].text = pt ? 'Todas as publicações' : 'All publications';
    select.hidden = false;
    select.addEventListener('change', filterWorks);
    window.addEventListener('pageshow', filterWorks);
    filterWorks();

    for (const button of document.querySelectorAll('.resources button[aria-controls]')) {
      const summary = document.getElementById(button.getAttribute('aria-controls'));
      const title = button.closest('article').querySelector('h3').textContent;
      button.setAttribute('aria-label', (pt ? 'Resumo de ' : 'Summary of ') + title);
      button.hidden = false;
      summary.hidden = true;
      button.setAttribute('aria-expanded', 'false');
      button.addEventListener('click', () => {
        summary.hidden = !summary.hidden;
        button.setAttribute('aria-expanded', String(!summary.hidden));
      });
    }
  }

  const status = document.createElement('div');
  status.className = 'copy-status';
  status.setAttribute('role', 'status');
  document.body.append(status);
  let timeout;
  function announce(message) {
    clearTimeout(timeout);
    status.textContent = message;
    timeout = setTimeout(() => { status.textContent = ''; }, 3500);
  }

  for (const button of document.querySelectorAll('[data-copy]')) {
    button.hidden = false;
    button.addEventListener('click', async () => {
      const source = button.parentElement.querySelector(button.dataset.copy);
      try {
        await navigator.clipboard.writeText(source.textContent.trim());
        announce(pt ? 'Texto copiado' : 'Copied to clipboard');
      } catch {
        // The clipboard API may be unavailable on file URLs or denied by the browser.
        const range = document.createRange();
        range.selectNodeContents(source);
        const selection = window.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        announce(pt ? 'Texto selecionado. Use a opção Copiar do navegador.' :
          'Text selected. Use your browser’s Copy command.');
      }
    });
  }
})();
