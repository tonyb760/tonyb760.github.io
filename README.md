# 0xTonyb // Portfolio V3.1

Static GitHub Pages portfolio for Bhavesh Manhar. Original operator aesthetic, interactive console and anonymised case studies retained.

## Run locally
```sh
python -m http.server 8000
```
Open http://localhost:8000/. No build step or external runtime dependency.

## Content
- [Security Research Lab](https://tonyb760.github.io/ai-security.html) with independent synthetic approval examples and a proposed study
- Keep the homepage publication cards, activity dates, journal and RSS feed aligned when publishing.
- Homepage and standalone operations
- Flagship BlackMagic R&D and BM-E001 engineering publication; WebVerse Pro in research
- Igris open-source Windows assistant showcase, with source, release, build evidence and attribution
- AI research: existing evidence and explicitly planned evaluations
- Experience, credentials, printable profile and text download
- Research and conditional consulting enquiries

## Quality checks
```sh
python scripts/check_site.py
node --check script.js
node --check browse.js
```
The check validates local link targets, fragments, duplicate IDs, basic metadata and simple secret patterns. It is not a comprehensive security scanner or accessibility audit.

## Publishing boundary
No private implementation, employer details beyond existing public material, or unverified competition rankings. Confirm education, credentials, chronology, additional metrics and employer disclosure before publication. Other personal projects are omitted until substantial public evidence is available. Model evaluations marked planned have no published results.

## Operator console
Ctrl + backtick, or type blackmagic on the homepage. Commands: help, whoami, operations, skills, methodology, blackmagic, fieldnotes, projects, igris, research, credentials, publications, experience, github, contact, clear, exit.

BM-E001 is the featured engineering case study. The detailed demo and lab pages remain direct-access, unpromoted and excluded from the sitemap. The conceptual showcase avoids implementation metrics and universal enforcement claims.

## Release acceptance
The Release acceptance workflow checks four viewport sizes, every HTML page, all nine BlackMagic stages, interactive controls, browser errors, image decoding, unintended network requests and WCAG A/AA axe rules. Lighthouse runs on the homepage, article and demo in desktop/mobile modes and is advisory. Artifacts contain full diagnostics; a passing automated audit is not a manual accessibility certification. GitHub Pages does not allow arbitrary HTTP response headers from this static repository; CSP and referrer policy are delivered via HTML meta tags, not an HTTP security-header guarantee. Verify public credential links and GitHub Pages deployment after merge. No private source or assessment artifacts are included in the demo. Rollback branch: backup/portfolio-v1-2026-12-07. Do not merge while release gates fail.

Release accessibility coverage includes both BlackMagic themes. PDF CV deferred by owner; the existing printable profile and text download remain available.
