// Pinterest's phone app ignores the image in web "pin create" links.
// On phones: buttons with data-pin-page open that live pin on Pinterest (app opens with a big Save button).
// Buttons without a live pin yet are hidden on phones, so nobody lands on an empty Pinterest screen.
(function () {
  if (!/iPhone|iPad|iPod|Android/i.test(navigator.userAgent)) return;
  document.querySelectorAll('.pin-btn').forEach(function (a) {
    var live = a.getAttribute('data-pin-page');
    if (live) { a.setAttribute('href', live); return; }
    a.style.display = 'none';
    var p = a.closest('.pin-save'); if (p) p.style.display = 'none';
  });
  document.querySelectorAll('.pin-box > p').forEach(function (p) {
    p.textContent = 'Open the Pinterest app and search Little Learning Shelf to save these pins to your board.';
  });
})();
