/* Fix Text Direction demo (smart-paste.html). Sample text only: never reads or writes the clipboard.
   The After strings are the macOS app's own output (HaloTextDirectionFixer), copied verbatim, so the page shows exactly
   what Cliptika pastes. Both boxes use dir="auto", like a field that follows the text's own direction, so the browser's
   real Unicode bidi rendering is what you see. */
(function () {
  'use strict';
  var root = document.querySelector('[data-xtd]');
  if (!root) return;
  var EXAMPLES = [
    { input: 'Cliptika היא אפליקציה.', suggested: true,
      out: { auto: '‏Cliptika היא אפליקציה.', rtl: '‏Cliptika היא אפליקציה.', ltr: '‎Cliptika היא אפליקציה.' },
      cap: 'It starts with an English word, so many apps lay it out left to right. Auto Detect sets it right to left.' },
    { input: 'אני עובד עם .NET וגם עם C++ בגרסה 8.0', suggested: true,
      out: { auto: '‏אני עובד עם ‎.NET וגם עם C++‎ בגרסה 8.0', rtl: '‏אני עובד עם ‎.NET וגם עם C++‎ בגרסה 8.0', ltr: '‎אני עובד עם .NET וגם עם C++ בגרסה 8.0' },
      cap: 'Next to Hebrew, .NET and C++ turn into NET. and ++C. Auto Detect keeps them intact.' },
    { input: 'נפגשים ב-Zoom מחר בשעה 10:00.', suggested: false,
      out: { auto: '‏נפגשים ב-Zoom מחר בשעה 10:00.', rtl: '‏נפגשים ב-Zoom מחר בשעה 10:00.', ltr: '‎נפגשים ב-Zoom מחר בשעה 10:00.' },
      cap: 'Nothing here is likely to display wrongly, so Smart Paste doesn’t suggest it. You can still choose it.' }
  ];
  var MODE_CAP = { rtl: 'Right to Left: the line is laid out right to left.', ltr: 'Left to Right: the line is laid out left to right.' };
  var ex = 0, mode = 'auto';
  var before = root.querySelector('[data-xtd-before]'), after = root.querySelector('[data-xtd-after]');
  var cap = root.querySelector('[data-xtd-cap]'), sug = root.querySelector('[data-xtd-sug]');
  var exButtons = root.querySelectorAll('[data-xtd-ex]'), modeButtons = root.querySelectorAll('[data-xtd-mode]');

  function render() {
    var e = EXAMPLES[ex];
    before.textContent = e.input;
    after.textContent = e.out[mode];
    cap.textContent = mode === 'auto' ? e.cap : MODE_CAP[mode];
    sug.hidden = !e.suggested;
    exButtons.forEach(function (b) { b.setAttribute('aria-pressed', String(Number(b.getAttribute('data-xtd-ex')) === ex)); });
    modeButtons.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-xtd-mode') === mode)); });
  }
  exButtons.forEach(function (b) { b.addEventListener('click', function () { ex = Number(b.getAttribute('data-xtd-ex')); mode = 'auto'; render(); }); });
  modeButtons.forEach(function (b) { b.addEventListener('click', function () { mode = b.getAttribute('data-xtd-mode'); render(); }); });
  render();
})();
