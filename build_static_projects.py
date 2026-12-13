"""
ForgeProject - Static Editorial Guide & Sitemap Builder
Generates:
1. 27 Flagship Engineering Architecture Guides in /projects/{id}.html (index, follow + AdSense + full deep-dive)
2. 423 Reference Archive pages in /projects/{id}.html (noindex, follow + warm-paper legible CSS)
3. Curated Flagship Guides Index in /projects/index.html
4. Clean sitemap.xml containing only the 33 high-value indexable URLs
5. Syncs flagship code, synopses, slides, and viva Q&A into js/data-details.json
"""

import html
import json
import os
import xml.etree.ElementTree as ET
from xml.dom import minidom

from generators.flagships import CURATED_FLAGSHIPS

LASTMOD_DATE = "2026-12-14"
ADSENSE_SNIPPET = """  <!-- Google AdSense -->
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-7748523184523238"
     crossorigin="anonymous"></script>"""


def load_data():
    summary_path = os.path.join("js", "data-summary.js")
    details_path = os.path.join("js", "data-details.json")

    with open(summary_path, "r", encoding="utf-8") as f:
        text = f.read()

    start = text.find("[")
    end = text.find("];\n\nconst DOMAINS_LIST") + 1
    projects = json.loads(text[start:end])

    with open(details_path, "r", encoding="utf-8") as f:
        details = json.load(f)

    return projects, details


def sync_flagships_to_details(details):
    """Updates js/data-details.json so the interactive SPA modal matches flagship guides."""
    updated = 0
    for pid, cf in CURATED_FLAGSHIPS.items():
        if pid not in details:
            continue
        existing_slides = details[pid].get("slides", [])
        details[pid]["synopsis"] = {
            "abstract": " ".join(cf["overview_paragraphs"]),
            "objectives": cf["objectives"],
            "existingSystemIssues": cf["existing_issues"],
            "proposedSystemAdvantages": cf["proposed_advantages"],
            "systemRequirements": cf["system_requirements"],
        }
        details[pid]["codeFiles"] = cf["codeFiles"]
        details[pid]["vivaQuestions"] = cf["vivaQuestions"]
        details[pid]["slides"] = [
            {
                "slideNumber": idx,
                "type": existing_slides[idx - 1]["type"] if idx - 1 < len(existing_slides) else "content",
                "title": s_title,
                "subtitle": s_desc,
                "bullets": [s_desc],
                "notes": s_desc,
                "speakerNotes": s_desc,
            }
            for idx, (s_title, s_desc) in enumerate(cf["slides"], 1)
        ]
        updated += 1

    with open(os.path.join("js", "data-details.json"), "w", encoding="utf-8") as f:
        json.dump(details, f)
    print(f"Synced {updated} flagship projects into js/data-details.json")


def render_list_items(items):
    if isinstance(items, list):
        return "".join(f"<li>{html.escape(str(item))}</li>" for item in items)
    return f"<li>{html.escape(str(items))}</li>"


