#!/usr/bin/env python3
"""Entry point for the news-image-20261206 front page.

"Sum up 6 December's world news in one image" — a 1024x1024 newspaper
front page holding 45 verified stories (1 lead + 44 in four columns).

Standard library only: the renderer in render.py draws from embedded
bitmap glyphs and hand-encodes the PNG with zlib, so there is no Pillow
and no network anywhere in this entry. Running the file renders the page
and drops entry.png next to it (or into $MAKEFUN_OUTPUT_DIR when set).

The render is deterministic by construction: the same story data always
yields the same PNG bytes, and this script proves it to itself by
rendering twice and comparing before it writes anything.
"""

import hashlib
import os
import struct
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import render  # noqa: E402  (local module, stdlib-only renderer)

# ---------------------------------------------------------------------------
# The page content. 1 lead story + 44 column stories = 45 total.
# The wording below is the verified copy from SOURCES.md; do not edit a
# headline or body without re-checking it against its source.
# ---------------------------------------------------------------------------

LEAD_STORY = {
    "headline": "FIRING SQUAD: FORT HOOD KILLER EXECUTED",
    "body": (
        "Former Army psychiatrist Nidal Hasan was executed by firing squad at "
        "Fort Hood, Texas, on Saturday for the 2009 massacre of 13 people - "
        "the US military's first execution in 65 years, after the Supreme "
        "Court rejected last-minute appeals."
    ),
}

