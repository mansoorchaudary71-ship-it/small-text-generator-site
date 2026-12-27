# Small Text Generator

Free copy-and-paste text tools: small caps, tiny text, gothic, italic,
strikethrough, superscript, subscript, cursive, upside down and glitch styles.
Static site, no build dependencies beyond Python 3 and Node for tests.

## Develop

    python3 scripts/build_site.py   # regenerate all pages and assets
    npm test                        # engine tests
    python3 scripts/check_site.py   # links, word counts, similarity

Character maps live in `scripts/build_site.py` and generate both the live
engine (`assets/text.js`) and the worked examples, so copy and tool agree.
Page copy lives in `scripts/tools_data.py`.

## Launch checklist (owner steps)

- Buy/provide the domain, then set `BASE` in `scripts/build_site.py` to the
  final `https://` origin and rebuild (canonicals, sitemap, robots update).
- Add the real support email if one is created for the domain.
- Add analytics and the real AdSense publisher line in `ads.txt` only when
  those accounts exist; update the Privacy Policy first.
- Submit the sitemap in Google Search Console after the domain is live.