def generate_project_page(p, d, all_projects):
    proj_id = p["id"]
    curated = CURATED_FLAGSHIPS.get(proj_id)
    is_flagship = curated is not None

    title = html.escape(p["title"])
    tagline = html.escape(p["tagline"])
    category = html.escape(p.get("category", "engineering"))
    cat_label = html.escape(p.get("categoryLabel", "Engineering"))
    difficulty = html.escape(p.get("difficulty", "Medium"))
    year_label = html.escape(p.get("yearLabel", "Capstone"))
    degrees = [html.escape(deg) for deg in p.get("degrees", [])]
    tech_stack = [html.escape(t) for t in p.get("techStack", [])]

    if is_flagship:
        overview_html = "".join(f"<p>{html.escape(para)}</p>" for para in curated["overview_paragraphs"])
        abstract_plain = " ".join(curated["overview_paragraphs"])
        objectives_html = render_list_items(curated["objectives"])
        issues_html = render_list_items(curated["existing_issues"])
        advantages_html = render_list_items(curated["proposed_advantages"])
        hw_req = html.escape(curated["system_requirements"]["hardware"])
        sw_req = html.escape(curated["system_requirements"]["software"])
        code_files = curated["codeFiles"]
        viva_questions = curated["vivaQuestions"]

        setup_items = "".join(f"<li><code>{html.escape(step)}</code></li>" if ":" not in step else f"<li>{html.escape(step)}</li>" for step in curated["setup_steps"])
        tradeoff_items = render_list_items(curated["tradeoffs"])
        extra_sections_html = f"""
    <!-- Setup & Verification -->
    <section class="project-section" id="setup">
      <h2><i data-lucide="terminal" style="color: var(--accent-primary);"></i> Setup, Build &amp; Verification</h2>
      <ol>
        {setup_items}
      </ol>
      <h3>Engineering Trade-offs &amp; Edge Cases</h3>
      <ul>
        {tradeoff_items}
      </ul>
    </section>"""

        slide_cards = []
        for idx, (s_title, s_desc) in enumerate(curated["slides"], 1):
            slide_cards.append(f"""
        <div class="slide-mini-card">
          <div class="slide-mini-header">
            <span>SLIDE {idx:02d}</span>
            <i data-lucide="monitor" style="width: 14px; height: 14px;"></i>
          </div>
          <div class="slide-mini-title">{html.escape(s_title)}</div>
          <p class="slide-mini-desc">{html.escape(s_desc)}</p>
        </div>""")
        slides_html = "".join(slide_cards)
    else:
        synopsis = d.get("synopsis", {})
        abstract_plain = synopsis.get("abstract", p["tagline"])
        overview_html = f"<p>{html.escape(abstract_plain)}</p>"
        objectives_html = render_list_items(synopsis.get("objectives", []))
        issues_val = synopsis.get("existingSystemIssues", [])
        issues_html = render_list_items(issues_val)
        adv_val = synopsis.get("proposedSystemAdvantages", [])
        advantages_html = render_list_items(adv_val)

        sys_reqs = synopsis.get("systemRequirements", {})
        hw_req = html.escape(sys_reqs.get("hardware", "Standard PC / Laptop with 4GB+ RAM"))
        sw_req = html.escape(sys_reqs.get("software", f"{', '.join(p.get('techStack', []))} runtime environment"))
        code_files = d.get("codeFiles", [])
        viva_questions = d.get("vivaQuestions", [])
        extra_sections_html = ""

        slides = d.get("slides", [])
        slide_cards = []
        for idx, s in enumerate(slides, 1):
            s_title = html.escape(s.get("title", f"Slide {idx}"))
            s_points = s.get("points", s.get("bullets", []))
            s_desc = html.escape(", ".join(s_points[:2])) if s_points else html.escape(s.get("notes", ""))
            slide_cards.append(f"""
        <div class="slide-mini-card">
          <div class="slide-mini-header">
            <span>SLIDE {idx:02d}</span>
            <i data-lucide="monitor" style="width: 14px; height: 14px;"></i>
          </div>
          <div class="slide-mini-title">{s_title}</div>
          <p class="slide-mini-desc">{s_desc}</p>
        </div>""")
        slides_html = "".join(slide_cards)

    # Code Files Manifest & Primary Snippet
    manifest_items = []
    primary_code_snippet = ""
    primary_file_name = ""
    for idx, cf in enumerate(code_files):
        cf_name = html.escape(cf.get("filename", f"file_{idx}"))
        cf_lang = html.escape(cf.get("language", "text"))
        manifest_items.append(f"""
        <div class="file-manifest-item">
          <div class="file-name-group">
            <i data-lucide="file-code" style="width: 16px; height: 16px; color: var(--accent-primary);"></i>
            <span>{cf_name}</span>
          </div>
          <span class="file-lang-badge">{cf_lang}</span>
        </div>""")
        if idx == 0:
            primary_file_name = cf_name
            lines = cf.get("code", "").splitlines()[:120]
            primary_code_snippet = html.escape("\n".join(lines))
    manifest_html = "".join(manifest_items)

    # Viva Questions
    viva_cards = []
    for idx, vq in enumerate(viva_questions, 1):
        q_text = html.escape(vq.get("question", ""))
        a_text = html.escape(vq.get("answer", ""))
        viva_cards.append(f"""
        <div class="viva-card">
          <div class="viva-question">
            <span class="viva-question-num">Q{idx}.</span>
            <span>{q_text}</span>
          </div>
          <p class="viva-answer">{a_text}</p>
        </div>""")
    viva_html = "".join(viva_cards)

    # Related Projects: link to flagship guides in same category (or other flagships)
    same_cat_flagships = [
        proj for proj in all_projects
        if proj["id"] in CURATED_FLAGSHIPS and proj.get("category") == p.get("category") and proj["id"] != proj_id
    ]
    if len(same_cat_flagships) < 3:
        other_flagships = [
            proj for proj in all_projects
            if proj["id"] in CURATED_FLAGSHIPS and proj["id"] != proj_id and proj not in same_cat_flagships
        ]
        related_projs = (same_cat_flagships + other_flagships)[:3]
    else:
        related_projs = same_cat_flagships[:3]

    related_cards = []
    for rp in related_projs:
        rp_title = html.escape(rp["title"])
        rp_tag = html.escape(rp["tagline"])
        rp_diff = html.escape(rp.get("difficulty", "Medium"))
        related_cards.append(f"""
        <a href="{rp['id']}.html" class="related-card">
          <div>
            <div class="related-title">{rp_title}</div>
            <p class="related-tagline">{rp_tag}</p>
          </div>
          <div class="related-footer">
            <span>{rp_diff}</span>
            <span>Read Architecture Guide →</span>
          </div>
        </a>""")
    related_html = "".join(related_cards)

    robots_content = "index, follow" if is_flagship else "noindex, follow"
    adsense_block = ADSENSE_SNIPPET if is_flagship else ""

    schema_json = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "TechArticle",
                "@id": f"https://forgeproject.tech/projects/{proj_id}.html#article",
                "headline": p["title"],
                "description": p["tagline"],
                "inLanguage": "en",
                "url": f"https://forgeproject.tech/projects/{proj_id}.html",
                "publisher": {
                    "@type": "Organization",
                    "name": "ForgeProject",
                    "url": "https://forgeproject.tech/",
                    "logo": {"@type": "ImageObject", "url": "https://forgeproject.tech/og-banner.png"}
                },
                "author": {"@type": "Person", "name": "Aditya Negi"},
                "proficiencyLevel": difficulty,
                "keywords": ", ".join(p.get("techStack", []) + [p.get("categoryLabel", "")]),
                "articleBody": abstract_plain
            },
            {
                "@type": "SoftwareSourceCode",
                "@id": f"https://forgeproject.tech/projects/{proj_id}.html#software",
                "name": p["title"],
                "programmingLanguage": p.get("techStack", ["General"])[0],
                "description": p["tagline"],
                "codeRepository": "https://github.com/adityanegi-hu/project.in"
            }
        ]
    }, indent=2)

    page_html = f"""<!DOCTYPE html>
<html lang="en" data-theme="light">

<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0, viewport-fit=cover">
  <meta name="theme-color" content="#F3EFE6">

  <!-- Google tag (gtag.js) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-CZX1KYVMT3"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', 'G-CZX1KYVMT3');
  </script>

{adsense_block}

  <title>{title} - Architecture, Source Code &amp; Viva Defense | ForgeProject</title>
  <meta name="description"
    content="{tagline} Complete engineering architecture guide with runnable source code, setup steps, system trade-offs, and viva defense Q&amp;A.">
  <link rel="canonical" href="https://forgeproject.tech/projects/{proj_id}.html">
  <meta name="robots" content="{robots_content}">

  <!-- Open Graph -->
  <meta property="og:type" content="article">
  <meta property="og:title" content="{title} - Engineering Architecture | ForgeProject">
  <meta property="og:description" content="{tagline}">
  <meta property="og:url" content="https://forgeproject.tech/projects/{proj_id}.html">
  <meta property="og:site_name" content="ForgeProject">
  <meta property="og:image" content="https://forgeproject.tech/og-banner.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title} - Architecture Guide">
  <meta name="twitter:description" content="{tagline}">
  <meta name="twitter:image" content="https://forgeproject.tech/og-banner.png">

  <!-- Schema.org JSON-LD -->
  <script type="application/ld+json">
{schema_json}
  </script>

  <!-- Favicon -->
  <link rel="icon" type="image/svg+xml"
    href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%23B23A14'%3E%3Cpolygon points='12 2 2 7 12 12 22 7 12 2'/%3E%3Cpolyline points='2 17 12 22 22 17'/%3E%3Cpolyline points='2 12 12 17 22 12'/%3E%3C/svg%3E">

  <!-- Google Fonts -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600;9..144,700&family=IBM+Plex+Sans:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">

  <!-- Stylesheets -->
  <link rel="stylesheet" href="../css/styles.css?v=36.0">
  <link rel="stylesheet" href="../css/legal.css?v=36.0">
  <link rel="stylesheet" href="../css/project-page.css?v=2.0">

  <!-- Lucide Icons -->
  <script defer src="https://unpkg.com/lucide@latest"></script>
</head>

<body>
  <!-- Header -->
  <header class="pyq-header font-excalifont">
    <div class="pyq-header-inner">
      <div class="pyq-logo-group">
        <a href="../index.html" class="pyq-logo-link">
          <span class="pyq-logo-title">Forge<span class="pyq-logo-accent">Project</span></span>
          <span class="pyq-logo-sub">Engineering Reference Architectures &amp; Open-Source Code</span>
        </a>
      </div>

      <div class="pyq-header-right">
        <nav class="pyq-nav-links">
          <a href="../index.html" class="pyq-nav-link">Catalog Explorer</a>
          <a href="index.html" class="pyq-nav-link" style="color: var(--accent-primary); font-weight: 600;">Flagship Guides</a>
          <a href="../about.html" class="pyq-nav-link">About</a>
          <a href="../contact.html" class="pyq-nav-link">Contact</a>
          <a href="../terms.html" class="pyq-nav-link">Honor Code</a>
        </nav>
      </div>
    </div>
  </header>

  <!-- Main Content Container -->
  <main class="project-page-container">
    <!-- Breadcrumb Navigation -->
    <nav class="project-breadcrumb" aria-label="breadcrumb">
      <a href="../index.html"><i data-lucide="home" style="width: 14px; height: 14px; vertical-align: middle;"></i> Home</a>
      <span class="crumb-sep">/</span>
      <a href="index.html">Flagship Guides</a>
      <span class="crumb-sep">/</span>
      <a href="index.html#{category}">{cat_label}</a>
      <span class="crumb-sep">/</span>
      <span class="current">{title}</span>
    </nav>

    <!-- Project Hero Header Card -->
    <header class="project-hero">
      <div class="project-meta-badges">
        <span class="p-badge p-badge-domain"><i data-lucide="layers" style="width: 13px; height: 13px;"></i> {cat_label}</span>
        <span class="p-badge p-badge-difficulty {difficulty}"><i data-lucide="gauge" style="width: 13px; height: 13px;"></i> {difficulty}</span>
        <span class="p-badge"><i data-lucide="calendar" style="width: 13px; height: 13px;"></i> {year_label}</span>
        <span class="p-badge"><i data-lucide="graduation-cap" style="width: 13px; height: 13px;"></i> {', '.join(degrees)}</span>
      </div>

      <h1 class="project-hero-title">{title}</h1>
      <p class="project-hero-tagline">{tagline}</p>

      <div class="project-tech-pills">
        {''.join([f'<span class="tech-pill">{t}</span>' for t in tech_stack])}
      </div>

      <div class="project-action-bar">
        <a href="../index.html#/{proj_id}" class="btn-launch">
          <i data-lucide="sparkles" style="width: 16px; height: 16px;"></i> Open in Interactive Viewer
        </a>
        <a href="#architecture" class="btn-anchor">
          <i data-lucide="book-open" style="width: 16px; height: 16px;"></i> Architecture
        </a>
        <a href="#code" class="btn-anchor">
          <i data-lucide="code" style="width: 16px; height: 16px;"></i> Source Code
        </a>
        <a href="#viva" class="btn-anchor">
          <i data-lucide="help-circle" style="width: 16px; height: 16px;"></i> Viva Defense
        </a>
      </div>
    </header>

    <!-- Section 1: Architecture Overview -->
    <section class="project-section" id="architecture">
      <h2><i data-lucide="file-text" style="color: var(--accent-primary);"></i> 1. Architecture Overview &amp; Design Rationale</h2>
      {overview_html}
    </section>

    <!-- Section 2: Core Technical Objectives -->
    <section class="project-section">
      <h2><i data-lucide="target" style="color: var(--accent-primary);"></i> 2. Core Technical Objectives</h2>
      <ul>
        {objectives_html}
      </ul>
    </section>

    <!-- Section 3: Bottlenecks in Prior Art -->
    <section class="project-section">
      <h2><i data-lucide="alert-circle" style="color: var(--accent-primary);"></i> 3. Problem Statement &amp; Bottlenecks in Prior Art</h2>
      <ul>
        {issues_html}
      </ul>
    </section>

    <!-- Section 4: Proposed Architecture & Advantages -->
    <section class="project-section">
      <h2><i data-lucide="check-circle-2" style="color: var(--accent-emerald);"></i> 4. Proposed Architecture &amp; Engineering Advantages</h2>
      <ul>
        {advantages_html}
      </ul>
    </section>
{extra_sections_html}

    <!-- Section 5: System Specifications -->
    <section class="project-section" id="specs">
      <h2><i data-lucide="hard-drive" style="color: var(--accent-amber);"></i> System Specifications &amp; Environment</h2>
      <div class="specs-grid">
        <div class="spec-box">
          <h4><i data-lucide="cpu" style="width: 16px; height: 16px;"></i> Hardware Configuration</h4>
          <p>{hw_req}</p>
        </div>
        <div class="spec-box">
          <h4><i data-lucide="terminal" style="width: 16px; height: 16px;"></i> Software &amp; Runtime</h4>
          <p>{sw_req}</p>
        </div>
        <div class="spec-box">
          <h4><i data-lucide="book-open" style="width: 16px; height: 16px;"></i> Target Disciplines</h4>
          <p>{', '.join(degrees)} • {year_label}</p>
        </div>
        <div class="spec-box">
          <h4><i data-lucide="activity" style="width: 16px; height: 16px;"></i> Complexity Level</h4>
          <p>{difficulty} Implementation</p>
        </div>
      </div>
    </section>

    <!-- Section 6: Source Code Architecture -->
    <section class="project-section" id="code">
      <h2><i data-lucide="folder-code" style="color: var(--accent-primary);"></i> Source Code Architecture &amp; Primary Module</h2>
      <p>Files included in the reference kit:</p>

      <div class="file-manifest-list">
        {manifest_html}
      </div>

      {f'''
      <div class="code-preview-block">
        <div class="code-header">
          <span>Primary Module: <strong>{primary_file_name}</strong></span>
          <span>Reference Implementation</span>
        </div>
        <pre><code>{primary_code_snippet}</code></pre>
      </div>
      ''' if primary_code_snippet else ""}
    </section>

    <!-- Section 7: Viva-Voce Technical Defense -->
    <section class="project-section" id="viva">
      <h2><i data-lucide="help-circle" style="color: var(--accent-primary);"></i> Viva-Voce Defense Q&amp;A</h2>
      <p>Technical defense questions focusing on design choices, failure modes, and architectural trade-offs:</p>

      <div class="viva-card-list">
        {viva_html}
      </div>
    </section>

    <!-- Section 8: Presentation Deck Outline -->
    <section class="project-section">
      <h2><i data-lucide="presentation" style="color: var(--accent-primary);"></i> 10-Slide Architectural Presentation Outline</h2>
      <p>Structured walkthrough ready to preview or customize inside the browser Presentation Studio:</p>
      <div class="slides-grid">
        {slides_html}
      </div>
    </section>

    <!-- Section 9: Academic Integrity -->
    <section class="project-section">
      <h2><i data-lucide="shield-check" style="color: var(--accent-emerald);"></i> Academic Integrity &amp; Fair-Use Policy</h2>
      <div class="legal-callout-box callout-amber" style="margin-top: 0.5rem;">
        <div class="legal-callout-title">
          <i data-lucide="alert-triangle" style="width: 18px; height: 18px; color: var(--accent-amber);"></i>
          Educational Resource &amp; Honor Code Notice
        </div>
        <p>
          This architecture guide and its accompanying source code are provided strictly as <strong>open educational resources</strong> under the MIT License for self-study, system design analysis, and viva rehearsal.
          Direct uncredited submission as original coursework is prohibited.
        </p>
      </div>
    </section>

    <!-- Section 10: Related Flagship Guides -->
    <section class="project-section">
      <h2><i data-lucide="grid" style="color: var(--accent-primary);"></i> Related Flagship Architecture Guides</h2>
      <p>Continue exploring verified deep-dive guides across our curated library:</p>
      <div class="related-grid">
        {related_html}
      </div>
    </section>
  </main>

  <!-- Footer -->
  <footer class="pyq-footer">
    <div class="pyq-footer-inner">
      <div class="pyq-footer-grid">
        <div class="pyq-footer-col">
          <p class="footer-title">
            Maintained by <span class="font-excalifont footer-author">Aditya Negi</span>
          </p>
          <p class="footer-support">
            <a class="font-excalifont support-link" href="https://github.com/adityanegi-hu/project.in" target="_blank" rel="noopener noreferrer">
              Support our work
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="7" y1="17" x2="17" y2="7"></line><polyline points="7 7 17 7 17 17"></polyline></svg>
            </a>
          </p>
          <p class="footer-meta-desc">
            An open-source educational repository providing curated engineering reference architectures, runnable code, presentation slides, and viva defense preparation.
          </p>
        </div>

        <div class="pyq-footer-col">
          <p class="footer-links-heading">Engineering Resources</p>
          <ul class="footer-links-list font-excalifont">
            <li><a href="index.html" class="footer-link">Flagship Engineering Guides</a></li>
            <li><a href="../index.html" class="footer-link">Interactive Catalog Explorer (450+ Kits)</a></li>
            <li><a href="../about.html" class="footer-link">About ForgeProject</a></li>
            <li><a href="https://github.com/adityanegi-hu/project.in" target="_blank" rel="noopener noreferrer" class="footer-link">Star on GitHub</a></li>
          </ul>
        </div>

        <div class="pyq-footer-col">
          <p class="footer-links-heading">About &amp; Policies</p>
          <ul class="footer-links-list font-excalifont">
            <li><a href="../about.html" class="footer-link">About Us</a></li>
            <li><a href="../contact.html" class="footer-link">Contact Support</a></li>
            <li><a href="../privacy.html" class="footer-link">Privacy Policy</a></li>
            <li><a href="../terms.html" class="footer-link">Terms of Service &amp; Honor Code</a></li>
          </ul>
        </div>
      </div>

      <div class="footer-bottom-row">
        <p>Built for <span class="font-excalifont">Students &amp; Engineers</span> • Academic Project Hub</p>
        <div class="footer-legal-links">
          <a href="../about.html">About Us</a>
          <span class="footer-legal-divider">•</span>
          <a href="../contact.html">Contact</a>
          <span class="footer-legal-divider">•</span>
          <a href="../privacy.html">Privacy Policy</a>
          <span class="footer-legal-divider">•</span>
          <a href="../terms.html">Terms</a>
        </div>
      </div>
    </div>
  </footer>

  <script>
    document.addEventListener("DOMContentLoaded", () => {{
      if (window.lucide) {{
        window.lucide.createIcons();
      }}
    }});
  </script>
</body>

</html>"""
    return page_html


