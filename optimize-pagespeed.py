#!/usr/bin/env python3
"""
CBSE PageSpeed Optimizer - Comprehensive
Targets: CSS purge, Font Awesome → inline SVG, image optimization,
JS defer/async, preconnect hints, critical CSS extraction.
Goal: PageSpeed 85+
"""

import re
import os
import json

def optimize():
    with open('index.html', 'r', encoding='utf-8') as f:
        html = f.read()

    original_size = len(html)
    print(f"Original HTML size: {original_size:,} bytes")

    # =========================================================================
    # 1. ADD PRECONNECT HINTS for CDNs
    # =========================================================================
    print("\n[1] Adding preconnect hints...")

    preconnect_cdn = '<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>\n'
    preconnect_cdnjs = '<link rel="preconnect" href="https://cdnjs.cloudflare.com" crossorigin>\n'

    # Insert after existing preconnect for fonts.googleapis.com
    if 'preconnect" href="https://cdn.jsdelivr.net"' not in html:
        html = html.replace(
            '<link rel="preconnect" href="https://fonts.googleapis.com">',
            '<link rel="preconnect" href="https://fonts.googleapis.com">\n' +
            preconnect_cdn + preconnect_cdnjs
        )
        print("   Added preconnect for cdn.jsdelivr.net and cdnjs.cloudflare.com")

    # =========================================================================
    # 2. FIX LCP IMAGE PRELOAD - point to correct hero image (115104.webp)
    # =========================================================================
    print("\n[2] Fixing LCP image preload...")

    # The existing preload points to 093713-copy.webp but the LCP is 115104.webp
    old_preload = '<link rel="preload" data-rocket-preload as="image" href="img/093713-copy.webp" fetchpriority="high">'
    new_preload = '<link rel="preload" as="image" href="img/115104.webp" fetchpriority="high">'
    html = html.replace(old_preload, new_preload)
    print("   Fixed preload to point to actual LCP hero image (115104.webp)")

    # =========================================================================
    # 3. REPLACE FONT AWESOME WITH INLINE SVGs
    # =========================================================================
    print("\n[3] Replacing Font Awesome with inline SVGs...")

    # Only 2 icons used: fa-caret-down and fa-caret-right
    # Remove the Font Awesome CSS link entirely
    fa_link = '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/5.15.4/css/all.min.css" crossorigin="anonymous" referrerpolicy="no-referrer">'

    # SVG replacements for the FA icons (Font Awesome 5 Free)
    svg_caret_down = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 512" width="1em" height="1em" fill="currentColor" style="display:inline-block;vertical-align:middle"><path d="M31.3 192h257.3c17.8 0 26.7 21.5 14.1 34.1L174.1 354.8c-7.8 7.8-20.5 7.8-28.3 0L17.2 226.1C4.6 213.5 13.5 192 31.3 192z"/></svg>'
    svg_caret_right = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 192 512" width="1em" height="1em" fill="currentColor" style="display:inline-block;vertical-align:middle"><path d="M0 384.662V127.338c0-17.818 21.543-26.741 34.142-14.142l128.662 128.662c7.81 7.81 7.81 20.474 0 28.284L34.142 398.804C21.543 411.404 0 402.48 0 384.662z"/></svg>'

    # Replace all <i class="...fa-caret-down..."></i> patterns
    html = re.sub(
        r'<i\s+class="[^"]*fa-caret-down[^"]*"[^>]*>\s*</i>',
        svg_caret_down,
        html
    )
    html = re.sub(
        r'<i\s+class="[^"]*fa-caret-right[^"]*"[^>]*>\s*</i>',
        svg_caret_right,
        html
    )

    # Remove the Font Awesome stylesheet link
    html = html.replace(fa_link, '<!-- Font Awesome removed: using inline SVGs -->')
    print("   Replaced fa-caret-down and fa-caret-right with inline SVGs")
    print("   Removed Font Awesome CSS (saved ~80KB network request)")

    # =========================================================================
    # 4. CLEAN ALL DATA-ATTRIBUTES FROM IMG TAGS
    # =========================================================================
    print("\n[4] Cleaning data-attributes from images...")

    def clean_img_data_attrs(match):
        img = match.group(0)
        # Remove all data-* attributes
        img = re.sub(r'\s+data-[a-z][a-z0-9-]*="[^"]*"', '', img)
        # Also remove data-* attributes with JSON-encoded values (data-image-meta etc)
        img = re.sub(r"\s+data-[a-z][a-z0-9-]*='[^']*'", '', img)
        return img

    before_count = len(re.findall(r'data-[a-z]', html))
    html = re.sub(r'<img[^>]+>', clean_img_data_attrs, html)
    after_count = len(re.findall(r'data-[a-z]', html))
    print(f"   Removed {before_count - after_count} data-attribute instances from img tags")

    # =========================================================================
    # 5. OPTIMIZE IMAGE LOADING ATTRIBUTES
    # =========================================================================
    print("\n[5] Optimizing image loading attributes...")

    # Track which images we've processed
    img_count = [0]
    lcp_done = [False]

    def optimize_img_tag(match):
        img = match.group(0)
        img_count[0] += 1

        # Skip tracking pixels
        if 'facebook.com/tr' in img or 'width="1"' in img:
            return img

        # First real content image (115104.webp - the hero) keeps fetchpriority="high"
        if 'fetchpriority="high"' in img:
            lcp_done[0] = True
            # Make sure it doesn't have loading=lazy
            img = img.replace(' loading="lazy"', '')
            return img

        # All other images get loading="lazy" if they don't have it
        if 'loading=' not in img and 'fetchpriority=' not in img:
            img = img.replace('<img ', '<img loading="lazy" ')

        return img

    html = re.sub(r'<img[^>]+>', optimize_img_tag, html)
    print(f"   Processed {img_count[0]} img tags")
    print(f"   LCP image has fetchpriority=high, all others have loading=lazy")

    # =========================================================================
    # 6. DEFER SWIPER CSS & JS
    # =========================================================================
    print("\n[6] Deferring Swiper loading...")

    # Defer Swiper CSS
    html = html.replace(
        '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swiper@11/swiper-bundle.min.css">',
        '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swiper@11/swiper-bundle.min.css" media="print" onload="this.media=\'all\'">\n<noscript><link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swiper@11/swiper-bundle.min.css"></noscript>'
    )

    # Defer Swiper JS
    html = html.replace(
        '<script src="https://cdn.jsdelivr.net/npm/swiper@11/swiper-bundle.min.js"></script>',
        '<script src="https://cdn.jsdelivr.net/npm/swiper@11/swiper-bundle.min.js" defer></script>'
    )
    print("   Swiper CSS deferred with media=print trick")
    print("   Swiper JS deferred")

    # =========================================================================
    # 7. LOAD LOTTIE ASYNC
    # =========================================================================
    print("\n[7] Loading Lottie async...")

    html = html.replace(
        '<script src="https://cdnjs.cloudflare.com/ajax/libs/lottie-web/5.12.2/lottie.min.js" crossorigin="anonymous" referrerpolicy="no-referrer">',
        '<script src="https://cdnjs.cloudflare.com/ajax/libs/lottie-web/5.12.2/lottie.min.js" crossorigin="anonymous" referrerpolicy="no-referrer" defer>'
    )
    print("   Lottie JS set to defer (non-render-blocking)")

    # =========================================================================
    # 8. EXTRACT CRITICAL CSS & DEFER THE REST
    # =========================================================================
    print("\n[8] Extracting critical CSS...")

    # The main inline style block (elementor-frontend-inline-css) is 265KB
    # Extract it as an external file and load it deferred
    style_match = re.search(
        r'<style id="elementor-frontend-inline-css">(.*?)</style>',
        html, re.DOTALL
    )

    if style_match:
        full_inline_css = style_match.group(1)

        # Extract critical CSS: font-face, root vars, body, hero section styles
        critical_parts = []

        # Font-face declarations
        font_faces = re.findall(r'@font-face\s*\{[^}]+\}', full_inline_css)
        critical_parts.extend(font_faces)

        # CSS custom properties (:root and .elementor-kit)
        kit_match = re.search(r'\.elementor-kit-7\s*\{[^}]+\}', full_inline_css)
        if kit_match:
            critical_parts.append(kit_match.group(0))

        # Body styles
        body_matches = re.findall(r'body(?:\s*,\s*\.elementor-page)?\s*\{[^}]+\}', full_inline_css)
        critical_parts.extend(body_matches)

        # Key layout classes needed immediately
        critical_selectors = [
            r'\.elementor-section\s*\{[^}]+\}',
            r'\.elementor-container\s*\{[^}]+\}',
            r'\.elementor-column\s*\{[^}]+\}',
            r'\.elementor-column-wrap\s*\{[^}]+\}',
            r'\.elementor-widget-wrap\s*\{[^}]+\}',
            r'\.elementor-widget\s*\{[^}]+\}',
            r'\.elementor-element\s*\{[^}]+\}',
            r'\.elementor-row\s*\{[^}]+\}',
            r'\.elementor-inner\s*\{[^}]+\}',
            r'\.elementor-section-wrap\s*\{[^}]+\}',
            r'\.elementor-widget-image\s+img\s*\{[^}]+\}',
            r'\.elementor-widget-heading\s[^{]*\{[^}]+\}',
        ]
        for sel in critical_selectors:
            matches = re.findall(sel, full_inline_css)
            critical_parts.extend(matches)

        critical_css = '\n'.join(critical_parts)

        # Save full CSS as external file
        os.makedirs('css', exist_ok=True)
        with open('css/elementor-inline.css', 'w', encoding='utf-8') as f:
            f.write(full_inline_css)

        # Replace massive inline style with critical + deferred load
        replacement = (
            f'<style id="elementor-frontend-inline-css">{critical_css}</style>\n'
            '<link rel="stylesheet" href="css/elementor-inline.css" media="print" onload="this.media=\'all\'">\n'
            '<noscript><link rel="stylesheet" href="css/elementor-inline.css"></noscript>'
        )
        html = html.replace(style_match.group(0), replacement)
        print(f"   Extracted {len(full_inline_css):,} bytes of inline CSS to css/elementor-inline.css")
        print(f"   Critical CSS kept inline: {len(critical_css):,} bytes")

    # =========================================================================
    # 9. DEFER BUNDLE CSS FILES
    # =========================================================================
    print("\n[9] Deferring bundle CSS files...")

    # bundle-b13091e48a.css (464KB) - defer it, keep only critical inline
    html = html.replace(
        '<link rel="stylesheet" id="all-css-8bcb127fcdfd4995fb4110f3868b7056" href="css/bundle-b13091e48a.css" type="text/css" media="all">',
        '<link rel="stylesheet" id="all-css-8bcb127fcdfd4995fb4110f3868b7056" href="css/bundle-b13091e48a.css" type="text/css" media="print" onload="this.media=\'all\'">\n<noscript><link rel="stylesheet" href="css/bundle-b13091e48a.css"></noscript>'
    )

    # bundle-fef058121c.css (33KB) - also defer
    html = html.replace(
        '<link rel="stylesheet" id="all-css-15d4a3c6fa961bc3190891a59f7692a4" href="css/bundle-fef058121c.css" type="text/css" media="all">',
        '<link rel="stylesheet" id="all-css-15d4a3c6fa961bc3190891a59f7692a4" href="css/bundle-fef058121c.css" type="text/css" media="print" onload="this.media=\'all\'">\n<noscript><link rel="stylesheet" href="css/bundle-fef058121c.css"></noscript>'
    )
    print("   Both bundle CSS files deferred with media=print trick")

    # =========================================================================
    # 10. REMOVE REDUNDANT DUPLICATE LCP IMAGE
    # =========================================================================
    print("\n[10] Checking for duplicate images...")

    # There are 2 identical img tags for 115104.webp (responsive + non-responsive)
    # The first one has srcset, the second is the fallback inside <noscript>-like structure
    # Keep both but ensure only one has fetchpriority

    # Remove redundant srcset pointing to same file at different "sizes"
    # srcset="img/115104.webp 800w, img/115104.webp 263w, img/115104.webp 768w" - same file!
    html = re.sub(
        r'\s*srcset="img/115104\.webp\s+\d+w(?:,\s*img/115104\.webp\s+\d+w)*"',
        '',
        html
    )
    html = re.sub(
        r'\s*sizes="\(max-width:\s*800px\)\s*100vw,\s*800px"',
        '',
        html
    )
    print("   Cleaned up redundant srcset attributes")

    # =========================================================================
    # 11. ADD INLINE SVG CSS FOR ICON STYLING
    # =========================================================================
    print("\n[11] Adding inline SVG icon styles...")

    # Add minimal CSS for the inline SVG icons in the FAQ accordion
    svg_icon_css = """<style>.faq-icon-svg{width:1em;height:1em;fill:currentColor;display:inline-block;vertical-align:middle;transition:transform 0.3s ease}</style>"""

    # Insert just before </head>
    html = html.replace('</head>', svg_icon_css + '\n</head>')

    # =========================================================================
    # FINAL: Write optimized HTML
    # =========================================================================
    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(html)

    final_size = len(html)
    saved = original_size - final_size
    print(f"\n{'='*60}")
    print(f"OPTIMIZATION COMPLETE")
    print(f"{'='*60}")
    print(f"Original: {original_size:,} bytes ({original_size//1024}KB)")
    print(f"Optimized: {final_size:,} bytes ({final_size//1024}KB)")
    print(f"Saved: {saved:,} bytes ({saved//1024}KB) from HTML")
    print(f"Additional savings: ~80KB Font Awesome CSS eliminated")
    print(f"Deferred: ~500KB CSS, ~150KB JS from critical path")

if __name__ == '__main__':
    optimize()
