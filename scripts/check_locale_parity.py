"""Verify localized homepage parity and SEO metadata across published pages."""
from html import unescape
from html.parser import HTMLParser
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse
from xml.etree import ElementTree
import json
import re
ROOT=Path(__file__).resolve().parent.parent
BASE='https://a-samadi.com/'
class Structure(HTMLParser):
 def __init__(self,url):super().__init__();self.url=url;self.body=False;self.items=[];self.ids=[]
 def handle_starttag(self,t,a):
  if t=='body':self.body=True
  if not self.body:return
  attrs=dict(a)
  if attrs.get('id'):self.ids.append(attrs['id'])
  for k in ['aria-label','alt']:attrs.pop(k,None)
  for k in ['href','src','poster','data-src']:
   if k in attrs and attrs[k] and not attrs[k].startswith('#'):attrs[k]=urljoin(self.url,attrs[k])
  if 'srcset' in attrs:attrs['srcset']=', '.join(urljoin(self.url,x.strip()) for x in attrs['srcset'].split(','))
  self.items.append((t,attrs))
 handle_startendtag=handle_starttag
 def handle_endtag(self,t):
  if self.body:self.items.append(('/'+t,{}))
def parse(path,url):
 p=Structure(url);p.feed(path.read_text());return p
class ProfileLinks(HTMLParser):
 """Collect identity links and the biographies' visible official-profile lists."""
 VOID_TAGS={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
 def __init__(self):
  super().__init__()
  self.rel_me=set()
  self.official_links=set()
  self.official_without_me=set()
  self.sections=0
  self.lists=0
  self.stack=[]
 def handle_starttag(self,tag,attributes):
  attrs=dict(attributes)
  rel={token.lower() for token in attrs.get('rel','').split()}
  if tag in ('link','a') and 'me' in rel:
   self.rel_me.add(attrs.get('href'))
  is_section=tag=='section' and attrs.get('id')=='official-profiles'
  in_section=is_section or bool(self.stack and self.stack[-1][1])
  is_list=in_section and tag=='ul' and 'official-profiles' in attrs.get('class','').split()
  in_list=is_list or bool(self.stack and self.stack[-1][2])
  self.sections+=is_section
  self.lists+=is_list
  if tag=='a' and in_list:
   self.official_links.add(attrs.get('href'))
   if 'me' not in rel:self.official_without_me.add(attrs.get('href'))
  if tag not in self.VOID_TAGS:self.stack.append((tag,in_section,in_list))
 def handle_endtag(self,tag):
  for index in range(len(self.stack)-1,-1,-1):
   if self.stack[index][0]==tag:
    del self.stack[index:]
    break
 def handle_startendtag(self,tag,attributes):
  self.handle_starttag(tag,attributes)
  self.handle_endtag(tag)

def profile_person(source,name):
 """Resolve the ProfilePage's inline Person or its unique graph reference."""
 schemas=[json.loads(raw) for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>',source,re.S)]
 graph=[item for schema in schemas for item in schema.get('@graph',[schema])]
 profiles=[item for item in graph if item.get('@type')=='ProfilePage']
 assert len(profiles)==1, f'{name}: expected one ProfilePage for identity links'
 entity=profiles[0].get('mainEntity',{})
 if entity.get('@type')=='Person':return entity
 people=[item for item in graph if item.get('@type')=='Person' and item.get('@id')==entity.get('@id')]
 assert len(people)==1, f'{name}: expected one referenced Person for identity links'
 return people[0]

def profile_urls(person,name):
 urls=person.get('sameAs',[])
 assert isinstance(urls,list) and urls and all(isinstance(url,str) and url for url in urls), f'{name}: missing or invalid Person sameAs list'
 return set(urls)

def check_profile_links(source,name,person,approved_person,approved_urls):
 assert (person.get('@id'),person.get('name'))==(approved_person.get('@id'),approved_person.get('name')), f'{name}: profile links use a different Person identity'
 assert profile_urls(person,name)==approved_urls, f'{name}: Person sameAs profiles differ from the English homepage'
 links=ProfileLinks();links.feed(source)
 assert links.rel_me==approved_urls, f'{name}: rel=me profiles differ from Person sameAs'
 if name.endswith('about.html'):
  assert links.sections==links.lists==1, f'{name}: expected one visible official-profile list'
  assert not links.official_without_me, f'{name}: official-profile link lacks rel=me'
  assert links.official_links==approved_urls, f'{name}: visible official profiles differ from Person sameAs'

base=parse(ROOT/'index.html','https://a-samadi.com/')
for lang in ['fa','ar']:
 p=parse(ROOT/lang/'index.html',f'https://a-samadi.com/{lang}/')
 primary_links=[attrs for tag,attrs in p.items if tag=='a' and attrs.get('data-locale-primary')=='en']
 assert len(primary_links)==1 and primary_links[0].get('href')==BASE and primary_links[0].get('hreflang')=='en', f'{lang}: missing primary English homepage link'
 oxfam_links=[attrs for tag,attrs in p.items if tag=='a' and attrs.get('href','').endswith('/work/oxfam-novib.html')]
 oxfam_cards=[attrs for attrs in oxfam_links if 'story-link' in attrs.get('class','').split()]
 assert len(oxfam_cards)==1, f'{lang}: expected one Oxfam work card'
 assert all(attrs['href']==f'{BASE}{lang}/work/oxfam-novib.html' for attrs in oxfam_links), f'{lang}: every Oxfam link must use the localized case study'
 normalized=[]
 skip_primary=False
 in_name_note=False
 name_markup=[]
 for tag,attrs in p.items:
  if tag=='p' and attrs.get('class')=='name-scripts':
   in_name_note=True
  elif in_name_note:
   if tag=='/p':
    in_name_note=False
   else:
    name_markup.append((tag,attrs))
    continue
  if tag=='a' and attrs.get('data-locale-primary')=='en':
   skip_primary=True
   continue
  if skip_primary:
   assert tag=='/a', f'{lang}: unexpected markup inside primary English link'
   skip_primary=False
   continue
  attrs=attrs.copy()
  for local_page in ('#work','work/','studies/rent-own-2026/','tools/before-you-build-ai.html','about.html','press.html','work/appraiva.html','work/royal-abraj.html','work/oxfam-novib.html','writing/ai-home-value-estimates.html','writing/','topics/'):
   if attrs.get('href','').startswith(f'https://a-samadi.com/{lang}/{local_page}'):
    attrs['href']=attrs['href'].replace(f'https://a-samadi.com/{lang}/{local_page}',f'https://a-samadi.com/{local_page}',1)
  normalized.append((tag,attrs))
 assert not skip_primary, f'{lang}: unclosed primary English link'
 assert name_markup==[('bdi',{'lang':'fa'}),('/bdi',{}),('bdi',{'lang':'ar'}),('/bdi',{})], f'{lang}: missing localized name markup'
 assert normalized==base.items, f'{lang}: element or asset mismatch'
 assert p.ids==base.ids and len(p.ids)==len(set(p.ids)), f'{lang}: missing/duplicate section IDs'
 s=(ROOT/lang/'index.html').read_text()
 hero=re.search(r'<section class="hero".*?</section>',s,re.S).group(0)
 for destination in ('about.html','press.html','work/'):
  assert f'href="/{lang}/{destination}"' in hero, f'{lang}: missing localized hero identity link: {destination}'
 assert f'<html lang="{lang}" dir="rtl">' in s
 assert f'rel="canonical" href="https://a-samadi.com/{lang}/"' in s
 scripts=re.findall(r'<script>(.*?)</script>',s,re.S)
 english=re.findall(r'<script>(.*?)</script>',(ROOT/'index.html').read_text(),re.S)
 tr=json.loads((ROOT/'locales'/f'{lang}.json').read_text())
 expected=english[-1].replace("'Resume motion'",json.dumps(tr['Resume motion'],ensure_ascii=False)).replace("'Pause motion'",json.dumps(tr['Pause motion'],ensure_ascii=False))
 assert scripts[-1]==expected, f'{lang}: behavior differs'
 print(f'PASS {lang}: {len(p.items)} matching body elements, all section IDs, assets, links and interaction code')

class HeadSEO(HTMLParser):
 def __init__(self):super().__init__();self.language=None;self.canonicals=[];self.alternates=[];self.robots=[];self.open_graph={};self.twitter_cards=[];self.titles=[];self.descriptions=[];self.headings=[];self._title=False;self._heading=False
 def handle_starttag(self,tag,attributes):
  attrs=dict(attributes)
  if tag=='html':self.language=attrs.get('lang')
  if tag=='title':self.titles.append('');self._title=True
  if tag=='h1':self.headings.append('');self._heading=True
  if tag=='link' and attrs.get('rel')=='canonical':self.canonicals.append(attrs.get('href'))
  if tag=='link' and attrs.get('rel')=='alternate' and attrs.get('hreflang'):
   self.alternates.append((attrs['hreflang'],attrs.get('href')))
  if tag=='meta' and attrs.get('name')=='robots':self.robots.append(attrs.get('content',''))
  if tag=='meta' and attrs.get('name')=='description':self.descriptions.append(attrs.get('content',''))
  if tag=='meta' and attrs.get('property','').startswith('og:'):
   self.open_graph.setdefault(attrs['property'],[]).append(attrs.get('content',''))
  if tag=='meta' and attrs.get('name')=='twitter:card':self.twitter_cards.append(attrs.get('content',''))
 def handle_endtag(self,tag):
  if tag=='title':self._title=False
  if tag=='h1':self._heading=False
 def handle_data(self,data):
  if self._title:self.titles[-1]+=data
  if self._heading:self.headings[-1]+=data

def seo(path):
 metadata=HeadSEO();metadata.feed((ROOT/path).read_text());return metadata

class AssetRefs(HTMLParser):
 def __init__(self):super().__init__();self.refs=[]
 def handle_starttag(self,tag,attributes):
  attrs=dict(attributes)
  for key in ('src','poster','data-src'):
   if attrs.get(key):self.refs.append(attrs[key])
  for key in ('srcset','imagesrcset'):
   if attrs.get(key):
    self.refs.extend(candidate.strip().split(' ')[0] for candidate in attrs[key].split(','))
  if tag=='link' and attrs.get('href') and {'stylesheet','icon','preload','manifest','apple-touch-icon'} & set((attrs.get('rel') or '').split()):
   self.refs.append(attrs['href'])
  if tag=='meta' and (attrs.get('property')=='og:image' or attrs.get('name')=='twitter:image'):
   self.refs.append(attrs.get('content',''))

def check_local_asset(source,ref):
 if not ref or ref.startswith(('data:','#','blob:')):return
 parsed=urlparse(urljoin(urljoin(BASE,str(source)),ref))
 if parsed.netloc not in ('a-samadi.com','www.a-samadi.com'):return
 target=ROOT/unquote(parsed.path).lstrip('/')
 assert target.is_file(), f'{source}: missing local asset {ref}'

namespace='{http://www.sitemaps.org/schemas/sitemap/0.9}'
sitemap=ElementTree.parse(ROOT/'sitemap.xml').getroot()
listed=[item.text for item in sitemap.findall(f'{namespace}url/{namespace}loc')]
assert len(listed)==len(set(listed)), 'duplicate sitemap URL'
seen_titles={};seen_descriptions={}
for url in listed:
 assert url.startswith(BASE), f'unexpected sitemap URL: {url}'
 relative=url.removeprefix(BASE)
 source=Path(relative+('index.html' if not relative or relative.endswith('/') else ''))
 assert (ROOT/source).is_file(), f'missing sitemap page: {url}'
 metadata=seo(source)
 assert len(metadata.titles)==1 and metadata.titles[0].strip(), f'{source}: missing or duplicate title'
 assert len(metadata.descriptions)==1 and metadata.descriptions[0].strip(), f'{source}: missing or duplicate meta description'
 assert len(metadata.headings)==1 and metadata.headings[0].strip(), f'{source}: missing or duplicate h1'
 for value,seen,label in ((metadata.titles[0].strip(),seen_titles,'title'),(metadata.descriptions[0].strip(),seen_descriptions,'description')):
  assert value not in seen, f'{source}: duplicate {label} also used by {seen.get(value)}'
  seen[value]=source
 assert metadata.canonicals==[url], f'non-self-canonical sitemap page: {url}'
 assert metadata.open_graph.get('og:url')==[url], f'{source}: Open Graph URL differs from canonical'
 for property in ('og:title','og:type','og:image'):
  values=metadata.open_graph.get(property,[])
  assert len(values)==1 and values[0], f'{source}: missing or duplicate {property}'
 assert len(metadata.twitter_cards)==1 and metadata.twitter_cards[0], f'{source}: missing or duplicate Twitter card'
 assets=AssetRefs();assets.feed((ROOT/source).read_text())
 for ref in assets.refs:check_local_asset(source,ref)

video_ns='{http://www.google.com/schemas/sitemap-video/1.1}'
watch_pages={BASE+path.relative_to(ROOT).as_posix() for path in (ROOT/'watch').glob('*.html')}
watch_pages.update(BASE+path.relative_to(ROOT).as_posix() for path in (ROOT/'fa/watch').glob('weekly-*.html'))
assert watch_pages <= set(listed), 'watch page missing from sitemap'
from enrich_metadata import ARTICLE_FILMS, video_nodes
article_video_pages = {BASE + 'writing/' + slug + '.html' for slug in ARTICLE_FILMS}
assert article_video_pages <= set(listed), 'article video page missing from sitemap'
for entry in sitemap.findall(f'{namespace}url'):
 url=entry.find(f'{namespace}loc').text
 videos=entry.findall(f'{video_ns}video')
 if url not in watch_pages | article_video_pages:
  assert not videos, f'{url}: unexpected video entry outside a reviewed player page'
  continue
 assert len(videos)==1, f'{url}: expected one sitemap video'
 source=ROOT/url.removeprefix(BASE)
 html=(source).read_text()
 schemas=[json.loads(raw) for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>',html,re.S)]
 films=list(video_nodes(html))
 assert len(films)==1, f'{source}: expected one VideoObject'
 film=films[0]
 fields={'thumbnail_loc':'thumbnailUrl','title':'name','content_loc':'contentUrl'}
 for tag,property in fields.items():
  value=videos[0].findtext(f'{video_ns}{tag}')
  assert value==film[property], f'{source}: video sitemap {tag} differs from VideoObject'
  if tag!='title':check_local_asset(source,value)
 assert film['name']==seo(source).headings[0].strip(), f'{source}: video name differs from visible heading'
 description=videos[0].findtext(f'{video_ns}description')
 assert description and description in html, f'{source}: video description is not visible'

for css in ROOT.rglob('*.css'):
 source=css.relative_to(ROOT)
 for ref in re.findall(r'url\(\s*[\'\"]?([^\)\'\"]+)',css.read_text()):
  check_local_asset(source,ref)

clusters = (
 ('writing/agent-workflow-shared-bottlenecks.html','fa/writing/agent-workflow-shared-bottlenecks.html','ar/writing/agent-workflow-shared-bottlenecks.html'),
 ('writing/building-energy-audit-decisions.html','fa/writing/building-energy-audit-decisions.html','ar/writing/building-energy-audit-decisions.html'),
 ('writing/structured-output-source-checks.html','fa/writing/structured-output-source-checks.html','ar/writing/structured-output-source-checks.html'),
 ('writing/cash-conversion-cycle-clocks.html','fa/writing/cash-conversion-cycle-clocks.html','ar/writing/cash-conversion-cycle-clocks.html'),
 ('writing/ai-research-examination-understanding.html','fa/writing/ai-research-examination-understanding.html','ar/writing/ai-research-examination-understanding.html'),
 ('writing/business-ai-evaluation-cases.html','fa/writing/business-ai-evaluation-cases.html','ar/writing/business-ai-evaluation-cases.html'),
 ('writing/prompt-injection-layered-controls.html','fa/writing/prompt-injection-layered-controls.html','ar/writing/prompt-injection-layered-controls.html'),
 ('writing/building-digital-twin-data-freshness.html','fa/writing/building-digital-twin-data-freshness.html','ar/writing/building-digital-twin-data-freshness.html'),
 ('writing/property-comparables-evidence.html','fa/writing/property-comparables-evidence.html','ar/writing/property-comparables-evidence.html'),
 ('writing/computer-agent-check-result.html','fa/writing/computer-agent-check-result.html','ar/writing/computer-agent-check-result.html'),
 ('writing/dubai-project-escrow-controls.html','fa/writing/dubai-project-escrow-controls.html','ar/writing/dubai-project-escrow-controls.html'),
 ('writing/rag-check-business-records.html','fa/writing/rag-check-business-records.html','ar/writing/rag-check-business-records.html'),
 ('writing/dubai-service-charge-same-rent.html','fa/writing/dubai-service-charge-same-rent.html','ar/writing/dubai-service-charge-same-rent.html'),
 ('writing/ai-agent-permissions-ability-authority.html','fa/writing/ai-agent-permissions-ability-authority.html','ar/writing/ai-agent-permissions-ability-authority.html'),
 ('writing/heat-pump-moves-heat-explained.html','fa/writing/heat-pump-moves-heat-explained.html','ar/writing/heat-pump-moves-heat-explained.html'),
 ('writing/tesla-roadster-flight-claim.html','fa/writing/tesla-roadster-flight-claim.html','ar/writing/tesla-roadster-flight-claim.html'),
 ('writing/ai-agents-shared-notebook.html','fa/writing/ai-agents-shared-notebook.html','ar/writing/ai-agents-shared-notebook.html'),
 ('writing/phone-location-across-street.html','fa/writing/phone-location-across-street.html','ar/writing/phone-location-across-street.html'),
 ('writing/geospatial-ai-map-answer-review.html','fa/writing/geospatial-ai-map-answer-review.html','ar/writing/geospatial-ai-map-answer-review.html'),
 ('writing/bacnet-building-devices-common-language.html','fa/writing/bacnet-building-devices-common-language.html','ar/writing/bacnet-building-devices-common-language.html'),
 ('writing/on-device-ai-scam-warnings-explained.html','fa/writing/on-device-ai-scam-warnings-explained.html','ar/writing/on-device-ai-scam-warnings-explained.html'),
 ('writing/where-wearable-ai-computation-runs.html','fa/writing/where-wearable-ai-computation-runs.html','ar/writing/where-wearable-ai-computation-runs.html'),
 ('writing/building-leak-alert-response-checklist.html','fa/writing/building-leak-alert-response-checklist.html','ar/writing/building-leak-alert-response-checklist.html'),
 ('writing/ai-document-review-claim-evidence-checklist.html','fa/writing/ai-document-review-claim-evidence-checklist.html','ar/writing/ai-document-review-claim-evidence-checklist.html'),
 ('writing/virtual-machine-device-sharing-explained.html','fa/writing/virtual-machine-device-sharing-explained.html','ar/writing/virtual-machine-device-sharing-explained.html'),
 ('writing/why-occupancy-sensor-lights-switch-off.html','fa/writing/why-occupancy-sensor-lights-switch-off.html','ar/writing/why-occupancy-sensor-lights-switch-off.html'),
 ('writing/why-ai-weather-models-need-local-observations.html','fa/writing/why-ai-weather-models-need-local-observations.html','ar/writing/why-ai-weather-models-need-local-observations.html'),
 ('writing/building-laser-scans-point-clouds-explained.html','fa/writing/building-laser-scans-point-clouds-explained.html','ar/writing/building-laser-scans-point-clouds-explained.html'),
 ('writing/ai-inference-memory-movement-explained.html','fa/writing/ai-inference-memory-movement-explained.html','ar/writing/ai-inference-memory-movement-explained.html'),
 ('writing/ai-data-center-site-readiness.html','fa/writing/ai-data-center-site-readiness.html','ar/writing/ai-data-center-site-readiness.html'),
 ('writing/small-ai-models-task-routing-explained.html','fa/writing/small-ai-models-task-routing-explained.html','ar/writing/small-ai-models-task-routing-explained.html'),
 ('writing/dubai-property-tokenisation-explained.html','fa/writing/dubai-property-tokenisation-explained.html','ar/writing/dubai-property-tokenisation-explained.html'),
 ('writing/chatgpt-intelligent-ui-explained.html','fa/writing/chatgpt-intelligent-ui-explained.html','ar/writing/chatgpt-intelligent-ui-explained.html'),
 ('writing/how-building-digital-twins-work.html','fa/writing/how-building-digital-twins-work.html','ar/writing/how-building-digital-twins-work.html'),
 ('writing/property-data-enrichment.html','fa/writing/property-data-enrichment.html','ar/writing/property-data-enrichment.html'),
 ('writing/how-many-coffees-to-break-even.html','fa/writing/how-many-coffees-to-break-even.html','ar/writing/how-many-coffees-to-break-even.html'),
 ('writing/why-ai-loses-earlier-chat-context.html','fa/writing/why-ai-loses-earlier-chat-context.html','ar/writing/why-ai-loses-earlier-chat-context.html'),
 ('writing/why-wifi-is-slow-with-full-bars.html','fa/writing/why-wifi-is-slow-with-full-bars.html','ar/writing/why-wifi-is-slow-with-full-bars.html'),
 ('now.html','fa/now.html','ar/now.html'),
 ('speaking.html','fa/speaking.html','ar/speaking.html'),
 ('writing/how-contactless-cards-work.html','fa/writing/how-contactless-cards-work.html','ar/writing/how-contactless-cards-work.html'),
 ('writing/how-noise-cancellation-works.html','fa/writing/how-noise-cancellation-works.html','ar/writing/how-noise-cancellation-works.html'),
 ('writing/why-usb-c-cables-differ.html','fa/writing/why-usb-c-cables-differ.html','ar/writing/why-usb-c-cables-differ.html'),
 ('writing/how-photo-text-recognition-works.html','fa/writing/how-photo-text-recognition-works.html','ar/writing/how-photo-text-recognition-works.html'),
 ('writing/iphone-duo-price-per-day.html','fa/writing/iphone-duo-price-per-day.html','ar/writing/iphone-duo-price-per-day.html'),
 ('writing/why-full-storage-slows-computer.html','fa/writing/why-full-storage-slows-computer.html','ar/writing/why-full-storage-slows-computer.html'),
 ('tools/before-you-build-ai.html','fa/tools/before-you-build-ai.html','ar/tools/before-you-build-ai.html'),
 ('index.html','fa/index.html','ar/index.html'),
 ('about.html','fa/about.html','ar/about.html'),
 ('work/appraiva.html','fa/work/appraiva.html','ar/work/appraiva.html'),
 ('work/royal-abraj.html','fa/work/royal-abraj.html','ar/work/royal-abraj.html'),
 ('work/oxfam-novib.html','fa/work/oxfam-novib.html','ar/work/oxfam-novib.html'),
 ('writing/ai-cost-per-verified-result.html','fa/writing/ai-cost-per-verified-result.html','ar/writing/ai-cost-per-verified-result.html'),
 ('writing/connected-ai-apps.html','fa/writing/connected-ai-apps.html','ar/writing/connected-ai-apps.html'),
 ('writing/jev-ai-decision-model.html','fa/writing/jev-ai-decision-model.html','ar/writing/jev-ai-decision-model.html'),
 ('writing/index.html','fa/writing/index.html','ar/writing/index.html'),
 ('writing/start-with-the-decision.html','fa/writing/start-with-the-decision.html','ar/writing/start-with-the-decision.html'),
 ('writing/build-ai-run-a-business.html','fa/writing/build-ai-run-a-business.html','ar/writing/build-ai-run-a-business.html'),
 ('writing/passkeys-face-id.html','fa/writing/passkeys-face-id.html','ar/writing/passkeys-face-id.html'),
 ('writing/how-zip-files-work.html','fa/writing/how-zip-files-work.html','ar/writing/how-zip-files-work.html'),
 ('writing/ai-agent-safety-boundaries.html','fa/writing/ai-agent-safety-boundaries.html','ar/writing/ai-agent-safety-boundaries.html'),
 ('writing/ai-human-review-real-estate.html','fa/writing/ai-human-review-real-estate.html','ar/writing/ai-human-review-real-estate.html'),
 ('writing/verify-ai-image-claims.html','fa/writing/verify-ai-image-claims.html','ar/writing/verify-ai-image-claims.html'),
 ('writing/foldable-two-batteries.html','fa/writing/foldable-two-batteries.html','ar/writing/foldable-two-batteries.html'),
 ('writing/ai-home-value-estimates.html','fa/writing/ai-home-value-estimates.html','ar/writing/ai-home-value-estimates.html'),
 ('writing/humanoid-robots-at-home.html','fa/writing/humanoid-robots-at-home.html','ar/writing/humanoid-robots-at-home.html'),
 ('writing/how-satellite-messaging-works.html','fa/writing/how-satellite-messaging-works.html','ar/writing/how-satellite-messaging-works.html'),
 ('writing/incognito-private-browsing.html','fa/writing/incognito-private-browsing.html','ar/writing/incognito-private-browsing.html'),
 ('writing/why-ai-sounds-confident.html','fa/writing/why-ai-sounds-confident.html','ar/writing/why-ai-sounds-confident.html'),
 ('writing/why-phone-stops-charging-at-80.html','fa/writing/why-phone-stops-charging-at-80.html','ar/writing/why-phone-stops-charging-at-80.html'),
 ('writing/ai-rental-yield-cash-flow.html','fa/writing/ai-rental-yield-cash-flow.html','ar/writing/ai-rental-yield-cash-flow.html'),
 ('writing/profitable-but-out-of-cash.html','fa/writing/profitable-but-out-of-cash.html','ar/writing/profitable-but-out-of-cash.html'),
 ('writing/what-accept-cookies-means.html','fa/writing/what-accept-cookies-means.html','ar/writing/what-accept-cookies-means.html'),
)
# The canonical English homepage remains the source of approved profile URLs.
approved_person=profile_person((ROOT/'index.html').read_text(),'index.html')
approved_profile_urls=profile_urls(approved_person,'index.html')
for cluster in clusters:
 urls=[BASE+(name[:-10] if name.endswith('index.html') else name) for name in cluster]
 expected=dict(zip(('en','fa','ar'),urls));expected['x-default']=urls[0]
 for language,name in zip(('en','fa','ar'),cluster):
  metadata=seo(Path(name))
  assert metadata.language==language, f'{name}: language mismatch'
  assert metadata.canonicals==[expected[language]], f'{name}: canonical mismatch'
  assert len(metadata.alternates)==4 and dict(metadata.alternates)==expected, f'{name}: incomplete or non-reciprocal hreflang'
  assert expected[language] in listed, f'{name}: missing from sitemap'
  assert not any('noindex' in directive.lower() for directive in metadata.robots), f'{name}: noindex directive'
  if language!='en' and name.startswith(f'{language}/writing/'):
   body=parse(ROOT/name,expected[language])
   assert any(tag=='a' and attrs.get('href')==expected['en'] and attrs.get('hreflang')=='en' for tag,attrs in body.items), f'{name}: missing visible English writing route'
  if language!='en' and (name.startswith(f'{language}/work/') or name.startswith(f'{language}/tools/')):
   body=parse(ROOT/name,expected[language])
   assert sum(tag=='a' and attrs.get('href')==expected['en'] and attrs.get('hreflang')=='en' and attrs.get('data-locale-primary')=='en' for tag,attrs in body.items)==1, f'{name}: missing primary English work or guide route'
  if name in ('index.html','fa/index.html','ar/index.html') or name.endswith('about.html'):
   source=(ROOT/name).read_text()
   schemas=[json.loads(raw) for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>',source,re.S)]
   graph=[item for schema in schemas for item in schema.get('@graph',[schema])]
   profiles=[item for item in graph if item.get('@type')=='ProfilePage']
   assert len(profiles)==1, f'{name}: expected one ProfilePage'
   profile=profiles[0]
   assert profile.get('url')==expected[language], f'{name}: ProfilePage URL differs from canonical'
   entity=profile.get('mainEntity',{})
   person=entity if entity.get('@type')=='Person' else next((item for item in graph if item.get('@type')=='Person' and item.get('@id')==entity.get('@id')),None)
   assert person and person.get('@id')==BASE+'#person' and person.get('name')=='Ahmadreza Samadi', f'{name}: inconsistent person identity'
   assert person.get('alternateName') == ['Ahmad Samadi'], f'{name}: incorrect canonical Person alias'
   for key in ('url','mainEntityOfPage','description','knowsAbout','worksFor','homeLocation','email','sameAs'):
    expected_value=approved_person.get(key)
    if name=='ar/about.html' and key=='worksFor':
     from site_structure import roles_with_employers
     expected_value=roles_with_employers(expected_value)
    assert person.get(key)==expected_value, f'{name}: inconsistent shared Person field {key}'
   assert [(r.get('roleName'),r.get('startDate'),r.get('worksFor',{}).get('@id')) for r in person['worksFor']] == [
       ('Co-Founder & CTO',None,BASE+'#appraiva'),
       ('Co-Founder & CEO','2022',BASE+'#royal-abraj')], f'{name}: incorrect employment timeline'
   assert {'https://www.instagram.com/ahmadreza.samadi/','https://www.linkedin.com/in/ahmadreza-samadi/'} <= set(person.get('sameAs',[])), f'{name}: missing official social identity link'
   check_profile_links(source,name,profile_person(source,name),approved_person,approved_profile_urls)
   modified=profile.get('dateModified')
   if modified:
    parsed=datetime.fromisoformat(modified)
    assert 'T' in modified and parsed.tzinfo is not None, f'{name}: dateModified needs time and timezone'
   if name in ('index.html','fa/index.html','ar/index.html'):
    updated=re.search(r'<meta property="og:updated_time" content="([^"]+)"',source)
    from answer_resources import REVISIONS
    assert updated and modified==REVISIONS.get(name, updated[1]) and datetime.fromisoformat(updated[1])<=parsed, f'{name}: ProfilePage and Open Graph update times differ'
    if name in ('fa/index.html','ar/index.html'):
     locale=name[:2]
     expected_modified=json.loads((ROOT/'locales'/f'{locale}.json').read_text())['Homepage modified']
     assert updated[1]==expected_modified and modified==REVISIONS.get(name,expected_modified), f'{name}: localized homepage modification time differs from source'
for name in ('writing/index.html','fa/writing/index.html','ar/writing/index.html'):
 source=(ROOT/name).read_text()
 schemas=[json.loads(raw) for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>',source,re.S)]
 collections=[item for schema in schemas for item in schema.get('@graph',[schema]) if item.get('@type')=='CollectionPage']
 assert len(collections)==1, f'{name}: expected one CollectionPage'
 collection=collections[0]
 item_list=collection.get('mainEntity',{})
 assert item_list.get('@type')=='ItemList', f'{name}: missing ItemList'
 cards=[(urljoin(BASE,href),unescape(title.strip())) for href,title in re.findall(r'<article>\s*<h2><a href="([^"]+)"[^>]*>(.*?)</a></h2>',source,re.S)]
 assert len(cards)==source.count('<article>'), f'{name}: an article card has no matching heading link'
 assert cards and len(cards)==len(set(url for url,_ in cards)), f'{name}: missing or duplicate visible cards'
 assert all(url in listed for url,_ in cards), f'{name}: visible card URL missing from sitemap'
 items=item_list.get('itemListElement',[])
 assert item_list.get('numberOfItems')==len(cards)==len(items), f'{name}: ItemList count differs from visible cards'
 for position,((url,title),item) in enumerate(zip(cards,items),1):
  assert (item.get('@type'),item.get('position'),item.get('url'),item.get('name'))==('ListItem',position,url,title), f'{name}: ItemList differs from visible card {position}'
 print(f'PASS {name}: {len(cards)} visible writing cards match ItemList')
for lang in ('fa','ar'):
 for source,local_target,old_english_target in (
  (f'{lang}/writing/index.html',f'{lang}/work/oxfam-novib.html','work/oxfam-novib.html'),
  (f'{lang}/writing/ai-cost-per-verified-result.html',f'{lang}/tools/before-you-build-ai.html','tools/before-you-build-ai.html'),
 ):
  url=BASE+(source[:-10] if source.endswith('index.html') else source)
  links=[attrs.get('href') for tag,attrs in parse(ROOT/source,url).items if tag=='a']
  assert links.count(BASE+local_target)==1, f'{source}: expected one link to translated {local_target}'
  assert BASE+old_english_target not in links, f'{source}: stale English-only link to {old_english_target}'
print('PASS localized links: Oxfam hubs and AI-cost guides use translated destinations')
article_pages=sorted(path for path in ROOT.glob('**/writing/*.html') if path.name!='index.html')
for path in article_pages:
 source=path.read_text()
 schemas=[json.loads(raw) for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>',source,re.S)]
 articles=[item for schema in schemas for item in schema.get('@graph',[schema]) if item.get('@type')=='Article']
 assert len(articles)==1 and articles[0].get('description','').strip(), f'{path.relative_to(ROOT)}: missing Article description'
 relative=path.relative_to(ROOT)
 language=relative.parts[0] if relative.parts[0] in ('fa','ar') else 'en'
 biography=BASE+(f'{language}/' if language!='en' else '')+'about.html'
 author=articles[0].get('author',{})
 assert author.get('@type')=='Person' and author.get('@id')==BASE+'#person', f'{relative}: inconsistent author entity'
 assert author.get('name')=='Ahmadreza Samadi' and author.get('url')==BASE+'about.html', f'{relative}: inconsistent canonical author'
 article_url=articles[0].get('url')
 assert article_url in listed, f'{relative}: article URL missing from sitemap'
 if language in ('fa','ar'):
  english_url=BASE+'writing/'+path.name
  expected_translation={'@id': english_url+'#article'}
  assert articles[0].get('translationOfWork')==expected_translation, f'{relative}: missing or incorrect English original in Article schema'
 body=parse(path,article_url)
 assert any(tag=='a' and attrs.get('href')==biography and 'author' in attrs.get('rel','').split() for tag,attrs in body.items), f'{relative}: missing visible author link'
print(f'PASS article metadata: {len(article_pages)} articles have descriptions and one shared, visibly linked author')
print(f'PASS SEO: {len(listed)} self-canonical sitemap URLs and {len(clusters)} reciprocal language clusters')
