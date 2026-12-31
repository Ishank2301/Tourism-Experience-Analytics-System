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



const button = document.querySelector('#controls button')
async function render() {
  button.disabled = true
  try {
    if (!byId('place').options.length) {
      const r = await fetch('/api/places')
      if (!r.ok) throw Error()
      options('place', await r.json())
    }
    const place = value('place')
    const mode = byId('mode').selectedIndex
    const r = await fetch('/api/recommend?' + new URLSearchParams({place, mode}))
    if (r.status === 404) {
      byId('place').replaceChildren()
      results.replaceChildren()
      note('This attraction is no longer listed. Submit again to refresh.')
      return
    }
    if (!r.ok) throw Error()
    const {profile, matches} = await r.json()
    results.replaceChildren()
    row('Attraction',place)
    row('Type',profile[0])
    row('Mean rating',profile[1].toFixed(2)+' / 5')
    row('Distinct visitors',profile[2].toLocaleString())
    row('Most frequent visit mode',profile[3])
    note(matches.length ? 'Other stops · ' + byId('mode').options[mode].text : 'No matches above the shared visitor threshold.')
    for (const [name,score] of matches) row(name,mode === 2 ? score.toFixed(2)+' / 5' : score.toFixed(3))
  } catch { results.replaceChildren(); note('Attraction data unavailable. Please reload and retry.') }
  finally { button.disabled = false }
}
byId('controls').onsubmit = event => {event.preventDefault();render()}
render()
