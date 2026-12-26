"""The homepage Playground section (FG-3). Rendered only while release.json › features › playground is on.

Mirrors the app's Playground as built at `2ea832e` (PlaygroundCatalog and its translations, 2026-12-25; frozen design revision 6.2): the home with "Start here" and
seven features, and each lesson's introduction. Recheck all of it against the signed candidate.
"""

def _ic(body):
    return ('<svg class="pg-ic" viewBox="0 0 20 20" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" '
            f'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{body}</svg>')


_SPARK = _ic('<path d="M8 4.5 9.4 8.6 13.5 10 9.4 11.4 8 15.5 6.6 11.4 2.5 10 6.6 8.6z"/><path d="M15 3v3M13.5 4.5h3M15.5 14v2.4M14.3 15.2h2.4"/>')
_ARROW = '<span class="pg-arrow" aria-hidden="true"></span>'


def _use(ref):
    return f'<svg class="pg-ic is-glyph" aria-hidden="true" focusable="false"><use href="#{ref}"/></svg>'


def _box(label, body, cls=''):
    return f'<div class="pg-mini {cls}"><p class="pg-lb">{label}</p>{body}</div>'


def _shot(n):
    return f'<div class="pg-shot" translate="no"><b>{n}</b><i></i><i></i></div>'


# The lesson's own sample: revenue and costs, January to June (PlaygroundFixtures.csvText)
_SALES = ((120, 80), (135, 82), (150, 90), (162, 95), (171, 99), (190, 104))
_BARS = ''.join(f'<rect x="{6 + i * 19 + j * 7}" y="{66 - v * .3:g}" width="6" height="{v * .3:g}" rx="1.5"{" opacity=\".45\"" if j else ""}/>'
                for i, row in enumerate(_SALES) for j, v in enumerate(row))

# id, icon, feature, card text, lesson title, what it shows, seconds, steps, picture
LESSONS = [
    ('smart-paste', _use('icon-smartpaste'), 'Smart Paste', 'Paste what you copied in the form you need.',
     'Paste it clean', 'Paste text from the web without its fonts, colors and links.', 30,
     ['Copy the text on the web page', 'Click in Notes and open Smart Paste', 'Choose Paste Plain'],
     _box('Before', '<p class="pg-styled">Team offsite · Friday 14:00</p>') + _ARROW
     + _box('After', '<p>Team offsite · Friday 14:00</p>')),
    ('lens', _use('icon-lens'), 'Lens', 'Actions for where you are: insert text, file and folder tools.',
     'Insert today’s date', 'Put the date, a UUID or a recent copy right at the cursor.', 20,
     ['Click after “Date:” and open Lens', 'Choose Date &amp; Time', 'Choose Insert Date'],
     _box('Before', '<p>Date:<i class="pg-caret"></i></p>') + _ARROW + _box('After', '<p>Date: November 9, 2026</p>')),
    ('history', _ic('<rect x="3" y="6" width="9.5" height="11" rx="2"/><path d="M7 6V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2h-2.5"/>'),
     'Clipboard History', 'Everything you copied, searchable.',
     'Get back an earlier copy', 'Find something you copied a while ago and use it again.', 30,
     ['Open Clipboard History', 'Search for the order number', 'Copy it', 'Paste it into the form'],
     _box('Clipboard History', '<p class="pg-find" translate="no"><bdi>4821</bdi></p><p translate="no"><b><bdi>A-4821</bdi></b></p>') + _ARROW
     + _box('Order number', '<p translate="no"><bdi>A-4821</bdi></p>')),
    ('compare', _ic('<rect x="3" y="3" width="14" height="14" rx="3"/><path d="M6.5 8h7M11.5 6l2 2-2 2M13.5 12.5h-7M8.5 10.5l-2 2 2 2"/>'),
     'Compare', 'See exactly what changed between two versions.',
     'What changed?', 'Copy two versions of a text and see exactly what changed.', 40,
     ['Copy Draft 1 and Draft 2', 'Open Smart Paste', 'Choose Compare with Previous Copy'],
     '<div class="pg-mini pg-wide"><p class="pg-diff">The launch review is on <del>Monday</del> <ins>Tuesday</ins> at '
     '<del>10:00</del> <ins>12:00</ins> in Room 4.</p></div>'),
    ('quick-visuals', _ic('<path d="M3 17h14"/><path d="M5.5 14v-4M10 14V5M14.5 14V8" stroke-width="2.6"/>'),
     'Quick Visuals', 'Turn a table or CSV file into a chart.',
     'CSV → chart → paste', 'Turn a spreadsheet file into a chart and drop it into a chat.', 45,
     ['Copy the CSV file', 'Open Smart Paste in the chat', 'Choose Chart', 'Copy the chart image', 'Paste it into the chat'],
     '<pre class="pg-mini pg-csv" translate="no" dir="ltr">Month,Revenue,Costs\nJan,120,80\nFeb,135,82\nMar,150,90\n…</pre>' + _ARROW
     + f'<div class="pg-mini pg-chart" dir="ltr"><svg viewBox="0 0 120 70" aria-hidden="true">{_BARS}<path d="M4 66.5h112"/></svg></div>'),
    ('capture-stack', _ic('<path d="M10 3 3 6.8l7 3.8 7-3.8z"/><path d="m3 10.2 7 3.8 7-3.8M3 13.6l7 3.8 7-3.8"/>'),
     'Capture Stack', 'Several screenshots, sent as one image.',
     'Several screenshots, one image', 'Capture a few screenshots and send them as one image.', 40,
     ['Take a screenshot of Step 1', 'Capture Step 2 and Step 3 too', 'Click the message field and open Smart Paste', 'Choose Paste Combined'],
     f'<div class="pg-shots">{_shot(1)}{_shot(2)}{_shot(3)}</div>' + _ARROW + f'<div class="pg-shots is-one">{_shot(1)}{_shot(2)}{_shot(3)}</div>'),
    ('organize-folder', _ic('<path d="M3 7V6a1.8 1.8 0 0 1 1.8-1.8h3L9.6 6h5.6A1.8 1.8 0 0 1 17 7.8V9M3 7v7.2A1.8 1.8 0 0 0 4.8 16H9"/><circle cx="14" cy="14" r="2"/><path d="M14 10.6v1.2M14 16.2v1.2M10.6 14h1.2M16.2 14h1.2"/>'),
     'Organize Folder', 'Tidy a messy folder by kind, with a preview first.',
     'Tidy a folder', 'Sort a messy folder into subfolders by kind, with a preview first.', 40,
     ['Open Lens in the folder', 'Choose Organize Folder…', 'Check the preview, then move the files'],
     '<div class="pg-mini pg-files" aria-hidden="true">' + ''.join(f'<i class="k{k}"></i>' for k in (1, 2, 3, 1, 4, 2, 3, 1)) + '</div>' + _ARROW
     + '<div class="pg-mini pg-dirs"><p>Images</p><p>PDFs</p><p>Spreadsheets</p></div>'),
]

