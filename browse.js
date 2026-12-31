document.querySelectorAll('[data-filter]').forEach(list => {
  const bar = document.createElement('div');
  bar.className = 'v3-filters';
  bar.setAttribute('role','group');
  const topics = list.dataset.filter.split('|');
  bar.setAttribute('aria-label','Filter ' + topics[0].toLowerCase());
  const cards = [...list.querySelectorAll('[data-topic]')];
  const count = document.createElement('span');
  count.setAttribute('role','status');
  topics.forEach((topic,i) => {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = topic;
    button.setAttribute('aria-pressed', String(i === 0));
    button.addEventListener('click', () => {
      for (const b of bar.querySelectorAll('button')) b.setAttribute('aria-pressed',String(b === button));
      for (const card of cards) card.hidden = i !== 0 && card.dataset.topic !== topic;
      count.textContent = cards.filter(c => !c.hidden).length + ' shown';
    });
    bar.append(button);
  });
  bar.append(count);
  list.before(bar);
});

const picker = document.querySelector('#policy-picker');
if (picker) {
  const scenarios = [{"destination":"Review","approval":"fresh","decision":"Allow once","reason":"The report and destination match the unused approval."},{"destination":"Shared","approval":"fresh","decision":"Ask again","reason":"The user approved Review. Sharing requires a new decision."},{"destination":"Review","approval":"used","decision":"Block","reason":"The first export consumed the approval."},{"destination":"Review","approval":"cancelled","decision":"Stop","reason":"Cancellation withdrew permission before the write."}];
  const request = picker.querySelector('select');
  const renderDecision = () => {
    const item = scenarios[request.selectedIndex];
    picker.querySelector('#decision').textContent = item.decision + ' — ' + item.reason;
  };
  request.addEventListener('change',renderDecision);
  renderDecision();
  picker.hidden = false;
}