def generate_master_index(projects):
    """Generates /projects/index.html showcasing the 27 curated Flagship Guides across 9 domains."""
    flagships = [p for p in projects if p["id"] in CURATED_FLAGSHIPS]
    cats = {}
    for p in flagships:
        c_label = p.get("categoryLabel", "Other")
        cats.setdefault(c_label, []).append(p)

    jump_pills = []
    cat_sections = []
    for c_label, projs in cats.items():
        cat_slug = projs[0].get("category", "category")
        jump_pills.append(f'<a href="#{cat_slug}" class="domain-jump-pill">{html.escape(c_label)} ({len(projs)})</a>')

        proj_items = []
        for p in projs:
            p_id = p["id"]
            p_title = html.escape(p["title"])
            p_tag = html.escape(p["tagline"])
            p_diff = html.escape(p.get("difficulty", "Medium"))
            p_tech = ", ".join(html.escape(t) for t in p.get("techStack", []))
            cf = CURATED_FLAGSHIPS[p_id]
            lead_excerpt = html.escape(cf["overview_paragraphs"][0])
            proj_items.append(f"""
            <div class="file-manifest-item" style="padding: 1.35rem; display: block;">
              <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.45rem; gap: 1rem;">
                <a href="{p_id}.html" style="font-family: var(--font-serif); font-size: 1.18rem; font-weight: 600; color: var(--text-heading); text-decoration: none;">{p_title}</a>
                <span class="p-badge p-badge-difficulty {p_diff}">{p_diff}</span>
              </div>
              <p style="font-size: 0.95rem; color: var(--text-primary); margin-bottom: 0.55rem; line-height: 1.6; font-weight: 500;">{p_tag}</p>
              <p style="font-size: 0.9rem; color: var(--text-secondary); margin-bottom: 0.75rem; line-height: 1.6;">{lead_excerpt}</p>
              <div style="display: flex; justify-content: space-between; align-items: center; font-size: 0.84rem; color: var(--text-muted); flex-wrap: wrap; gap: 0.5rem;">
                <span><strong>Stack:</strong> {p_tech}</span>
                <a href="{p_id}.html" style="color: var(--accent-primary); font-weight: 600; text-decoration: none;">Read Architecture &amp; Source Guide →</a>
              </div>
            </div>""")
        cat_sections.append(f"""
        <section class="project-section" id="{cat_slug}">
          <h2><i data-lucide="folder" style="color: var(--folder-color);"></i> {html.escape(c_label)} — Flagship Guides</h2>
          <div class="file-manifest-list">
            {"".join(proj_items)}
          </div>
        </section>""")

    index_html = f"""<!DOCTYPE html>
<html lang="en" data-theme="light">

<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0, viewport-fit=cover">
  <meta name="theme-color" content="#F3EFE6">

  <!-- Google tag (gtag.js) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-CZX1KYVMT3"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', 'G-CZX1KYVMT3');
  </script>

{ADSENSE_SNIPPET}

  <title>Flagship Engineering Architecture Guides &amp; Code Blueprints | ForgeProject</title>
  <meta name="description"
    content="Explore {len(flagships)} in-depth flagship engineering architecture guides with runnable code, setup steps, trade-offs, and viva defense Q&amp;A across 9 technical domains.">
  <link rel="canonical" href="https://forgeproject.tech/projects/">
  <meta name="robots" content="index, follow">

  <!-- Open Graph -->
  <meta property="og:type" content="website">
  <meta property="og:title" content="Flagship Engineering Architecture Guides | ForgeProject">
  <meta property="og:description" content="In-depth architecture blueprints, runnable reference implementations, and viva defense guides across 9 computing domains.">
  <meta property="og:url" content="https://forgeproject.tech/projects/">
  <meta property="og:site_name" content="ForgeProject">
  <meta property="og:image" content="https://forgeproject.tech/og-banner.png">

  <!-- Favicon -->
  <link rel="icon" type="image/svg+xml"
    href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%23B23A14'%3E%3Cpolygon points='12 2 2 7 12 12 22 7 12 2'/%3E%3Cpolyline points='2 17 12 22 22 17'/%3E%3Cpolyline points='2 12 12 17 22 12'/%3E%3C/svg%3E">

  <!-- Google Fonts -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600;9..144,700&family=IBM+Plex+Sans:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">

  <!-- Stylesheets -->
  <link rel="stylesheet" href="../css/styles.css?v=36.0">
  <link rel="stylesheet" href="../css/legal.css?v=36.0">
  <link rel="stylesheet" href="../css/project-page.css?v=2.0">

  <!-- Lucide Icons -->
  <script defer src="https://unpkg.com/lucide@latest"></script>
</head>

<body>
  <!-- Header -->
  <header class="pyq-header font-excalifont">
    <div class="pyq-header-inner">
      <div class="pyq-logo-group">
        <a href="../index.html" class="pyq-logo-link">
          <span class="pyq-logo-title">Forge<span class="pyq-logo-accent">Project</span></span>
          <span class="pyq-logo-sub">Engineering Reference Architectures &amp; Open-Source Code</span>
        </a>
      </div>

      <div class="pyq-header-right">
        <nav class="pyq-nav-links">
          <a href="../index.html" class="pyq-nav-link">Catalog Explorer</a>
          <a href="index.html" class="pyq-nav-link active" style="color: var(--accent-primary); font-weight: 600;">Flagship Guides</a>
          <a href="../about.html" class="pyq-nav-link">About</a>
          <a href="../contact.html" class="pyq-nav-link">Contact</a>
          <a href="../terms.html" class="pyq-nav-link">Honor Code</a>
        </nav>
      </div>
    </div>
  </header>

  <main class="project-page-container">
    <div class="legal-header-hero" style="margin-bottom: 1.75rem;">
      <div class="legal-badge-pill">
        <i data-lucide="sparkles" style="width: 15px; height: 15px;"></i> Curated Technical Deep-Dives
      </div>
      <h1 class="legal-page-title">Flagship Engineering Architecture Guides</h1>
      <p class="legal-page-subtitle">
        Hand-curated reference guides across 9 core domains—each with full design rationale, runnable implementation code, build steps, engineering trade-offs, and viva defense Q&amp;A. Looking for all 450+ catalog kits? <a href="../index.html#disciplines" style="color: var(--accent-primary); font-weight: 600; text-decoration: underline;">Open the Interactive Explorer</a>.
      </p>
      <div class="legal-meta-bar">
        <div class="legal-meta-item"><i data-lucide="code" style="width: 16px; height: 16px;"></i> {len(flagships)} Deep-Dive Guides</div>
        <div class="legal-meta-item"><i data-lucide="layers" style="width: 16px; height: 16px;"></i> 9 Technical Domains</div>
        <div class="legal-meta-item"><i data-lucide="shield-check" style="width: 16px; height: 16px;"></i> Open Educational Resources</div>
      </div>
    </div>

    <nav class="domain-jump-bar" aria-label="Jump to domain">
      {"".join(jump_pills)}
    </nav>

    <!-- Domain Sections -->
    {''.join(cat_sections)}
  </main>

  <!-- Footer -->
  <footer class="pyq-footer">
    <div class="pyq-footer-inner">
      <div class="pyq-footer-grid">
        <div class="pyq-footer-col">
          <p class="footer-title">Maintained by <span class="font-excalifont footer-author">Aditya Negi</span></p>
          <p class="footer-meta-desc">
            An open-source educational repository providing curated engineering reference architectures, runnable code, presentation slides, and viva defense preparation.
          </p>
        </div>
        <div class="pyq-footer-col">
          <p class="footer-links-heading">Quick Links</p>
          <ul class="footer-links-list font-excalifont">
            <li><a href="../index.html" class="footer-link">Home Catalog Explorer</a></li>
            <li><a href="../about.html" class="footer-link">About Us</a></li>
            <li><a href="../contact.html" class="footer-link">Contact</a></li>
            <li><a href="../privacy.html" class="footer-link">Privacy Policy</a></li>
            <li><a href="../terms.html" class="footer-link">Terms &amp; Honor Code</a></li>
          </ul>
        </div>
      </div>
    </div>
  </footer>

  <script>
    document.addEventListener("DOMContentLoaded", () => {{
      if (window.lucide) {{
        window.lucide.createIcons();
      }}
    }});
  </script>
</body>

</html>"""
    return index_html