# Column stories, grouped by section in the order they appear on the page.
COLUMN_STORIES = [
    # USA (8)
    {"section": "USA",
     "headline": "Waltz named press secretary",
     "body": "UN Ambassador Mike Waltz starts 1 Jan, the third press secretary of Trump's second term."},
    {"section": "USA",
     "headline": "Trump in Shenzhen for APEC",
     "body": "Red-carpet welcome with cheerleaders and soldiers ahead of his third meeting with Xi"},
    {"section": "USA",
     "headline": "Trump renames peak for Wayne",
     "body": "Executive order renames San Bernardino National Forest and Santiago Peak after the"},
    {"section": "USA",
     "headline": "Trump calls midterms 'upcoming'",
     "body": "At the Reagan forum in Simi Valley, Trump warned of losing 'that election - Nov."},
    {"section": "USA",
     "headline": "Nvidia delays 10-Q filing",
     "body": "The chipmaker cited 'material weaknesses' in financial controls; shares fell 7.8% to"},
    {"section": "USA",
     "headline": "Mangione asks for 25 years",
     "body": "Lawyers for Luigi Mangione seek no more than 25 years for killing UnitedHealthcare"},
    {"section": "USA",
     "headline": "Chef dies in NYC subway attack",
     "body": "A Chinese immigrant chef died after an attack in the New York subway."},
    {"section": "USA",
     "headline": "Princeton researcher freed",
     "body": "A Chinese Princeton researcher was released from ICE detention in Virginia after a"},
    # RUSSIA & UKRAINE (7)
    {"section": "RUSSIA & UKRAINE",
     "headline": "Russian strikes kill 12",
     "body": "Overnight attacks killed at least 12 people across Ukraine."},
    {"section": "RUSSIA & UKRAINE",
     "headline": "MI6: 600,000 Russians killed",
     "body": "MI6 chief Blaise Metreweli said over 600,000 Russian troops have been killed and over"},
    {"section": "RUSSIA & UKRAINE",
     "headline": "Commander sacked over AI video",
     "body": "A Russian regiment commander was relieved for showing superiors AI-altered footage of"},
    {"section": "RUSSIA & UKRAINE",
     "headline": "Ukraine hit 40 Russian oil sites",
     "body": "Kyiv's drone forces struck 40 Russian oil and military-industrial sites in just over"},
    {"section": "RUSSIA & UKRAINE",
     "headline": "EU approves EUR 10bn aid",
     "body": "Brussels will send EUR 10bn in military equipment - drones, air defence and"},
    {"section": "RUSSIA & UKRAINE",
     "headline": "US proposes trilateral talks",
     "body": "Washington wants Ukraine, Russia and the US to meet before 25 Dec."},
    {"section": "RUSSIA & UKRAINE",
     "headline": "Russia summons UK, French envoys",
     "body": "Moscow summoned both ambassadors over an alleged forged transcript of a"},
    # CHINA (4)
    {"section": "CHINA",
     "headline": "Fujian tunnel fire kills 26",
     "body": "A semi-trailer caught fire in the Jikeng Tunnel in Ningde around 11:50pm Friday,"},
    {"section": "CHINA",
     "headline": "US warns firms over China risks",
     "body": "A joint advisory from State, Homeland Security and USTR says six recent Chinese"},
    {"section": "CHINA",
     "headline": "Beijing dismisses US advisory",
     "body": "China's Commerce Ministry called the warning 'malicious interference', insisting"},
    {"section": "CHINA",
     "headline": "Starbucks shifts China ownership",
     "body": "Some multinationals, like Starbucks, have shifted ownership of their China operations"},
    # INDONESIA (5)
    {"section": "INDONESIA",
     "headline": "Papua unrest toll now 64 dead",
     "body": "Police say 64 people were killed - 62 in Papua and two in Kendari - with 69 injured"},
    {"section": "INDONESIA",
     "headline": "Wamena cleanup under way",
     "body": "Papua's police chief joined officers, customary leaders and residents clearing debris"},
    {"section": "INDONESIA",
     "headline": "Two arrested over Kendari hoax",
     "body": "Police arrested two people for spreading the false claim that 18 Papuan students were"},
    {"section": "INDONESIA",
     "headline": "Rupiah sinks to 18,433",
     "body": "The rupiah closed at 18,433 per dollar on 3 Dec, near its record low of 18,414."},
    {"section": "INDONESIA",
     "headline": "Prabowo defends economy in Bali",
     "body": "At the New Asia Forum, the president pitched $50bn for five smart cities in Java."},
    # EUROPE (6)
    {"section": "EUROPE",
     "headline": "Spain's right wins election",
     "body": "The People's Party and Vox won 184 of 350 seats."},
    {"section": "EUROPE",
     "headline": "Sarkozy sentence upheld",
     "body": "A Paris appeals court upheld the former president's five-year prison term, EUR"},
    {"section": "EUROPE",
     "headline": "France enters recession",
     "body": "France shrank 0.2% in the third quarter and S&P cut its outlook to negative."},
    {"section": "EUROPE",
     "headline": "Greece tax site hit by hackers",
     "body": "The myAADE tax portal went offline for nearly three hours on Saturday as officials"},
    {"section": "EUROPE",
     "headline": "France to halve Russian visas",
     "body": "Foreign Minister Barrot said France will halve tourist visas issued to Russians"},
    {"section": "EUROPE",
     "headline": "Sweden gets government at last",
     "body": "The Riksdag re-elected Ulf Kristersson as prime minister, 127 votes in favour, 158"},
    # MIDDLE EAST (6)
    {"section": "MIDDLE EAST",
     "headline": "F-16 down near Hormuz",
     "body": "A US F-16 went down near the Strait of Hormuz and the pilot was rescued by a Saronic"},
    {"section": "MIDDLE EAST",
     "headline": "Iran: US bases are fair targets",
     "body": "At the Doha Forum, Iran's foreign minister said Iran targets US bases, not"},
    {"section": "MIDDLE EAST",
     "headline": "Saudis hit back at Houthis",
     "body": "After Houthi missile and drone attacks on Riyadh and Farasan port, the coalition"},
    {"section": "MIDDLE EAST",
     "headline": "Rain floods Gaza tent camps",
     "body": "Heavy rain flooded camps housing about 1.4 million displaced Palestinians."},
    {"section": "MIDDLE EAST",
     "headline": "Hezbollah turns to politics",
     "body": "Leader Naim Qassem announced a political campaign to defend the group as"},
    {"section": "MIDDLE EAST",
     "headline": "Gaza force pilot approved",
     "body": "Israel approved a pilot deployment of a Gaza stabilisation force, with Moroccan and"},
    # REST OF THE WORLD (8)
    {"section": "REST OF THE WORLD",
     "headline": "Pakistan mine attack kills 8",
     "body": "BLF militants hit Barrick's Reko Diq copper-gold mine: one Australian, two South"},
    {"section": "REST OF THE WORLD",
     "headline": "Tunisia boat sinks, 23 dead",
     "body": "A boat from Maloulch, near Mahdia, sank off Tunisia's east coast."},
    {"section": "REST OF THE WORLD",
     "headline": "Leaflets dropped over Havana",
     "body": "A small plane dropped leaflets calling for 'independence of the Cuban people'."},
    {"section": "REST OF THE WORLD",
     "headline": "Congo rebels take Luvungi",
     "body": "FRN rebels seized Luvungi in South Kivu and at least 6,000 Congolese crossed into"},
    {"section": "REST OF THE WORLD",
     "headline": "Gonzalez returns to Venezuela",
     "body": "Edmundo Gonzalez returned to Caracas after 27 months in exile in Spain, following the"},
    {"section": "REST OF THE WORLD",
     "headline": "El Nino rains kill 34 in Ecuador",
     "body": "El Nino rains killed 34 people in Ecuador."},
    {"section": "REST OF THE WORLD",
     "headline": "Bitcoin below $41,000",
     "body": "Bitcoin fell to $40,906.74, its lowest since January 2024 and about 50% down in a"},
    {"section": "REST OF THE WORLD",
     "headline": "Chelsea thrash Liverpool 3-0",
     "body": "Caicedo, Emegha and Estevao scored at Stamford Bridge and Barcola was sent off."},
]

