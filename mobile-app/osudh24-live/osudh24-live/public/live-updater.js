(function () {
  var currentVersion = null;
  var checking = false;
  var reloading = false;

  function showUpdateBanner() {
    if (document.getElementById('osudh-live-toast')) return;
    var el = document.createElement('div');
    el.id = 'osudh-live-toast';
    el.style.cssText = [
      'position:fixed',
      'left:50%',
      'bottom:22px',
      'transform:translateX(-50%)',
      'background:#0f2952',
      'color:#ffffff',
      'font-family:system-ui,-apple-system,sans-serif',
      'font-size:13px',
      'font-weight:600',
      'padding:10px 16px',
      'border-radius:999px',
      'box-shadow:0 8px 24px rgba(15,41,82,0.28)',
      'z-index:999999',
      'display:flex',
      'align-items:center',
      'gap:8px',
      'letter-spacing:0.01em',
      'white-space:nowrap'
    ].join(';');
    el.innerHTML = '<span style="width:8px;height:8px;border-radius:999px;background:#f97316;display:inline-block;"></span>Updating Osudh24...';
    (document.body || document.documentElement).appendChild(el);
  }

  function buildReloadUrl(ver) {
    var u = new URL(window.location.href);
    u.searchParams.set('v', ver);
    return u.toString();
  }

  function checkForUpdate() {
    if (checking || reloading || window.location.protocol === 'file:') return;
    checking = true;
    fetch('/version.json?t=' + Date.now(), {
      method: 'GET',
      cache: 'no-store',
      headers: { 'Cache-Control': 'no-cache' }
    })
      .then(function (r) {
        if (!r.ok) return null;
        return r.json();
      })
      .then(function (data) {
        if (!data || !data.version) return;
        if (!currentVersion) {
          currentVersion = data.version;
          try {
            window.sessionStorage.setItem('osudh_live_ver', currentVersion);
          } catch (_) {}
          return;
        }
        if (data.version !== currentVersion) {
          reloading = true;
          showUpdateBanner();
          setTimeout(function () {
            window.location.replace(buildReloadUrl(data.version));
          }, 350);
        }
      })
      .catch(function () {})
      .finally(function () {
        checking = false;
      });
  }

  window.__osudhCheckUpdate = checkForUpdate;
  window.addEventListener('DOMContentLoaded', checkForUpdate);
  window.addEventListener('focus', checkForUpdate);
  document.addEventListener('visibilitychange', function () {
    if (!document.hidden) checkForUpdate();
  });
  setInterval(function () {
    if (!document.hidden) checkForUpdate();
  }, 25000);
})();