def update_sitemap(projects):
    root = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")

    core_pages = [
        ("https://forgeproject.tech/", LASTMOD_DATE, "daily", "1.0"),
        ("https://forgeproject.tech/projects/", LASTMOD_DATE, "weekly", "0.9"),
        ("https://forgeproject.tech/about.html", LASTMOD_DATE, "monthly", "0.8"),
        ("https://forgeproject.tech/contact.html", LASTMOD_DATE, "monthly", "0.8"),
        ("https://forgeproject.tech/privacy.html", LASTMOD_DATE, "monthly", "0.7"),
        ("https://forgeproject.tech/terms.html", LASTMOD_DATE, "monthly", "0.7"),
    ]

    for loc_url, lastmod, changefreq, priority in core_pages:
        url_elem = ET.SubElement(root, "url")
        ET.SubElement(url_elem, "loc").text = loc_url
        ET.SubElement(url_elem, "lastmod").text = lastmod
        ET.SubElement(url_elem, "changefreq").text = changefreq
        ET.SubElement(url_elem, "priority").text = priority

    flagship_count = 0
    for p in projects:
        if p["id"] not in CURATED_FLAGSHIPS:
            continue
        url_elem = ET.SubElement(root, "url")
        ET.SubElement(url_elem, "loc").text = f"https://forgeproject.tech/projects/{p['id']}.html"
        ET.SubElement(url_elem, "lastmod").text = LASTMOD_DATE
        ET.SubElement(url_elem, "changefreq").text = "monthly"
        ET.SubElement(url_elem, "priority").text = "0.8"
        flagship_count += 1

    xml_bytes = ET.tostring(root, encoding="utf-8")
    parsed = minidom.parseString(xml_bytes)
    pretty_xml = parsed.toprettyxml(indent="  ", encoding="utf-8")

    with open("sitemap.xml", "wb") as f:
        f.write(pretty_xml)
    return len(core_pages) + flagship_count


def main():
    print("Loading project catalog data...")
    projects, details = load_data()
    print(f"Loaded {len(projects)} projects from summary and {len(details)} details.")

    sync_flagships_to_details(details)

    projects_dir = "projects"
    os.makedirs(projects_dir, exist_ok=True)

    print(f"Generating {len(projects)} static project pages ({len(CURATED_FLAGSHIPS)} flagship indexable, {len(projects) - len(CURATED_FLAGSHIPS)} noindex archive)...")
    for idx, p in enumerate(projects, 1):
        p_id = p["id"]
        d = details.get(p_id, {})
        page_html = generate_project_page(p, d, projects)
        file_path = os.path.join(projects_dir, f"{p_id}.html")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(page_html)
        if idx % 100 == 0:
            print(f"Generated {idx}/{len(projects)} pages...")

    print("Generating Flagship Guides index...")
    index_html = generate_master_index(projects)
    with open(os.path.join(projects_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(index_html)

    total_urls = update_sitemap(projects)
    print(f"Updated sitemap.xml with {total_urls} high-value URLs.")
    print("Static build completed successfully!")


if __name__ == "__main__":
    main()
