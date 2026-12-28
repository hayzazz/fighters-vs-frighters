// All the game can reach outside its own window: its save file (js/save.js) and the way out (Quit game in the main menu)
const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('FOF_DESKTOP', { read: () => ipcRenderer.sendSync('save:read'), write: text => ipcRenderer.sendSync('save:write', String(text)), broken: text => ipcRenderer.sendSync('save:broken', String(text)), quit: () => ipcRenderer.send('app:quit') });
