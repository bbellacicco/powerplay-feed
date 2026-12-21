/* Powerplay Sports Minute sponsor, by month (Toronto time). Each line: the first day it starts, the name, the logo.
   The newest line whose date has arrived wins. The daily Sports Minute task reads this list too, for the spoken
   "presented by" line and the social post, so change it here and everything follows. */
window.PP_MINUTE_SPONSORS = [
  { from: '2026-01-01', name: 'St. Clair College Alumni', logo: 'logos/st-clair-alumni.png' },
  { from: '2027-01-01', name: 'Unifor Local 444',         logo: 'logos/unifor-444.png' },
  { from: '2027-02-01', name: 'Unifor Local 2458',        logo: 'logos/unifor-2458.png' },
  { from: '2027-03-01', name: "The D'Amore Group",        logo: 'logos/damore-group.png' },
  { from: '2027-04-01', name: 'Rosati Group',             logo: 'logos/rosati-group.png' }
];
(function () {
  var BASE = 'https://bbellacicco.github.io/powerplay-feed/';
  var today = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Toronto', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
  var cur = null; PP_MINUTE_SPONSORS.forEach(function (s) { if (s.from <= today) cur = s; });
  window.PP_MINUTE_SPONSOR = cur;
  function apply() {
    if (!cur) return;
    [].forEach.call(document.querySelectorAll('.mspon'), function (sp) {
      var img = sp.querySelector('img');
      if (img) { img.src = BASE + cur.logo; img.alt = ''; }
      var n = sp.lastChild; if (n && n.nodeType === 3) n.nodeValue = ' ' + cur.name;
      else sp.appendChild(document.createTextNode(' ' + cur.name));
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', apply); else apply();
})();
