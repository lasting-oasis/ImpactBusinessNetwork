#!/usr/bin/env python3
"""Build the Impact Business Network page from data.py and shell.html.

Usage: python3 -I build.py <out_dir> [--local-font <woff2>] [--local-three <three.min.js>]

Both options are for preview builds only. --local-font embeds the font file, and --local-three
points the page at a copy of the 3D library on this machine, so the page renders offline.
The published build links the font from Google Fonts and loads three.js r128 from the same
address the Solutions site uses.
"""
import base64
import html
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data as D  # noqa: E402
from scene import links_svg, scene_json, tags_html  # noqa: E402

STEP_ICONS = ["reach", "done", "slip"]
# The hero scene is drawn with three.js r128, loaded exactly as the Solutions site loads it.
THREE_URL = "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"


def typo(s):
    return s.replace("'", "’")


def esc(s):
    return html.escape(typo(s), quote=False)


def attr(s):
    return html.escape(s, quote=True)


def money(n):
    return "$" + format(n, ",")


def icon(name):
    return f'<svg class="ico" aria-hidden="true"><use href="#i-{name}"/></svg>'


def mark(key):
    """The pill that says what state a thing is in. Dashed for anything planned, solid for what exists today.

    key is one of data.MARKS, or "preview" for the joining form before enrollment exists. Empty gives no pill.
    """
    if not key:
        return ""
    words = "Preview" if key == "preview" else D.MARKS[key]
    return f'<i class="mark{" now" if key == "now" else ""}" data-mark="{key}">{esc(words)}</i>'


def planned():
    """The three planned states, as they are named in a sentence."""
    return f'{D.MARKS["soon"]}, {D.MARKS["dev"]} or {D.MARKS["off"]}'


def fonts(local_font):
    if local_font:
        b64 = base64.b64encode(pathlib.Path(local_font).read_bytes()).decode("ascii")
        return (
            '<style>@font-face{font-family:"Bricolage Grotesque";font-style:normal;font-display:block;'
            f'font-weight:200 800;font-stretch:75% 100%;src:url(data:font/woff2;base64,{b64}) format("woff2-variations")}}</style>'
        )
    return (
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:'
        'opsz,wdth,wght@12..96,75..100,200..800&amp;display=swap">'
    )


def notice(is_open):
    """The strip under the header: whether the network has opened, and what is available today."""
    solutions = f'<a href="{attr(D.SOLUTIONS_URL)}">Impact Business Solutions</a>'
    if is_open:
        words = (f"<b>Enrollment is open.</b> Anything marked {planned()} is planned and not available. "
                 f"{D.MARKS['now']}: joining the network, and {solutions}.")
    else:
        words = (f"<b>The network has not opened yet.</b> Anything marked {planned()} is planned, "
                 f"and the joining form is a preview. {D.MARKS['now']}: {solutions}.")
    return f'<div class="notice" id="notice"><p class="wrap">{words}</p></div>'


def first_job():
    """The job the hero scene opens with, as the line written under it."""
    names = {m[0]: f"{m[1]} {m[2]}" for m in D.MEMBERS}
    return esc(D.SAY["sent"].replace("{from}", names[D.STORY["from"]]).replace("{to}", names[D.STORY["to"]]))


def network_script():
    """The hero scene's code. It goes into a script tag as it is, so it must not be able to end one."""
    code = (HERE / "network.js").read_text(encoding="utf-8").strip()
    assert "{{" not in code and "</script" not in code.lower()
    return code


def facts(rows):
    """A title, a sentence and, for a planned item, its mark. Rows are (title, detail) or (title, detail, mark)."""
    return "\n".join(
        f"      <li><b>{esc(row[0])}</b><span>{esc(row[1])}</span>{mark(row[2]) if len(row) > 2 else ''}</li>"
        for row in rows
    )


