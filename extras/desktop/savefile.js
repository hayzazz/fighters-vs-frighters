// The save on disk. Written so that a crash or a power cut in the middle never costs more than the last change:
// the new text goes into a temporary file first and only then takes the place of the old one, and the old one stays behind as save.bak.json.
const fs = require('fs'), path = require('path');
module.exports = function saveFile(dir) {
  const MAIN = path.join(dir, 'save.json'), BAK = path.join(dir, 'save.bak.json'), TMP = path.join(dir, 'save.tmp'), BROKEN = path.join(dir, 'save.broken.json');
  const read = f => { try { return fs.readFileSync(f, 'utf8'); } catch (e) { return null; } }, fine = t => { try { return !!JSON.parse(t).data; } catch (e) { return false; } };
  return {
    dir, read: () => [read(MAIN), read(BAK)],
    write(text) {
      if (!fine(text)) return false;
      try {
        fs.mkdirSync(dir, { recursive: true }); const f = fs.openSync(TMP, 'w'); try { fs.writeSync(f, text); fs.fsyncSync(f); } finally { fs.closeSync(f); }
        const old = read(MAIN); if (old && fine(old)) fs.copyFileSync(MAIN, BAK); fs.renameSync(TMP, MAIN); return true;
      } catch (e) { console.error('could not save:', e.message); return false; }
    },
    broken(text) { try { fs.writeFileSync(BROKEN, String(text)); } catch (e) { /* nothing more to be done */ } }
  };
};
