const input = document.getElementById('q');
const answer = document.getElementById('answer');
const results = document.getElementById('results');
const format = (n) => n.toLocaleString('en-US');
// Names people type, and the name HTTP Archive uses.
const ALIASES = { ga4: 'Google Analytics', ga: 'Google Analytics', 'meta pixel': 'Facebook Pixel', brevo: 'Sendinblue', kit: 'ConvertKit', woo: 'WooCommerce', whatsapp: 'WhatsApp Business Chat', klarna: 'Klarna Checkout', yoast: 'Yoast SEO', rankmath: 'RankMath SEO', pardot: 'Salesforce Marketing Cloud Account Engagement', gohighlevel: 'HighLevel', crisp: 'Crisp Live Chat', smile: 'Smile', loox: 'Loox', judgeme: 'Judge.me' };
const clean = (text) => text.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '');
let data;

function percent(n, of) {
    const p = (100 * n) / of;
    return p >= 10 ? `${p.toFixed(0)}%` : p >= 0.1 ? `${p.toFixed(1)}%` : 'under 0.1%';
}

function find(text) {
    const wanted = clean(ALIASES[text.trim().toLowerCase()] ?? text);
    if (!wanted) return [];
    const score = (row) => (row.key === wanted ? 0 : row.key.startsWith(wanted) ? 1 : row.key.includes(wanted) ? 2 : 3);
    return data.rows.map((row) => [score(row), row]).filter(([s]) => s < 3)
        .sort(([a, x], [b, y]) => a - b || y.n - x.n).slice(0, 8).sort(([a, x], [b, y]) => (a > 0) - (b > 0) || y.n - x.n).map(([, row]) => row);
}

function cell(tag, text, className) {
    const element = document.createElement(tag);
    element.textContent = text;
    if (className) element.className = className;
    return element;
}

function show(text) {
    const rows = find(text);
    answer.replaceChildren();
    results.hidden = rows.length === 0;
    if (!text.trim()) {
        answer.append(cell('span', 'Type the name of a technology, an app or a Shopify theme.'));
        return;
    }
    if (!rows.length) {
        answer.append(cell('span', `Nothing called “${text.trim()}” in the ${data.month} data. Check the spelling, or look through the tables below.`));
        return;
    }
    const [first] = rows;
    const [base, name] = first.theme ? [data.shopify, 'Shopify websites'] : [data.total, 'websites'];
    const share = `${first.theme ? `use the ${first.name} theme` : `use ${first.name}`}. That is ${percent(first.n, base)} of the ${format(base)} ${name} in the ${data.month} data.`;
    answer.append(cell('strong', format(first.n)), ' ', cell('span', `websites ${share}`));

    const body = document.createElement('tbody');
    const top = Math.max(...rows.map((row) => row.n));
    rows.forEach((row) => {
        const line = document.createElement('tr');
        const label = cell('th', row.theme ? `${row.name} (Shopify theme)` : row.name);
        label.scope = 'row';
        const bar = cell('span', '', 'bar');
        bar.style.setProperty('--w', `${(100 * row.n) / top}%`);
        label.append(bar);
        line.append(label, cell('td', format(row.n), 'num'), cell('td', percent(row.n, data.total), 'num share'));
        body.append(line);
    });
    results.querySelector('caption').textContent = `Technologies that match “${text.trim()}”`;
    results.querySelector('tbody').replaceWith(body);
}

async function start() {
    const response = await fetch('data.json');
    if (!response.ok) return;
    data = await response.json();
    data.rows = data.rows.map(([name, n, theme]) => ({ name, n, theme: Boolean(theme), key: clean(name) }));
    const asked = new URLSearchParams(location.search).get('q');
    if (asked) input.value = asked;
    show(input.value);
    input.addEventListener('input', () => show(input.value));
    document.querySelectorAll('[data-q]').forEach((button) => button.addEventListener('click', () => {
        input.value = button.dataset.q;
        show(input.value);
    }));
}
document.getElementById('search').addEventListener('submit', (event) => event.preventDefault());
input.addEventListener('focus', () => input.select());
start();