def shelves():
    return "\n".join(
        f'      <li class="shelf"><h3 class="d">{esc(title)}</h3><p>{esc(detail)}</p>{mark(state)}</li>'
        for title, detail, state in D.SHELVES
    )


def levels():
    out = []
    for key, name, promise, detail, price, state in D.LEVELS:
        out.append(f"""      <li class="tier{'' if state == 'soon' else ' later'}" id="level-{key}">
        <h3 class="d">{esc(name)}</h3>
        <p class="tier-for">{esc(promise)}</p>
        <p class="tier-pr d">{esc(price)}</p>
        <p class="tier-what">{esc(detail)}</p>
        {mark(state)}
      </li>""")
    return "\n".join(out)


def steps():
    return "\n".join(
        f'        <li><span class="flow-ico">{icon(ico)}</span><h3>{esc(title)}</h3><p>{esc(detail)}</p></li>'
        for ico, (title, detail) in zip(STEP_ICONS, D.COUNT_STEPS)
    )


def statement():
    level = {row[0]: row for row in D.LEVELS}[D.STATEMENT["level"]]
    jobs = D.STATEMENT["jobs"]
    rows = "\n".join(
        f'          <li data-paid="{paid}"><span class="nm">{esc(job)}<small>{esc(came_by)}</small></span>'
        f'<span class="how">{esc(proof)}</span><b class="pr">{money(paid)}</b></li>'
        for came_by, job, paid, proof in jobs
    )
    return f"""      <div class="slip" id="statement">
        <div class="slip-head">
          <h3 class="d">Your month</h3>
          <span class="saved">Example</span>
          <p class="slip-sub">On {esc(level[1])}, the free level</p>
        </div>
        <ul class="rows st-rows">
{rows}
        </ul>
        <dl class="slip-tot">
          <div><dt>You paid</dt><dd id="st-paid">{money(D.STATEMENT["paid"])}</dd></div>
          <div><dt>The network brought in</dt><dd id="st-in">{money(sum(j[2] for j in jobs))}</dd></div>
          <div class="lesser"><dt>New customers</dt><dd id="st-new">{len(jobs)}</dd></div>
        </dl>
        <p class="small">An illustration only. This month is invented to show what a statement looks like. It is not a result, and it is not a promise of results.</p>
      </div>"""


def fund_asof():
    line = f"As of {D.AS_OF}."
    if D.FUND["in"] == 0 and D.FUND["starts"] == 0:
        line += " The fund is not active, so both are zero."
    return line + " It takes no money and makes no awards until its rules and its financial arrangements are approved."


def chips(lines):
    return "\n".join(f"          <li>{esc(line)}</li>" for line in lines)


def boxes(prefix, rows):
    """One tick box per choice. None starts ticked, and none is required."""
    return "\n".join(
        f'          <label class="want" for="{prefix}-{key}"><input type="checkbox" id="{prefix}-{key}" value="{key}">'
        f"<span>{esc(label)}</span></label>"
        for key, label in rows
    )


def options(lines):
    return "\n".join(f"              <option>{esc(line)}</option>" for line in lines)


def join_head(is_open):
    if is_open:
        return (
            '      <div class="band-head" id="join-head">\n'
            '        <h2 class="d">Join the network</h2>\n'
            "        <p>Tell us about your business. We’ll get in touch to confirm your membership.</p>\n"
            "      </div>"
        )
    return (
        '      <div class="band-head" id="join-head">\n'
        '        <h2 class="d">Joining the network</h2>\n'
        f"        {mark('preview')}\n"
        "        <p>This is how joining will work once enrollment opens.</p>\n"
        "      </div>\n"
        '      <p class="demo" id="join-preview"><b>Enrollment is not open yet.</b> This form is a preview. '
        "Nothing you type is sent or saved, and trying it does not make you a member.</p>"
    )


