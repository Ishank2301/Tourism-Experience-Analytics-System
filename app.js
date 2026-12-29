'use strict';
const byId = id => document.getElementById(id);
const value = id => byId(id).value;
const number = id => Number(value(id));
const results = byId('results');

function row(name, metric) {
  const item = document.createElement('div');
  item.className = 'row';
  const label = document.createElement('span');
  const score = document.createElement('b');
  label.textContent = name;
  score.textContent = metric;
  item.append(label, score);
  results.append(item);
}
function note(text) {
  const item = document.createElement('div');
  item.className = 'note';
  item.textContent = text;
  results.append(item);
}
function options(id, labels) {
  byId(id).replaceChildren(...labels.map(text => new Option(text, text)));
}


options('place', Object.keys(data).sort((a,b) => data[b].count - data[a].count));
function render() {
  const source = data[value('place')];
  row('Attraction', value('place'));
  row('Type', source.type);
  row('Mean rating', source.average.toFixed(2) + ' / 5');
  row('Recorded visits', source.count.toLocaleString());
  row('Most frequent visit mode', source.mode);
  const mode = byId('mode').selectedIndex;
  const matches = Object.entries(source.scores).map(([name, score]) => {
    const target = data[name];
    const rank = mode === 2 ? target.average :
      (mode === 1 ? 0.7 * score + (source.type === target.type ? 0.3 : 0) : score);
    return [name, rank];
  });
  matches.sort((a, b) => b[1] - a[1]);
  note(matches.length ? 'Other stops · ' + value('mode') : 'No attractions meet the shared visitor threshold.');
  for (const [name, score] of matches.slice(0,5)) {
    row(name, mode === 2 ? score.toFixed(2) + ' / 5' : score.toFixed(3));
  }
}

function refresh() {
  results.replaceChildren();
  try {
    render();
  } catch (error) {
    results.replaceChildren();
    note('Unable to calculate results. Check the fields and reload the page.');
    console.error(error);
  }
}
byId('controls').addEventListener('submit', event => {
  event.preventDefault();
  refresh();
  if (window.innerWidth <= 760) results.parentElement.scrollIntoView({block: 'nearest'});
});
refresh();

