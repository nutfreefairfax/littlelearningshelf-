// On phones, Pinterest's app ignores the image in web "pin create" links.
// So on phones we open the phone's share menu with the pin image attached instead.
(function () {
  var mobile = /iPhone|iPad|iPod|Android/i.test(navigator.userAgent);
  if (!mobile || !navigator.canShare) return;
  var files = {};
  document.querySelectorAll('.pin-btn[data-img]').forEach(function (a) {
    var src = a.getAttribute('data-img');
    if (!files[src]) {
      files[src] = 'loading';
      fetch(src).then(function (r) { return r.blob(); }).then(function (b) {
        files[src] = new File([b], src.split('/').pop(), { type: 'image/png' });
      }).catch(function () { delete files[src]; });
    }
    a.addEventListener('click', function (ev) {
      var f = files[src];
      if (!(f instanceof File)) return;
      var data = { files: [f], title: document.title, text: a.getAttribute('data-desc') + ' ' + location.href.split('#')[0] };
      if (!navigator.canShare(data)) return;
      ev.preventDefault();
      navigator.share(data).catch(function () {});
    });
  });
})();
