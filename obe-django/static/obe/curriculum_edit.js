document.querySelectorAll('[data-formset]').forEach(section => {
  const button = section.querySelector('.add-editor-row');
  const total = section.querySelector('input[name$="-TOTAL_FORMS"]');
  const max = section.querySelector('input[name$="-MAX_NUM_FORMS"]');
  button.hidden = false;
  button.addEventListener('click', () => {
    const index = Number(total.value);
    if (index >= Number(max.value)) return;
    const html = section.querySelector('template').innerHTML.replaceAll('__prefix__', String(index));
    const rows = section.querySelector('.editor-rows');
    rows.insertAdjacentHTML('beforeend', html);
    total.value = index + 1;
    rows.lastElementChild.querySelector('input, textarea').focus();
  });
});