TOTAL_STORIES = 45          # 1 lead + 44 column stories
PAGE_WIDTH, PAGE_HEIGHT = 1024, 1024
MAX_BYTES = 1024 * 1024     # make.fun entry.png limit


def _check_content():
    """Fail fast if the story list drifts from the 45-story brief."""
    count = 1 + len(COLUMN_STORIES)
    if count != TOTAL_STORIES:
        raise SystemExit(
            "expected %d stories (1 lead + %d columns), found %d"
            % (TOTAL_STORIES, TOTAL_STORIES - 1, count)
        )
    for i, story in enumerate([LEAD_STORY] + COLUMN_STORIES):
        for field in ("section", "headline", "body"):
            if field not in story:
                # The lead story has no section label; only it may skip it.
                if story is LEAD_STORY and field == "section":
                    continue
                raise SystemExit("story %d is missing field %r" % (i, field))
        if not story["headline"].strip() or not story["body"].strip():
            raise SystemExit("story %d has an empty headline or body" % i)
    # A story count alone would not catch a whole section going missing,
    # so also require every planned section to be present in order.
    seen_sections = []
    for story in COLUMN_STORIES:
        if story["section"] not in seen_sections:
            seen_sections.append(story["section"])
    expected_sections = ["USA", "RUSSIA & UKRAINE", "CHINA", "INDONESIA",
                         "EUROPE", "MIDDLE EAST", "REST OF THE WORLD"]
    if seen_sections != expected_sections:
        raise SystemExit("section order/content drifted: %r" % (seen_sections,))


def _read_png_size(png_bytes):
    """Return (width, height) from a PNG's IHDR, rejecting non-PNG input."""
    if png_bytes[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("bytes are not a PNG")
    return struct.unpack(">II", png_bytes[16:24])


def _output_dir():
    """$MAKEFUN_OUTPUT_DIR wins; otherwise the directory of this file."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or _HERE


def build_png():
    """Render the page twice and return the bytes, proving determinism.

    Rendering twice and comparing hashes is cheap insurance: if the
    renderer ever picked up nondeterministic state (dict ordering, time,
    random), the two runs would diverge and we would refuse to write.
    """
    first, body_max, head_max, overflow = render.render_page(
        LEAD_STORY, COLUMN_STORIES)
    second, _, _, _ = render.render_page(LEAD_STORY, COLUMN_STORIES)
    if hashlib.sha256(first).hexdigest() != hashlib.sha256(second).hexdigest():
        raise SystemExit("nondeterministic render: two runs produced different bytes")
    return first, body_max, head_max, overflow


def main():
    _check_content()
    png, body_max, head_max, overflow = build_png()
    if overflow > 0:
        print("WARNING: page columns overflow by %d px" % overflow,
              file=sys.stderr)

    out_dir = _output_dir()
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as handle:
        handle.write(png)

    # Re-read what landed on disk: a short/truncated write must not
    # silently pass as a good entry.
    with open(out_path, "rb") as handle:
        on_disk = handle.read()
    if hashlib.sha256(on_disk).hexdigest() != hashlib.sha256(png).hexdigest():
        raise SystemExit("entry.png on disk does not match the rendered bytes")

    width, height = _read_png_size(png)
    if (width, height) != (PAGE_WIDTH, PAGE_HEIGHT):
        raise SystemExit("bad dimensions: %dx%d, expected %dx%d"
                         % (width, height, PAGE_WIDTH, PAGE_HEIGHT))
    if len(png) > MAX_BYTES:
        raise SystemExit("entry.png is %d bytes, over the 1 MiB limit"
                         % len(png))

    digest = hashlib.sha256(png).hexdigest()
    print("wrote %s (%dx%d, %d bytes, sha256 %s)"
          % (out_path, width, height, len(png), digest))
    print("layout: body_max=%d head_max=%d overflow=%d"
          % (body_max, head_max, overflow))
    return 0


if __name__ == "__main__":
    sys.exit(main())
