'use strict';

document.addEventListener('DOMContentLoaded', function () {
  var toggle = document.getElementById('themeToggle');
  if (toggle) {
    var icon = document.getElementById('themeIcon');
    icon.textContent = document.documentElement.getAttribute('data-theme') === 'dark' ? '☀️' : '🌙';

    toggle.addEventListener('click', function () {
      var next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', next);
      localStorage.setItem('theme', next);
      icon.textContent = next === 'dark' ? '☀️' : '🌙';
    });
  }

  var form = document.getElementById('survey-form');
  if (!form) return;

  form.addEventListener('submit', function (e) {
    var valid = true;

    document.querySelectorAll('.question-block[data-required="true"][data-type="checkbox"]').forEach(function (block) {
      var checked = block.querySelectorAll('input[type="checkbox"]:checked');
      var errorEl = block.querySelector('.error-text');

      if (checked.length === 0) {
        valid = false;
        block.classList.add('has-error');
        if (!errorEl) {
          var span = document.createElement('span');
          span.className = 'error-text';
          span.textContent = 'Выберите хотя бы один вариант.';
          block.appendChild(span);
        }
      } else {
        block.classList.remove('has-error');
        if (errorEl) errorEl.remove();
      }
    });

    if (!valid) {
      e.preventDefault();
      var firstError = document.querySelector('.question-block.has-error');
      if (firstError) firstError.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  });
});