START = ('smart-paste', 'compare', 'quick-visuals')


def html():
    by = {x[0]: x for x in LESSONS}
    steps = ''.join(f'<li>{by[i][4]}</li>' for i in START)
    cards = ''.join(
        f'<li><button type="button" class="pg-card" data-pg-open="{i}">{ic}<span class="pg-tx"><b>{name}</b><span>{what}</span></span></button></li>'
        for i, ic, name, what, *_ in LESSONS)
    panes = ''.join(
        f'<div class="pg-lesson" data-pg-lesson="{i}" hidden><div class="pg-lh">{ic}<div><h3 tabindex="-1">{title}</h3><p>{shows}</p></div>'
        f'<p class="pg-meta"><span>{name}</span><span>≈ {sec} s</span><span>Free</span></p></div>'
        f'<div class="pg-intro"><div class="pg-prev">{pic}</div><div class="pg-do"><p class="pg-lb">You’ll do this</p>'
        f'<ol>{"".join(f"<li>{s}</li>" for s in do)}</ol>'
        f'<button type="button" class="pg-btn" data-pg-open="{LESSONS[(n + 1) % len(LESSONS)][0]}">Next lesson</button></div></div></div>'
        for n, (i, ic, name, _, title, shows, sec, do, pic) in enumerate(LESSONS))
    return (
        '<section class="work pg" id="playground" aria-labelledby="pg-heading"><div class="container">'
        '<div class="section-head center"><p class="pillar-tag">Playground</p><h2 id="pg-heading">Learn it by doing.</h2>'
        '<p class="section-intro">Playground is a window inside Cliptika with seven short lessons. Practice with sample content, '
        'then use it everywhere.</p></div>'
        '<div class="pg-win" data-pg role="group" aria-label="Playground preview">'
        '<div class="pg-bar"><span class="pg-dots" aria-hidden="true"><i></i><i></i><i></i></span>'
        '<button type="button" class="pg-back" data-pg-back hidden>All Topics</button><p class="pg-title" data-pg-title>Cliptika Playground</p></div>'
        '<div class="pg-home" data-pg-home>'
        f'<div class="pg-rec">{_SPARK}<div class="pg-tx"><h3>New to Cliptika? Start here</h3><p>Three short lessons, about 2 minutes.</p>'
        f'<ol>{steps}</ol></div><button type="button" class="pg-btn" data-pg-open="smart-paste">Start</button></div>'
        '<div class="pg-sec"><h3>Learn by feature</h3><p>Each lesson takes under a minute. Any one, in any order.</p></div>'
        f'<ul class="pg-grid">{cards}</ul></div>{panes}</div>'
        '<p class="sc-note">A preview with sample content. In the app you do every step yourself, and your clipboard, files and free '
        'uses stay as they are.</p></div></section>')
