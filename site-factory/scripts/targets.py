#!/usr/bin/env python3
"""List changed approved sites for a GitHub Actions matrix (no shell eval)."""
import argparse
import json
import subprocess
from pathlib import Path
from factory import site_list, read_site, SiteError

p = argparse.ArgumentParser()
p.add_argument('--site', default='')
p.add_argument('--before', default='')
p.add_argument('--after', default='HEAD')
a=p.parse_args()
all_sites=site_list()
if a.site:
    selected=all_sites if a.site=='all' else [a.site]
    if a.site!='all' and a.site not in all_sites:
        raise SystemExit('Site does not exist: '+a.site)
else:
    # All-zero git before SHA is the first commit of an empty repo.
    if not a.before or set(a.before)=={'0'}:
        changed=subprocess.check_output(['git','ls-files'],text=True).splitlines()
    else:
        changed=subprocess.check_output(['git','diff','--name-only',a.before,a.after],text=True).splitlines()
    # A shared factory change intentionally redeploys every approved site, repairing any missed per-site pushes.
    # Reconciliation run after traffic dashboard integration: republish approved builds once.
    # A reviewed blog rollout only needs the public hub. Do not redeploy every
    # existing Pages project because the shared factory gains a blog renderer.
    blog_release_paths={'site-factory/scripts/factory.py','site-factory/scripts/targets.py',
                        'site-factory/scripts/blog_articles.py','site-factory/scripts/blog_magazine.py','site-factory/scripts/new_site.py',
                        '.github/workflows/toolbox-pages.yml','.github/workflows/abreda-blog-validation.yml',
                        '.github/workflows/abreda-blog-browser.yml'}
    blog_release=(
        ('site-factory/scripts/blog_articles.py' in changed or 'site-factory/scripts/blog_magazine.py' in changed) and
        all(n in blog_release_paths or n.startswith('site-factory/content/blog/') or n=='site-factory/content/blog-media.json' or
            n.startswith('site-factory/sites/toolbox-hub/public/') or
            n.startswith('site-factory/tests/test_blog_articles.py') or
            n.startswith('site-factory/tests/blog-browser.mjs') or n.startswith('docs/') for n in changed)
    )
    # Editorial-only changes affect the public hub, not standalone Pages projects.
    hub_only_editorial=bool(changed) and all(n in blog_release_paths or n=='site-factory/scripts/seo_quality.py' or n.startswith('site-factory/content/blog/') or (n.startswith('site-factory/sites/') and n.endswith('/blog.json')) or n=='site-factory/tests/test_blog_articles.py' or n in {'site-factory/ops/blog_index_audit.py','site-factory/ops/seo-revision-20261125.md','.github/workflows/work-registry-readonly-audit.yml'} for n in changed)
    blog_release=blog_release or hub_only_editorial
    shared=not blog_release and any(n.startswith('site-factory/scripts/') or n=='.github/workflows/toolbox-pages.yml' for n in changed)
    # A release of file-based hub-only tools and editorial assets affects only the hub and admin catalogue.
    def hub_rollout_path(n):
        if n.startswith('site-factory/sites/'):
            parts=n.split('/')
            if len(parts)<4:return False
            try:return read_site(parts[2])[0].get('deploy_mode')=='hub_only'
            except SiteError:return False
        return n in {'site-factory/scripts/factory.py','site-factory/scripts/blog_articles.py','site-factory/scripts/blog_magazine.py','site-factory/scripts/targets.py','site-factory/marketing/briefs.json','site-factory/content/blog-media.json','site-factory/ops/visit-sites.json','site-factory/ops/consumer-release-20261127.md','site-factory/ops/consumer-photo-review-20261128.json','site-factory/tests/test_consumer_tools_20261127.py','site-factory/tests/blog-browser.mjs','.github/workflows/abreda-blog-browser.yml'} or n.startswith(('site-factory/content/blog/','docs/'))
    hub_rollout=bool(changed) and any(n.startswith('site-factory/sites/') for n in changed) and all(hub_rollout_path(n) for n in changed)
    if hub_rollout:shared=False
    new_blog=any(n.startswith('site-factory/content/blog/') or n=='site-factory/content/blog-media.json' or n=='site-factory/marketing/briefs.json' or n.startswith('work-sites/') and n.endswith('/blog.json') for n in changed)
    selected=['toolbox-hub'] if blog_release else all_sites if shared else sorted(set(p.split('/')[2] for p in changed if p.startswith('site-factory/sites/') and len(p.split('/'))>=4))
    title_release=any(n in changed for n in ('site-factory/scripts/search_titles.py','site-factory/scripts/bilingual_en.py','site-factory/tests/test_bilingual_fleet.py')) and all(n in {'site-factory/scripts/search_titles.py','site-factory/scripts/factory.py','site-factory/scripts/bilingual_en.py','site-factory/scripts/marketing.py','site-factory/scripts/targets.py','site-factory/tests/test_search_titles.py','site-factory/tests/test_bilingual_fleet.py','docs/CURRENT-STATE.md','docs/SEO-PUBLISHING-PRINCIPLES.md','site-factory/sites/bulk-file-renamer/site.json','site-factory/sites/bulk-file-renamer/public/index.html'} for n in changed)
    publishing_repair_paths=blog_release_paths | {
        'site-factory/scripts/hub_domains.py','site-factory/scripts/marketing.py',
        'site-factory/scripts/search_titles.py','site-factory/tests/test_search_titles.py',
        'site-factory/tests/test_blog_articles.py','site-factory/tests/blog-browser.mjs',
        'site-factory/tests/test_consumer_tools_20261127.py'
    }
    publishing_repair=bool(changed) and 'site-factory/scripts/hub_domains.py' in changed and all(
        n in publishing_repair_paths or n.startswith('docs/') for n in changed
    )
    if hub_rollout or title_release or publishing_repair:
        selected=[s for s in ('toolbox-hub','toolbox-admin') if s in all_sites]
    if new_blog and 'toolbox-hub' in all_sites:
        selected=sorted(set(selected+['toolbox-hub']))
