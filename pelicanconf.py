#!/usr/bin/env python
# -*- coding: utf-8 -*- #

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from japanese_ruby import JapaneseRubyExtension
from tripmap import TripExtension
from imaging.photoswipe import PhotoSwipeImageExtension
from imaging.gallery import category_getter, image_getter, landing_image_getter
from imaging.thumbnailgen import profile_image_getter

AUTHOR = 'Pengcheng Xu'
SITENAME = 'Pengcheng Xu'
SITEURL = 'https://jsteward.moe'

COMMIT = os.environ['COMMIT'][:7]
TRIPMAP_VERSION = os.environ.get('TRIPMAP_VERSION', COMMIT)
BASEMAP_VERSION = os.environ.get('BASEMAP_VERSION', COMMIT)

PATH = 'content'
OUTPUT_PATH = os.environ['out']

TIMEZONE = 'Asia/Shanghai'

DEFAULT_LANG = 'en'

THEME = 'theme'

FEED_ALL_ATOM = 'feeds/all.atom.xml'
CATEGORY_FEED_ATOM = 'feeds/{slug}.atom.xml'
TRANSLATION_FEED_ATOM = None
AUTHOR_FEED_ATOM = None
AUTHOR_FEED_RSS = None

DISQUS_SITENAME = "jsteward"
ANALYTICS = '''
<!-- Cloudflare Web Analytics --><script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "186b51cd5c0b40cd97940589dc4916d5"}'></script><!-- End Cloudflare Web Analytics -->
'''

# Blogroll
LINKS = (
    ('About & Contact', '/index.html'),
    ('Gentoo', 'https://www.gentoo.org'),
    ('NixOS', 'https://nixos.org/'),
    ('Pelican', 'http://getpelican.com/'),
    ('TUNA @ THU', 'https://tuna.moe/'),
)

# Social widget
SOCIAL = (
    ('github', 'https://github.com/KireinaHoro'),
    ('instagram', 'https://www.instagram.com/khjsteward/'),
    ('linkedin', 'https://www.linkedin.com/in/pengcheng-xu-6a241a9a/'),
    ('google scholar', 'https://scholar.google.com/citations?hl=de&user=h6ZFXyEAAAAJ'),
    ('orcid', 'https://orcid.org/0000-0002-2724-7893'),
)

DEFAULT_PAGINATION = 5

DEFAULT_METADATA = {
    'status': 'draft',
}

MARKDOWN = {
    'extensions': [f'markdown.extensions.{x}' for x in [
        'codehilite',
        'fenced_code',
        'meta',
        'attr_list',
        'md_in_html',
    ]] + [
        JapaneseRubyExtension(),
        TripExtension(
            OUTPUT_PATH,
            directory=os.environ.get("TRIPMAP_DATA", Path(__file__).parent / "tripmap-data"),
            credits={
                "kansai-2026": (
                    '<a href="/kansai.osm.json.gz" download '
                    'data-attribution="Rail graph © OpenStreetMap contributors · ODbL">'
                    'Rail graph ↓</a> | '
                    '<a href="https://project-osrm.org/" '
                    'data-attribution="Approximate route via OSRM · © OpenStreetMap contributors (ODbL)">'
                    'OSRM</a>'
                ),
            },
        ),
        PhotoSwipeImageExtension(inputdir=PATH, outputdir=OUTPUT_PATH),
    ],
    'output_format': 'html5',
    'extension_configs': {
        'markdown.extensions.toc': {'title': 'Table of Contents'},
    }
}

# use index.html for personal introduction and place blog index at a separate place
INDEX_SAVE_AS = 'blog_index.html'

# Uncomment following line if you want document-relative URLs when developing
#RELATIVE_URLS = True

# use short date format
DEFAULT_DATE_FORMAT = '%d/%m/%y %H:%M'

JINJA_GLOBALS = {
    "get_gallery_categories": category_getter(PATH),
    "get_gallery_images": image_getter(PATH, OUTPUT_PATH),
    "get_landing_gallery_images": landing_image_getter(PATH, OUTPUT_PATH),
    "get_profile_image": profile_image_getter(PATH, OUTPUT_PATH),
}
