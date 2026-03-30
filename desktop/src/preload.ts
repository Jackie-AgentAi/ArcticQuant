import { contextBridge, ipcRenderer } from 'electron';

contextBridge.exposeInMainWorld('electronAPI', {
  getApiBase: () => ipcRenderer.invoke('get-api-base'),
  setApiBase: (url: string) => ipcRenderer.invoke('set-api-base', url),
  
  getSetting: (key: string) => ipcRenderer.invoke('get-setting', key),
  setSetting: (key: string, value: unknown) => ipcRenderer.invoke('set-setting', key, value),
  
  showNotification: (title: string, body: string) => 
    ipcRenderer.invoke('show-notification', title, body),

  onNavigate: (callback: (path: string) => void) => {
    ipcRenderer.on('navigate', (_, path) => callback(path));
  },

  onExportReport: (callback: () => void) => {
    ipcRenderer.on('export-report', () => callback());
  },

  platform: process.platform,
  version: process.env.npm_package_version || '1.0.0',
});

declare global {
  interface Window {
    electronAPI: {
      getApiBase: () => Promise<string>;
      setApiBase: (url: string) => Promise<boolean>;
      getSetting: (key: string) => Promise<unknown>;
      setSetting: (key: string, value: unknown) => Promise<boolean>;
      showNotification: (title: string, body: string) => Promise<boolean>;
      onNavigate: (callback: (path: string) => void) => void;
      onExportReport: (callback: () => void) => void;
      platform: string;
      version: string;
    };
  }
}
