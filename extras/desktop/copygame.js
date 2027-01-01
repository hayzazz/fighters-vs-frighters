// takes the published game (release/, made by tools/release.py) into desktop/game
const fs = require('fs'), path = require('path'), from = path.join(__dirname, '..', 'release'), to = path.join(__dirname, 'game');
if (!fs.existsSync(path.join(from, 'index.html'))) { console.error('release/ is missing: run  python3 tools/release.py  first'); process.exit(1); }
fs.rmSync(to, { recursive: true, force: true }); fs.cpSync(from, to, { recursive: true }); console.log('desktop/game is up to date');
