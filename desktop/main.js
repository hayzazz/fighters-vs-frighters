// FIGHTERS VS FRIGHTERS for Windows and macOS: the same game in a window of its own, with its save in a real file.
//   Windows: %APPDATA%\Fighters vs Frighters\saves\save.json        macOS: ~/Library/Application Support/Fighters vs Frighters/saves/save.json
const { app, BrowserWindow, ipcMain, Menu } = require('electron'), path = require('path'), fs = require('fs'), saveFile = require('./savefile');
const HOME = path.join(process.env.FOF_HOME || app.getPath('appData'), 'Fighters vs Frighters'); app.setName('Fighters vs Frighters'); app.setPath('userData', path.join(HOME, 'browser'));      // the browser's own files stay out of the way of the saves (FOF_HOME is for tests)
const OLD = path.join(process.env.FOF_HOME || app.getPath('appData'), 'Fight or Fright', 'saves'), NEW = path.join(HOME, 'saves'); try { if (fs.existsSync(OLD) && !fs.existsSync(NEW)) { fs.mkdirSync(HOME, { recursive: true }); fs.cpSync(OLD, NEW, { recursive: true }); } } catch (e) {}      // the name before v74: saves come along
const save = saveFile(path.join(HOME, 'saves'));
ipcMain.on('save:read', e => { e.returnValue = save.read(); }); ipcMain.on('save:write', (e, t) => { e.returnValue = save.write(t); }); ipcMain.on('save:broken', (e, t) => { save.broken(t); e.returnValue = true; });
ipcMain.on('app:quit', () => app.quit());
let win = null;
function open() {
  win = new BrowserWindow({ width: 1280, height: 720, minWidth: 640, minHeight: 360, backgroundColor: '#000000', title: 'Fighters vs Frighters', icon: path.join(__dirname, 'game', 'icons', 'icon-512.png'), webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, nodeIntegration: false, sandbox: true, devTools: !app.isPackaged, backgroundThrottling: false, autoplayPolicy: 'no-user-gesture-required' } });
  win.webContents.setWindowOpenHandler(() => ({ action: 'deny' })); win.webContents.on('will-navigate', e => e.preventDefault());
  win.webContents.on('before-input-event', (e, k) => { if (k.type === 'keyDown' && (k.key === 'F11' || k.alt && k.key === 'Enter')) { win.setFullScreen(!win.isFullScreen()); e.preventDefault(); } });
  win.on('closed', () => { win = null; }); win.loadFile(path.join(__dirname, 'game', 'index.html'));
}
if (!app.requestSingleInstanceLock()) app.quit();      // two copies of the game would write the same save
else {
  app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
  app.whenReady().then(() => { if (process.platform !== 'darwin') Menu.setApplicationMenu(null); open(); }); app.on('window-all-closed', () => app.quit());
}
