// Syntax highlighting
if (window.hljs) hljs.highlightAll();

// Language tabs
document.querySelectorAll('.tab').forEach((tab) => {
  tab.addEventListener('click', () => {
    const id = tab.dataset.tab;
    document.querySelectorAll('.tab').forEach((t) => t.classList.toggle('active', t === tab));
    document.querySelectorAll('.panel').forEach((p) => p.classList.toggle('active', p.dataset.panel === id));
  });
});

// Copy buttons (top-right of every solution box)
function copyText(text) {
  if (navigator.clipboard && window.isSecureContext) {
    return navigator.clipboard.writeText(text);
  }
  // Fallback for file:// pages and older browsers
  const ta = document.createElement('textarea');
  ta.value = text;
  ta.style.position = 'fixed';
  ta.style.opacity = '0';
  document.body.appendChild(ta);
  ta.select();
  const ok = document.execCommand('copy');
  ta.remove();
  return ok ? Promise.resolve() : Promise.reject(new Error('copy failed'));
}

document.querySelectorAll('.copy-btn').forEach((btn) => {
  btn.addEventListener('click', () => {
    const code = btn.parentElement.querySelector('code').innerText;
    copyText(code)
      .then(() => {
        btn.textContent = 'Copied!';
        btn.classList.add('copied');
      })
      .catch(() => {
        btn.textContent = 'Failed';
      })
      .finally(() => {
        setTimeout(() => {
          btn.textContent = 'Copy';
          btn.classList.remove('copied');
        }, 1500);
      });
  });
});

// Index page search
const search = document.getElementById('search');
const list = document.getElementById('list');
if (search && list && window.PROBLEMS) {
  const render = (q) => {
    q = q.trim().toLowerCase();
    const items = window.PROBLEMS.filter(
      (p) => !q || String(p.n).startsWith(q) || p.t.toLowerCase().includes(q)
    ).slice(0, 300);
    list.innerHTML = items
      .map(
        (p) =>
          `<li><a href="problems/${p.s}.html"><span class="num">${p.n}.</span> ${p.t
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')}</a><span class="langs">${p.l.join(' · ')}</span></li>`
      )
      .join('');
  };
  search.addEventListener('input', () => render(search.value));
  render('');
}
