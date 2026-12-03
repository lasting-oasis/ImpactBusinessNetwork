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
from calc import money, separately, split_dollars, tier_services  # noqa: E402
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


def icon(name):
    return f'<svg class="ico" aria-hidden="true"><use href="#i-{name}"/></svg>'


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


def draft_note(draft):
    if not draft:
        return ""
    return (
        '<div class="draft-note" id="draft-note"><p class="wrap"><b>Draft page.</b> The network has not opened yet, '
        "and the prices, percentages and terms shown here are placeholders.</p></div>"
    )


def first_job():
    """The job the hero scene opens with, as the line written under it."""
    names = {m[0]: f"{m[1]} {m[2]}" for m in D.MEMBERS}
    return esc(D.SAY["sent"].replace("{from}", names[D.STORY["from"]]).replace("{to}", names[D.STORY["to"]]))


def network_script():
    """The hero scene's code. It goes into a script tag as it is, so it must not be able to end one."""
    code = (HERE / "network.js").read_text(encoding="utf-8").strip()
    assert "{{" not in code and "</script" not in code.lower()
    return code


def steps():
    return "\n".join(
        f'        <li><span class="flow-ico">{icon(ico)}</span><h3>{esc(title)}</h3><p>{esc(detail)}</p></li>'
        for ico, (title, detail) in zip(STEP_ICONS, D.COUNT_STEPS)
    )


def facts(rows):
    return "\n".join(f"      <li><b>{esc(title)}</b><span>{esc(detail)}</span></li>" for title, detail in rows)


def terms(tag):
    return "\n".join(
        f'      <li><b>{esc(title)}{"" if confirmed else tag}</b><span>{esc(detail)}</span></li>'
        for title, detail, confirmed in D.TERMS
    )