# Redeploy the live directory whenever another approved public tool changes.
# Do not cause a loop for automated admin maintenance-report refreshes.
if 'toolbox-hub' in all_sites and any(s not in {'toolbox-hub','toolbox-admin','deployment-check'} for s in selected):
    selected=sorted(set(selected+['toolbox-hub']))
# auto-deploy toolbox-admin catalog after any public site source change
if 'toolbox-admin' in all_sites and selected and 'toolbox-admin' not in selected and not (locals().get('blog_release',False) or (locals().get('new_blog',False) and selected==['toolbox-hub'])):
    selected=sorted(set(selected+['toolbox-admin']))
# The existing domain-integration release deploys the hub, admin, and its explicit
# route manifest. This workflow handles only the older factory-native aliases.
if not a.site and 'site-factory/ops/domain-integration-request.json' in changed:
    control=json.loads(Path('site-factory/ops/domain-integration-request.json').read_text())
    if control.get('purpose')=='permanent-canonical-aliases':
        from canonical_redirects import native_aliases
        selected=[r['slug'] for r in native_aliases()]
# ABREDA quality reform touches only the public hub. Do not republish
# admin or standalone Pages projects for this release.
if not a.site and changed and all(n.startswith('site-factory/sites/toolbox-hub/public/') or n in {
    'site-factory/scripts/factory.py','site-factory/scripts/quality_reform.py','site-factory/scripts/quality_audit.py',
    'site-factory/scripts/targets.py','site-factory/scripts/seo_guides.py','site-factory/ops/ads-config.json','site-factory/ops/editorial-policy.md',
    'site-factory/tests/test_ga4_build.py','site-factory/tests/test_marketing.py',
    'site-factory/ops/quality-freeze-baseline.json','site-factory/tests/test_quality_reform.py','site-factory/tests/blog-browser.mjs',
    '.github/workflows/toolbox-pages.yml','.github/workflows/abreda-blog-validation.yml'
} for n in changed) and 'site-factory/scripts/quality_reform.py' in changed:
    selected=['toolbox-hub']
# Evidence-only amendments to three existing ABREDA hub tools.
if not a.site and changed and all(n in {
    'site-factory/scripts/blog_magazine.py','site-factory/scripts/quality_audit.py',
    'site-factory/scripts/targets.py','site-factory/tests/test_quality_evidence.py',
    'site-factory/tests/blog-browser.mjs'
} or n.startswith(('site-factory/sites/csv-to-xlsx-text-converter/',
                  'site-factory/sites/date-column-format-converter/',
                  'site-factory/sites/weekly-time-card-calculator/')) for n in changed):
    selected=['toolbox-hub']