def render(local_font=None, relay=None, local_three=None):
    """The whole page as a string.

    relay defaults to data.RELAY_URL. With no relay there is no enrollment, and the page says so everywhere:
    the notice, the buttons that lead to the form, the form's heading and what the form does.
    """
    relay = D.RELAY_URL if relay is None else relay
    is_open = bool(relay)
    three = pathlib.Path(local_three).resolve().as_uri() if local_three else THREE_URL
    used_for = "only for that and for the boxes you ticked"

    page = (HERE / "shell.html").read_text(encoding="utf-8")
    for key, value in {
        "{{FONTS}}": fonts(local_font),
        "{{NOTICE}}": notice(is_open),
        "{{HEAD_JOIN}}": "Join free" if is_open else "How to join",
        "{{HERO_JOIN}}": "Join free" if is_open else "See how joining will work",
        "{{NET_LINKS}}": links_svg(D.MEMBERS, D.LINKS),
        "{{TAGS}}": tags_html(D.MEMBERS),
        "{{NET_DATA}}": scene_json(D.MEMBERS, D.LINKS, D.STORY, D.SAY),
        "{{NET_LOG}}": first_job(),
        "{{NETWORK_GETS}}": facts(D.NETWORK),
        "{{SHELVES}}": shelves(),
        "{{LEVELS}}": levels(),
        "{{STEPS}}": steps(),
        "{{RULES}}": facts(D.RULES),
        "{{STATEMENT}}": statement(),
        "{{STAYS_FREE}}": facts(D.STAYS_FREE),
        "{{FUND_FACTS}}": facts(D.FUND_FACTS),
        "{{FUND_IN}}": money(D.FUND["in"]),
        "{{FUND_STARTS}}": str(D.FUND["starts"]),
        "{{FUND_ASOF}}": fund_asof(),
        "{{PARTNER_KINDS}}": chips(D.PARTNER_KINDS),
        "{{JOIN_HEAD}}": join_head(is_open),
        "{{RELAY_URL}}": attr(relay),
        "{{TRADES}}": options(D.TRADES),
        "{{CONSENTS}}": boxes("ok", D.CONSENTS),
        "{{WAITLISTS}}": boxes("wait", D.WAITLISTS),
        "{{JOIN_HINT}}": (
            f"By sending this, you ask us to contact you about joining the network. We use your details {used_for}."
            if is_open else
            f"In the real form, sending it asks us to contact you about joining the network. Your details would be used {used_for}."
        ),
        "{{JOIN_GO}}": "Join free" if is_open else "Try the preview",
        "{{MARK_SOON}}": mark("soon"),
        "{{MARK_OFF}}": mark("off"),
        "{{MARK_NOW}}": mark("now"),
        "{{PLANNED}}": planned(),
        "{{SOLUTIONS_URL}}": attr(D.SOLUTIONS_URL),
        "{{SITE_URL}}": attr(D.SITE_URL),
        "{{AS_OF}}": D.AS_OF,
        "{{THREE}}": attr(three),
        "{{NETWORK}}": network_script(),   # last, so nothing above can be mistaken for a placeholder inside it
    }.items():
        assert key in page, key
        page = page.replace(key, value)
    assert "{{" not in page
    return page


def build(out_dir, local_font=None, local_three=None):
    page = render(local_font, local_three=local_three)
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page, encoding="utf-8")
    form = f"enrollment open, posting to {D.RELAY_URL}" if D.RELAY_URL else "no enrollment: the joining form is a preview"
    print(f"{out / 'index.html'}: {len(page):,} bytes; {form}; {page.count('data-mark=')} planned-or-available marks")


if __name__ == "__main__":
    args = sys.argv[1:]
    local = {"--local-font": None, "--local-three": None}
    for flag in local:
        if flag in args:
            i = args.index(flag)
            if i + 1 >= len(args):
                sys.exit(__doc__)
            local[flag] = args[i + 1]
            del args[i:i + 2]
    if len(args) != 1 or args[0].startswith("--"):
        sys.exit(__doc__)
    build(args[0], local["--local-font"], local["--local-three"])
