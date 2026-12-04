const $ = selector => document.querySelector(selector);
let currentReport = null;
let sourceFile = null;
let currentView = 'orders';
let busy = false;
const currency = value => Number(value).toLocaleString('en-US', {
  minimumFractionDigits: 2, maximumFractionDigits: 2,
});
const margin = value => value === null ? 'N/A' : `${value}%`;

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}
function setBusy(value) {
  busy = value;
  document.querySelectorAll('button').forEach(button => { button.disabled = value; });
  $('#workbook').disabled = value;
}
function clearResults() {
  currentReport = null;
  sourceFile = null;
  $('#results').hidden = true;
  $('#empty').hidden = false;
  $('#errors').hidden = true;
  $('#table-body').replaceChildren();
  $('#warnings').replaceChildren();
  $('#metrics').replaceChildren();
  $('#report-source').textContent = '';
}
function showError(error) {
  clearResults();
  $('#error-list').replaceChildren(...(error.issues || [error.message]).map(
    issue => element('li', issue),
  ));
  $('#errors').hidden = false;
  $('#status').textContent = 'Validation stopped. Correct the listed issues and try again.';
}
async function readResponse(response) {
  if (!response.ok) {
    let data;
    try { data = await response.json(); } catch { data = {}; }
    throw Object.assign(new Error(data.error || 'Request failed. Try the fictional sample.'), {
      issues: data.issues,
    });
  }
  return response;
}
function formFor(file) {
  const form = new FormData();
  form.append('file', file);
  return form;
}
function renderTable() {
  const orders = currentView === 'orders';
  const rows = orders ? currentReport.orders : currentReport.groups[currentView];
  const columns = orders
    ? ['Order', 'Customer', 'Staff', 'Revenue', 'Profit', 'Margin', 'Commission']
    : [currentView === 'customers' ? 'Customer' : 'Staff', 'Orders', 'Revenue', 'Profit', 'Margin', 'Commission'];
  const head = element('tr');
  columns.forEach((column, index) => {
    const th = element('th', column, index >= (orders ? 3 : 1) ? 'numeric' : '');
    th.scope = 'col';
    head.append(th);
  });
  $('#table-head').replaceChildren(head);
  $('#table-body').replaceChildren(...rows.map(row => {
    const tr = element('tr');
    const texts = orders ? [row.order_id, row.customer_id, row.staff_id]
      : [row.name, String(row.order_count)];
    texts.push(currency(row.revenue), currency(row.profit), margin(row.margin_percent), currency(row.commission));
    texts.forEach((text, index) => {
      const td = element('td', text, index >= (orders ? 3 : 1) ? 'numeric' : '');
      if (text === 'N/A') td.classList.add('muted');
      if (index === (orders ? 4 : 3) && Number(row.profit) < 0) td.classList.add('loss');
      tr.append(td);
    });
    return tr;
  }));
  $('#row-count').textContent = `${rows.length} ${currentView === 'orders' ? 'orders' : currentView === 'customers' ? 'customers' : 'staff members'} · fictional data`;
  $('#table-caption').textContent = `Fictional ${currentView} in demo currency units`;
  document.querySelectorAll('[data-view]').forEach(button => {
    const selected = button.dataset.view === currentView;
    button.classList.toggle('selected', selected);
    button.setAttribute('aria-pressed', String(selected));
  });
}
function render(report, file) {
  currentReport = report;
  sourceFile = file;
  currentView = 'orders';
  const cards = [
    ['Total revenue', currency(report.summary.revenue), 'DCU', 'Across all validated orders'],
    ['Total profit', currency(report.summary.profit), 'DCU', 'After direct and processing costs'],
    ['Overall margin', margin(report.summary.margin_percent), '', 'Weighted by total revenue'],
    ['Fictional commission', currency(report.summary.commission), 'DCU', 'Sum of rounded order estimates'],
  ];
  $('#metrics').replaceChildren(...cards.map(([label, value, unit, note]) => {
    const card = element('div', undefined, 'metric');
    const amount = element('div', undefined, 'metric-value');
    amount.append(element('strong', value), element('span', unit));
    card.append(element('span', label, 'metric-label'), amount, element('p', note));
    return card;
  }));
  $('#warnings').replaceChildren();
  $('#warnings').hidden = report.warnings.length === 0;
  if (report.warnings.length) {
    $('#warnings').append(element('strong', `${report.warnings.length} ${report.warnings.length === 1 ? 'warning' : 'warnings'} to keep in view`));
    const list = element('ul');
    report.warnings.forEach(w => list.append(element('li', `${w.order_id}: ${w.message}`)));
    $('#warnings').append(list);
  }
  $('#report-source').textContent = file ? 'Your fictional workbook · validated' : 'Built-in fictional sample · 4 invented orders';
  $('#errors').hidden = true;
  $('#empty').hidden = true;
  $('#results').hidden = false;
  renderTable();
  $('#status').textContent = `${report.summary.order_count} orders validated. Report ready with ${report.warnings.length} warning(s).`;
}
$('#use-sample').addEventListener('click', async () => {
  if (busy) return;
  clearResults();
  $('#workbook').value = '';
  $('#file-status').textContent = 'No file selected';
  setBusy(true);
  $('#status').textContent = 'Preparing the fictional sample…';
  try {
    const response = await readResponse(await fetch('/api/sample/report'));
    render(await response.json(), null);
  } catch (error) { showError(error); } finally { setBusy(false); }
});
$('#workbook').addEventListener('change', () => {
  clearResults();
  $('#file-status').textContent = $('#workbook').files[0]?.name || 'No file selected';
  $('#status').textContent = 'Workbook selected. Validate it to preview the report.';
});
$('#upload-form').addEventListener('submit', async event => {
  event.preventDefault();
  if (busy) return;
  const file = $('#workbook').files[0];
  clearResults();
  if (!file || !/\.xlsx$/i.test(file.name) || file.size > 4 * 1024 * 1024) {
    showError(new Error('Choose an .xlsx fictional workbook no larger than 4 MiB.'));
    return;
  }
  setBusy(true);
  $('#status').textContent = 'Validating your fictional workbook…';
  try {
    const response = await readResponse(await fetch('/api/report', {
      method: 'POST', headers: { 'X-Demo-Request': 'fictional-only' }, body: formFor(file),
    }));
    render(await response.json(), file);
  } catch (error) { showError(error); } finally { setBusy(false); }
});
$('#download').addEventListener('click', async () => {
  if (busy || !currentReport) return;
  setBusy(true);
  try {
    const response = await readResponse(await fetch(sourceFile ? '/api/export' : '/api/sample/export',
      sourceFile ? { method: 'POST', headers: { 'X-Demo-Request': 'fictional-only' }, body: formFor(sourceFile) } : {}));
    const url = URL.createObjectURL(await response.blob());
    const link = element('a');
    link.href = url;
    link.download = 'fictional-calculation-results.xlsx';
    document.body.append(link);
    link.click();
    link.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    $('#status').textContent = 'Fictional report downloaded, including notes and warnings.';
  } catch (error) { showError(error); } finally { setBusy(false); }
});
$('#reset').addEventListener('click', () => {
  clearResults();
  $('#workbook').value = '';
  $('#file-status').textContent = 'No file selected';
  $('#error-list').replaceChildren();
  $('#status').textContent = 'Report cleared. Choose another fictional workbook or use the sample.';
});
document.querySelectorAll('[data-view]').forEach(button => button.addEventListener('click', () => {
  currentView = button.dataset.view;
  renderTable();
}));
