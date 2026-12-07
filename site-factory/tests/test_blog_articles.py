"""Test genuine bilingual guides, tool links and future auto-publication gate."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock
import json, sys, re, html
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'site-factory/scripts'))
import blog_articles, factory
from blog_magazine import photo_set, listing, article
class BlogTests(TestCase):
    def test_reviewed_articles_have_substantive_unique_editorial(self):
        articles=blog_articles.load()
        self.assertGreaterEqual(len(articles),8)
        self.assertEqual(len({p['slug'] for p in articles}),len(articles))
        linked=[p['tool'] for p in articles if p.get('tool')]
        self.assertEqual(len(set(linked)),len(linked))
        info=[p for p in articles if p['type']=='information']
        self.assertGreaterEqual(len(info),4)
        for post in articles:
            with self.subTest(slug=post['slug']):
                for lang in post['locales']:
                    d=post[lang]
                    self.assertGreaterEqual(len(d['steps']),3)
                    self.assertGreater(len(d['problem']),60)
                    self.assertGreater(len(d['alternative']),40)
                    if post['toolURLs'][lang]:
                        self.assertTrue(post['toolURLs'][lang].startswith('https://'))
                        self.assertNotIn('example.com',post['toolURLs'][lang])
                    else:
                        self.assertEqual(post['type'],'information')
                        self.assertTrue(post['sources'])
                    for photo in photo_set(post,lang):
                        self.assertIn(lang,photo['alt'])
                        self.assertIn('images.unsplash.com',photo['url'])
    def test_bilingual_generated_articles_have_sitemap_and_links(self):
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/'hub'
            factory.prepare('toolbox-hub',out)
            all_urls=[]
            posts=blog_articles.load()
            for locale,prefix in [('ko','blog'),('en','en/blog')]:
                directory=out/prefix
                index=(directory/'index.html').read_text(encoding='utf8')
                self.assertIn('rel="canonical"',index)
                self.assertIn('hreflang="ko"',index)
                self.assertIn('hreflang="en"',index)
                self.assertIn('class="grid"',index)
                self.assertIn('class="featured"',index)
                self.assertIn('id="articleSearch"',index)
                self.assertIn('data-filter="all"',index)
                self.assertNotIn('data:image/svg+xml',index)
                card_sources=re.findall(r'<img[^>]+src="([^"]+)"',index)
                self.assertEqual(len(card_sources),len(set(card_sources)),"Duplicate editorial image in blog listing")
                self.assertIn('grid-template-columns:repeat(2,minmax(0,1fr))!important',index,"Mobile blog list must remain two columns")
                for post in posts:
                    page=directory/post['slug']/'index.html'
                    if locale not in post['locales']:
                        self.assertFalse(page.exists(),str(page))
                        self.assertNotIn('href="/'+prefix+'/'+post['slug']+'/"',index)
                        continue
                    self.assertTrue(page.is_file(),str(page))
                    text=page.read_text(encoding='utf8')
                    self.assertIn(html.escape(post[locale]['title']),text)
                    self.assertIn(html.escape(post[locale]['limits']),text)
                    if post['toolURLs'][locale]:self.assertIn(post['toolURLs'][locale],text)
                    else:self.assertIn('id="sources"',text)
                    photos=photo_set(post,locale)
                    body=text.split('<article class="article">',1)[1].split('</article>',1)[0]
                    self.assertEqual(body.count('<img'),len(photos))
                    self.assertEqual('property="og:image"' in text,bool(photos))
                    self.assertNotIn('data:image/svg+xml',text)
                    for photo in photos:
                        self.assertIn(photo['url'].split('?')[0],body)
                        self.assertIn(photo['source'],body)
                    if post.get('updated'):
                        self.assertIn('property="article:modified_time"',text)
                        self.assertIn('"dateModified":"'+post['updated']+'"',text)
                    self.assertIn('"@type":"BlogPosting"',text)
                    self.assertIn('href="https://abreda.com/'+prefix+'/'+post['slug']+'/"',text)
                    self.assertIn('href="/'+prefix+'/'+post['slug']+'/"',index)
                    all_urls.append('https://abreda.com/'+prefix+'/'+post['slug']+'/')
            sitemap=(out/'sitemap.xml').read_text(encoding='utf8')
            for url in ['https://abreda.com/blog/','https://abreda.com/en/blog/',*all_urls]:
                self.assertEqual(sitemap.count('<loc>'+url+'</loc>'),1,url)
            for post in posts:
                if post.get('updated'):
                    for lang in post['locales']:
                        prefix='blog' if lang=='ko' else 'en/blog'
                        u='https://abreda.com/'+prefix+'/'+post['slug']+'/'
                        self.assertIn('<loc>'+u+'</loc><lastmod>'+post['updated']+'</lastmod>',sitemap)
            source=(out/'index.html').read_text(encoding='utf8')
            self.assertIn('href="/blog/"',source)
            self.assertIn('grid-template-columns:53px minmax(0,1fr)',source)
            english=(out/'en'/'index.html').read_text(encoding='utf8')
            self.assertIn('href="/en/blog/"',english)
            self.assertTrue((out/'tools'/'pdf-page-workshop'/'index.html').is_file())
    def test_optional_photos_and_duplicate_rejection(self):
        original=next(p for p in blog_articles.load() if p['type']=='information' and set(p['locales'])=={'ko','en'} and photo_set(p,'en'))
        photo=photo_set(original,'en')[0]
        post={**original,'slug':'text-only-test-fixture','published':'2026-11-29','category':'knowledge'}
        post.pop('media')
        with TemporaryDirectory() as tmp, mock.patch.object(blog_articles,'CONTENT',Path(tmp)):
            path=Path(tmp)/'test.json'
            path.write_text(json.dumps(post),encoding='utf-8')
            loaded=next(p for p in blog_articles.load() if p['slug']==post['slug'])
            for lang in ('ko','en'):
                self.assertNotIn('<img',article(loaded,lang,[loaded]))
                self.assertNotIn('<img',listing([loaded],lang))
                self.assertIn('"@type":"BlogPosting"',article(loaded,lang,[loaded]))
            post['media']={'category':'knowledge','photos':{'en':[photo]}}
            path.write_text(json.dumps(post),encoding='utf-8')
            loaded=next(p for p in blog_articles.load() if p['slug']==post['slug'])
            self.assertEqual(photo_set(loaded,'ko'),[])
            self.assertIn(photo['source'],article(loaded,'en',[loaded]))
            post['media']['photos']['en'].append({**photo,'url':photo['url'].split('?')[0]+'?w=400'})
            path.write_text(json.dumps(post),encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'Duplicate published photo'):
                blog_articles.load()
    def test_single_locale_information_has_no_phantom_page_or_cross_language_link(self):
        from blog_magazine import build
        originals=blog_articles.load()
        original=next(p for p in originals if p['type']=='information' and photo_set(p,'en') and set(p['locales'])=={'ko','en'})
        photo=photo_set(original,'en')[0]
        post={**original,'slug':'en-only-test-fixture','locales':['en'],
              'sources':[{'name':'Test source','url':'https://www.irs.gov/','locale':'en'}],
              'media':{'category':'money','photos':{'en':[photo]}}}
        post.pop('ko')
        with TemporaryDirectory() as tmp, mock.patch.object(blog_articles,'CONTENT',Path(tmp)):
            path=Path(tmp)/'test.json'
            path.write_text(json.dumps(post),encoding='utf-8')
            loaded=next(p for p in blog_articles.load() if p['slug']==post['slug'])
            self.assertEqual(loaded['locales'],['en'])
            self.assertTrue(loaded['independent_locales'])
            self.assertNotIn('hreflang=',article(loaded,'en',[loaded]).split('</head>')[0])
            out=Path(tmp)/'out'
            urls=build(out,[original,loaded])
            self.assertIn('https://abreda.com/en/blog/en-only-test-fixture/',urls)
            self.assertNotIn('https://abreda.com/blog/en-only-test-fixture/',urls)
            self.assertFalse((out/'blog/en-only-test-fixture').exists())
            self.assertNotIn('/blog/en-only-test-fixture/',(out/'blog/index.html').read_text())
            post['media']={'category':'money'}
            path.write_text(json.dumps(post),encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'require a distinct attributed photo'):
                blog_articles.load()
    def test_draft_not_indexed_and_future_approved_tool_requires_review(self):
        with TemporaryDirectory() as td:
            draft=Path(td)/'test-guide.json'
            draft.write_text(json.dumps({'status':'draft','slug':'draft-example','tool':'pdf-page-workshop'}))
            with mock.patch.object(blog_articles,'CONTENT',Path(td)):
                articles=blog_articles.load()
                self.assertFalse(any(p['slug']=='draft-example' for p in articles))
        with TemporaryDirectory() as td:
            site=Path(td)/'sites'/'new-example';public=site/'public'
            public.mkdir(parents=True)
            cfg={'slug':'new-example','project':'tb-new-example','title':'새 도구 예시','description':'실제 문제를 해결하는 도구',
                 'approved':True,'blog_required':True}
            (site/'site.json').write_text(json.dumps(cfg,ensure_ascii=False),encoding='utf8')
            (public/'index.html').write_text('<!doctype html><html lang="ko"><head><title>New Tool</title><meta name="description" content="Real tool"><meta name="viewport" content="width=device-width"></head><body><main><h1>New Tool</h1></main></body></html>')
            with mock.patch.object(factory,'SITES',Path(td)/'sites'):
                with self.assertRaisesRegex(factory.SiteError,'blog.json is required'):
                    factory.validate_site('new-example')
                (site/'blog.json').write_text(json.dumps({'slug':'new-example-guide','tool':'new-example','status':'draft','ko':{},'en':{}}))
                with self.assertRaisesRegex(factory.SiteError,'reviewed'):
                    factory.validate_site('new-example')
if __name__=='__main__':
    import unittest;unittest.main()