def statement():
    tiers = {t[0]: t for t in D.TIERS}
    _, plan, price, _, _ = tiers[D.STATEMENT["plan"]]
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
          <p class="slip-sub">On the {esc(plan)} plan</p>
        </div>
        <ul class="rows st-rows">
{rows}
        </ul>
        <dl class="slip-tot">
          <div><dt>You paid</dt><dd>{money(price)}</dd></div>
          <div><dt>The network brought in</dt><dd>{money(sum(j[2] for j in jobs))}</dd></div>
          <div class="lesser"><dt>New customers</dt><dd id="st-new">{len(jobs)}</dd></div>
        </dl>
        <p class="small">An invented month, to show what a statement looks like. It is not a promise of results.</p>
      </div>"""


def tier_cards(tag):
    monthly = {m[0]: m for m in D.MONTHLY}
    free = "\n".join(f"          <li>{esc(line)}</li>" for line in D.FREE_GETS)
    out = [f"""      <li class="tier free" id="plan-free">
        <h3 class="d">Member</h3>
        <p class="tier-for">For every local business, with a plan or without.</p>
        <p class="tier-pr d">Free</p>
        <p class="tier-plus">What you get:</p>
        <ul class="tier-gets">
{free}
        </ul>
        <a class="btn y" href="#join" data-choose="free">Join free</a>
      </li>"""]
    before = None
    for key, name, price, adds, pitch in D.TIERS:
        ids = tier_services(D.TIERS, key)
        gets = "\n".join(
            f'          <li><a href="{attr(D.SOLUTIONS_URL)}#m{i}">{esc(monthly[i][1])}</a><span>{esc(monthly[i][4])}</span></li>'
            for i in adds
        )
        plus = "Every month:" if before is None else f"Everything in {esc(before)}, plus:"
        out.append(f"""      <li class="tier" id="plan-{key}">
        <h3 class="d">{esc(name)}</h3>
        <p class="tier-for">{esc(pitch)}</p>
        <p class="tier-pr d">{money(price)} <small>a month</small>{tag}</p>
        <p class="tier-sep">Bought one by one: from {money(separately(ids, D.MONTHLY))} a month</p>
        <span class="dots" aria-hidden="true">{"<i></i>" * len(ids)}</span>
        <p class="tier-plus">{plus}</p>
        <ul class="tier-gets">
{gets}
        </ul>
        <a class="btn" href="#join" data-choose="{key}">Choose {esc(name)}</a>
      </li>""")
        before = name
    return "\n".join(out)


def tabs():
    return "\n".join(
        f'          <button class="tab" type="button" data-split="{key}" aria-pressed="{"true" if n == 0 else "false"}" '
        f'aria-controls="split-{key}">{esc(name)}</button>'
        for n, (key, name, *_) in enumerate(D.TIERS)
    )


def bills(tag):
    shares = [row[2] for row in D.SPLIT]
    out = []
    for key, name, price, _, _ in D.TIERS:
        amounts = split_dollars(price, shares)
        bar = "".join(f'<i class="s{n}" style="flex:{share}"></i>' for n, share in enumerate(shares, 1))
        rows = "\n".join(
            f'          <li data-part="{part}" data-amount="{amount}"><i class="key s{n}" aria-hidden="true"></i>'
            f'<span class="nm">{esc(label)}<small>{esc(pays_for)}</small></span>'
            f'<span class="pc">{share}%</span><b class="pr">{money(amount)}</b></li>'
            for n, ((part, label, share, pays_for), amount) in enumerate(zip(D.SPLIT, amounts), 1)
        )
        out.append(f"""        <div class="slip bill" id="split-{key}" data-price="{price}">
          <div class="slip-head">
            <h3 class="d">{esc(name)}</h3>
            <p class="slip-sub">{money(price)} a month{tag}</p>
          </div>
          <div class="bar" aria-hidden="true">{bar}</div>
          <ul class="rows bill-rows">
{rows}
          </ul>
        </div>""")
    return "\n".join(out)


def cut():
    return "\n".join(f"            <li><s>{esc(line)}</s></li>" for line in D.CUT)


def instead():
    return "\n".join(f"            <li><b>{esc(title)}</b><span>{esc(detail)}</span></li>" for title, detail in D.INSTEAD)


def fund_lede(tag):
    share = {row[0]: row[2] for row in D.SPLIT}["newcomers"]
    return (
        f"{share} cents of every plan dollar goes into a fund for businesses that can’t pay yet. "
        f'It covers a <a href="{attr(D.SOLUTIONS_URL)}#b5">Launch Kit</a> and the first months of a plan, '
        f"paid in work and never in cash. We publish the totals here every month.{tag}"
    )


def fund_asof():
    line = f"As of {D.AS_OF}."
    if D.FUND["in"] == 0 and D.FUND["starts"] == 0:
        line += " The network hasn’t opened yet, so both are zero."
    return line


def wants():
    def row(value, label, note, items, go, done, checked=False):
        return (
            f'          <label class="want" for="want-{value}"><input type="radio" name="want" id="want-{value}" '
            f'value="{value}" data-items="{items}" data-go="{attr(go)}" data-done="{attr(done)}"'
            f'{" checked" if checked else ""}><span>{esc(label)}</span>{f"<small>{esc(note)}</small>" if note else ""}</label>'
        )

    out = [row("free", "Join free", "No cost", "", "Join free", "You asked to join", True)]
    for key, name, price, _, _ in D.TIERS:
        items = ",".join(f"M{i}" for i in tier_services(D.TIERS, key))
        out.append(row(key, f"{name} plan", f"{money(price)} a month", items,
                       f"Ask for the {name} plan", f"You asked for the {name} plan"))
    out.append(row("sponsor", "Sponsor a newcomer", "", "", "Sponsor a newcomer", "You asked to sponsor a newcomer"))
    return "\n".join(out)


def options(lines):
    return "\n".join(f"              <option>{esc(line)}</option>" for line in lines)


def render(local_font=None, relay=None, draft=None, local_three=None):
    """The whole page as a string. relay and draft default to the values in data.py."""
    relay = D.RELAY_URL if relay is None else relay
    draft = D.DRAFT if draft is None else draft
    tag = '<span class="draft">Draft</span>' if draft else ""
    demo = "" if relay else '      <p class="demo" id="join-demo"><b>This form is a demo.</b> Nothing is sent yet.</p>'
    three = pathlib.Path(local_three).resolve().as_uri() if local_three else THREE_URL

    page = (HERE / "shell.html").read_text(encoding="utf-8")
    for key, value in {
        "{{FONTS}}": fonts(local_font),
        "{{DRAFT_NOTE}}": draft_note(draft),
        "{{NET_LINKS}}": links_svg(D.MEMBERS, D.LINKS),
        "{{TAGS}}": tags_html(D.MEMBERS),
        "{{NET_DATA}}": scene_json(D.MEMBERS, D.LINKS, D.STORY, D.SAY),
        "{{NET_LOG}}": first_job(),
        "{{STEPS}}": steps(),
        "{{STATEMENT}}": statement(),
        "{{RULES}}": facts(D.RULES),
        "{{TIERS}}": tier_cards(tag),
        "{{TERMS}}": terms(tag),
        "{{TABS}}": tabs(),
        "{{BILLS}}": bills(tag),
        "{{CUT}}": cut(),
        "{{INSTEAD}}": instead(),
        "{{FUND_LEDE}}": fund_lede(tag),
        "{{FUND_IN}}": money(D.FUND["in"]),
        "{{FUND_STARTS}}": str(D.FUND["starts"]),
        "{{FUND_ASOF}}": fund_asof(),
        "{{JOIN_DEMO}}": demo,
        "{{RELAY_URL}}": attr(relay),
        "{{WANTS}}": wants(),
        "{{TRADES}}": options(D.TRADES),
        "{{HEARD}}": options(D.HEARD),
        "{{SOLUTIONS_URL}}": attr(D.SOLUTIONS_URL),
        "{{SITE_URL}}": attr(D.SITE_URL),
        "{{AS_OF}}": D.AS_OF,
        "{{SOLUTIONS_AS_OF}}": D.SOLUTIONS_AS_OF,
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
    prices = ", ".join(f"{t[1]} {money(t[2])}" for t in D.TIERS)
    print(
        f"{out / 'index.html'}: {len(page):,} bytes; plans: {prices}; "
        f"{'draft marks on' if D.DRAFT else 'numbers confirmed'}; "
        f"{'join form posts to ' + D.RELAY_URL if D.RELAY_URL else 'join form in demo mode'}"
    )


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