# Mobile and editorial quality work is limited to the existing public hub.
if not a.site and changed and all(n.startswith(('site-factory/sites/url-component-codec/','site-factory/sites/business-days-calculator/','site-factory/sites/reading-time-calculator/','site-factory/sites/meal-timeline/','site-factory/sites/minecraft-skin-editor/')) or n in {
    'site-factory/scripts/targets.py','site-factory/scripts/editorial_audit.py',
    'site-factory/tests/test_quality_round3.py','site-factory/tests/abreda-mobile-quality.mjs',
    'site-factory/tests/abreda-full-live-audit.mjs','.github/workflows/abreda-mobile-quality.yml',
    '.github/workflows/abreda-blog-validation.yml'
} for n in changed):
    selected=['toolbox-hub']
# These changes affect migrated ABREDA routes, its articles and public policy.
# Keep the automatic release on the hub that serves those routes.
abreda_followup_tools={
    'csv-column-extractor','csv-empty-row-remover','jsonl-validator',
    'minecraft-skin-editor','srt-sdh-cleaner','unix-time-converter','vtt-cleaner',
}
abreda_followup_paths={
    'docs/CURRENT-STATE.md','site-factory/scripts/targets.py',
    'site-factory/scripts/blog_magazine.py','site-factory/content/blog-media.json',
    'site-factory/scripts/hub_domains.py','site-factory/tests/test_domain_integration.py',
    'site-factory/content/blog/fix-csv-empty-rows.json',
    'site-factory/sites/toolbox-hub/public/privacy.html',
    'site-factory/sites/toolbox-hub/public/en/privacy.html',
}
if not a.site and 'site-factory/content/blog/fix-csv-empty-rows.json' in changed and all(
    n in abreda_followup_paths or any(
        n.startswith(f'site-factory/sites/{slug}/public/') or n == f'site-factory/sites/{slug}/blog.json'
        for slug in abreda_followup_tools
    )
    for n in changed
):
    selected=['toolbox-hub']
# These format fixes are for the existing public hub routes only.
file_parsing_release={
    'docs/CURRENT-STATE.md','site-factory/scripts/targets.py',
}
if not a.site and changed and any(n.startswith('site-factory/sites/vtt-cleaner/public/') for n in changed) and all(
    n in file_parsing_release or n.startswith(('site-factory/sites/vtt-cleaner/public/',
                                               'site-factory/sites/jsonl-validator/public/'))
    for n in changed
):
    selected=['toolbox-hub']
# Aggregated site changes only. A standalone site or a shared factory edit
# must still go through normal target selection.
hub_files = {'docs/CURRENT-STATE.md', 'site-factory/scripts/targets.py',
             'site-factory/scripts/hub_review.py', 'site-factory/scripts/ab-tools.css',
             'site-factory/scripts/seo_quality.py', 'site-factory/sites/toolbox-hub/public/privacy.html',
             'site-factory/sites/toolbox-hub/public/en/privacy.html',
             'site-factory/scripts/ab-tools.js', 'site-factory/tests/test_hub_review.py',
             'site-factory/scripts/hub_domains.py', 'site-factory/scripts/ga4-consent.js',
             'site-factory/tests/test_ga4_consent.js', 'site-factory/tests/test_hub_search.py',
             'site-factory/tests/abreda-mobile-quality.mjs', 'site-factory/tests/test_calculator_boundaries.py'}
if not a.site and ('site-factory/scripts/hub_domains.py' in changed or
                   'site-factory/scripts/hub_review.py' in changed or
                   ('site-factory/tests/abreda-mobile-quality.mjs' in changed and
                    any(n.startswith('site-factory/sites/') for n in changed))) and all(
    n in hub_files or n.startswith('site-factory/content/blog/') or
    (n.startswith('site-factory/sites/') and hub_rollout_path(n))
    for n in changed
):
    selected=['toolbox-hub']
approved=[]
for slug in selected:
    try:
        d,_ = read_site(slug)
        if d.get('deploy_mode')=='hub_only':
            print('SERVED_BY_HUB='+slug)
            continue
        if d['approved']:
            approved.append(slug)
        else:
            print('SKIPPED_UNAPPROVED='+slug)
    except SiteError as ex:
        # Newly deleted sites don't require a deploy; invalid existing sites must fail safely.
        if slug not in all_sites: continue
        raise SystemExit(str(ex))
approved.sort(key=lambda slug: (0 if slug=='toolbox-hub' else 1 if slug=='toolbox-admin' else 2,slug))
print('MATRIX='+json.dumps(approved,separators=(',',':')))
