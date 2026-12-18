// Choices are local to this page. The reference explanations work without JavaScript.
for (const exercise of document.querySelectorAll('.review-case')) {
    const message = exercise.querySelector('.response');
    const feedback = exercise.querySelector('details strong').textContent;
    for (const choice of exercise.querySelectorAll('input[type="radio"]')) {
        choice.autocomplete = 'off';
        choice.checked = false;
        choice.addEventListener('change', () => {
            const matches = choice.value === exercise.dataset.example;
            message.textContent = (matches ? 'You matched the example. ' : 'The example takes a different view. ') + feedback;
        });
    }
}
