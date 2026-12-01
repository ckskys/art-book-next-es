set -e
git add -A
git -c user.name=ckskys -c user.email=ckskys@users.noreply.github.com commit -m "Fix 4:3 handheld rendering: splash contain + 4:3 splash art, rebuild menu text-input assets

- splash.xml: default splash image minSize(cover) -> maxSize(contain) so 16:9 art is no longer cropped to 75% width on a 4:3 screen
- add _inc/images/pixel/miku-splash-16x9.png (archived 16:9 source art)
- _inc/images/pixel/miku-splash.png: re-laid-out to 960x720 (4:3) so the splash fills a 4:3 panel with no letterbox and no clipping
- _inc/images/menu-textinput.png / -menu-textinput-active.png: replace 48x48 palette+tRNS PNGs (decoded as a solid white block by ES-DE) with 96x96 32-bit RGBA pixel-art frames
- docs/preview-fix: before/after preview renders; docs/tools: generator scripts" 2>&1 | tail -5
git log --oneline -1
git remote -v | head -4
