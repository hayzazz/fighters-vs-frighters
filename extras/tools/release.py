"""Makes the version you publish: release/ holds index.html, one minified game.js, the packed sprites and sounds, the icons, the loading picture and PeerJS (js/vendor, for online play), nothing else.
    python3 extras/tools/release.py        (needs Node.js for the minifier; without it the scripts are only joined together)
Zip the CONTENTS of release/ and upload that zip to itch.io, Newgrounds, your own site ... or just open release/index.html."""
import os, re, shutil, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'release'); GAME = os.path.dirname(ROOT)


def esbuild(text, loader):
    for cmd in (['esbuild'], ['npx', '--yes', 'esbuild@0.25']):
        try: r = subprocess.run([*cmd, '--minify', '--target=' + ('es2020' if loader == 'js' else 'safari14'), '--loader=' + loader], input=text.encode(), capture_output=True)
        except FileNotFoundError: continue
        if r.returncode == 0: return r.stdout.decode().strip()
        if r.stderr: print(r.stderr.decode()[:600])
    print('minifier not found: joining only'); return text


def main():
    html = open(os.path.join(GAME, 'index.html'), encoding='utf8').read(); shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    tags = re.findall(r'<script src="([^"]+)"></script>\n?', html); js = '\n'.join(open(os.path.join(GAME, f), encoding='utf8').read() for f in tags)
    open(os.path.join(OUT, 'game.js'), 'w', encoding='utf8').write(esbuild(js, 'js') + '\n')
    html = re.sub(r'(<script src="[^"]+"></script>\s*)+', '<script src="game.js"></script>', html); html = re.sub(r'<style>(.*?)</style>', lambda m: '<style>' + esbuild(m[1], 'css') + '</style>', html, flags=re.S)
    html = re.sub(r'<!--.*?-->', '', html, flags=re.S); html = re.sub(r'\n\s+', '\n', html); open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(html)
    for d in ('sprites', 'icons', 'pics'): shutil.copytree(os.path.join(GAME, d), os.path.join(OUT, d), ignore=shutil.ignore_patterns('*.js'))
    shutil.copytree(os.path.join(GAME, 'sounds'), os.path.join(OUT, 'sounds'))
    shutil.copytree(os.path.join(GAME, 'js', 'vendor'), os.path.join(OUT, 'js', 'vendor'))      # PeerJS, fetched only when somebody opens Online multiplayer
    shutil.copy(os.path.join(GAME, 'manifest.webmanifest'), OUT); n = [os.path.join(r, f) for r, _, fs in os.walk(OUT) for f in fs]; print('release/: %d files, %.2f MB, game.js %.0f KB' % (len(n), sum(map(os.path.getsize, n)) / 1e6, os.path.getsize(os.path.join(OUT, 'game.js')) / 1e3))


if __name__ == '__main__': main()
