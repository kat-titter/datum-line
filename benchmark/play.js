'use strict';
const $ = selector => document.querySelector(selector);
const names = {none: 'None', center: 'Center', zscore: 'Z-score', robust: 'Robust Z'};
const form = $('form');
function element(tag, text, cls = '') {
  const e = document.createElement(tag);
  e.className = cls;
  e.textContent = text;
  return e;
}
function bar(portion, label, type) {
  const row = element('div', '', 'bar ' + type);
  const track = element('div', '', 'track');
  const fill = element('div', '', 'value');
  fill.style.width = (portion * 100) + '%';
  track.append(fill);
  row.append(track, element('span', label));
  return row;
}
function render(report) {
  const {budget, mode} = Object.fromEntries(new FormData(form));
  const scores = report.scores[mode][budget];
  const total = report.plates.length * report.drugs.length;
  $('#modeNote').textContent = mode === 'stress'
    ? 'Simulated shift on one plate per lab. Eight intensity features are multiplied by four. Shape and texture stay fixed.'
    : 'The plates retain their measured differences in cell shape, staining and texture.';
  const chart = $('#chart');
  chart.querySelectorAll('.row').forEach(el => el.remove());
  for (const [key, label] of Object.entries(names)) {
    const score = scores[key];
    const row = element('div', '', 'row');
    row.append(element('span', label, 'name'),
      bar(score.plate_share, (100 * score.plate_share).toFixed(1) + '%', 'plate'),
      bar(score.matches / total, score.matches + '/' + total, 'match'));
    chart.append(row);
  }
  const gain = scores.zscore.matches - scores.center.matches;
  $('#readout').textContent = 'On this split, centering leaves the smallest plate effect. Z-scoring identifies '
    + gain + ' more drug profiles with ' + budget + ' controls per plate.';
  const body = $('#matrix');
  body.replaceChildren();
  report.drugs.forEach((name, j) => {
    const tr = element('tr', '');
    const th = element('th', name);
    th.scope = 'row';
    tr.append(th);
    for (const key in names) {
      const count = scores[key].by_drug[j];
      const cell = element('td', count);
      cell.style.background = 'color-mix(in srgb, var(--green) '
        + (count / report.plates.length * 47) + '%, var(--paper))';
      tr.append(cell);
    }
    body.append(tr);
  });
  const matches = scores.zscore.by_drug;
  const selected = report.drugs.map((name, i) => ({name, n:matches[i]})).sort((a,b) => b.n-a.n);
  const describe = d => d.name + ' on ' + d.n + ' of ' + report.plates.length + ' plates';
  $('#example').textContent = 'Z-scoring matched ' + describe(selected[0]) + ' and ' + describe(selected.at(-1)) + '.';
}
fetch('scores.json').then(res => {
  if (!res.ok) throw new Error('Could not load published scores');
  return res.json();
}).then(report => {
  form.addEventListener('change', () => render(report));
  render(report);
}).catch(() => {
  $('#readout').textContent = 'Scores unavailable. Download the dataset and run score.py to reproduce this comparison.';
});
