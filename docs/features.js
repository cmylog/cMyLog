const items = [...document.querySelectorAll('[data-group]')];
const query = document.querySelector('#query');
const group = document.querySelector('#group');
function filter() {
  let count = 0;
  for (const item of items) {
    item.hidden = !item.textContent.toLowerCase().includes(query.value.trim().toLowerCase()) ||
      (group.value !== '' && item.dataset.group !== group.value);
    if (!item.hidden) count++;
  }
  document.querySelector('#count').textContent = count ? `${count} shown` : 'No matches. Try another search or group.';
}
if (query) {
  query.addEventListener('input', filter);
  group.addEventListener('change', filter);
  filter();
}
const quiz = document.querySelector('#quiz');
if (quiz) quiz.addEventListener('submit', event => {
  event.preventDefault();
  const rounds = [...quiz.querySelectorAll('fieldset')];
  let score = 0;
  for (const round of rounds) {
    const correct = round.querySelector('input:checked').value === round.dataset.answer;
    if (correct) score++;
    round.querySelector('output').textContent = correct ? 'Correct.' : `Answer: ${round.dataset.answer}.`;
  }
  document.querySelector('#score').textContent = `${score} of ${rounds.length} correct.`;
});
