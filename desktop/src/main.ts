import { app, BrowserWindow, ipcMain, Menu, Tray, shell, dialog } from 'electron';
import { autoUpdater } from 'electron-updater';
import Store from 'electron-store';
import * as path from 'path';

const store = new Store();
let mainWindow: BrowserWindow | null = null;
let tray: Tray | null = null;

const isDev = process.env.NODE_ENV === 'development';
const API_BASE = store.get('apiBase', 'http://localhost:8000') as string;

function createWindow(): void {
  const windowState = store.get('windowState', {
    width: 1400,
    height: 900,
    x: undefined,
    y: undefined,
  }) as { width: number; height: number; x?: number; y?: number };

  mainWindow = new BrowserWindow({
    ...windowState,
    minWidth: 1200,
    minHeight: 700,
    title: 'ArcticQuant',
    icon: path.join(__dirname, '../assets/icon.png'),
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js'),
    },
    show: false,
    backgroundColor: '#f5f7fa',
  });

  mainWindow.once('ready-to-show', () => {
    mainWindow?.show();
  });

  if (isDev) {
    mainWindow.loadURL('http://localhost:3000');
    mainWindow.webContents.openDevTools();
  } else {
    const frontendPath = path.join(process.resourcesPath, 'frontend', 'index.html');
    mainWindow.loadFile(frontendPath);
  }

  mainWindow.on('close', (event) => {
    if (store.get('minimizeToTray', true)) {
      event.preventDefault();
      mainWindow?.hide();
    }
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });

  mainWindow.on('resize', saveWindowState);
  mainWindow.on('move', saveWindowState);
}

function saveWindowState(): void {
  if (mainWindow) {
    const bounds = mainWindow.getBounds();
    store.set('windowState', bounds);
  }
}

function createTray(): void {
  const iconPath = path.join(__dirname, '../assets/tray-icon.png');
  tray = new Tray(iconPath);

  const contextMenu = Menu.buildFromTemplate([
    {
      label: '打开主窗口',
      click: () => mainWindow?.show(),
    },
    {
      label: '查看持仓',
      click: () => {
        mainWindow?.show();
        mainWindow?.webContents.send('navigate', '/trading');
      },
    },
    {
      label: 'AI 信号',
      click: () => {
        mainWindow?.show();
        mainWindow?.webContents.send('navigate', '/ai-signals');
      },
    },
    { type: 'separator' },
    {
      label: '设置',
      click: () => {
        mainWindow?.show();
        mainWindow?.webContents.send('navigate', '/settings');
      },
    },
    { type: 'separator' },
    {
      label: '退出',
      click: () => {
        store.set('minimizeToTray', false);
        app.quit();
      },
    },
  ]);

  tray.setToolTip('ArcticQuant');
  tray.setContextMenu(contextMenu);

  tray.on('double-click', () => {
    mainWindow?.show();
  });
}

function createMenu(): void {
  const template: Electron.MenuItemConstructorOptions[] = [
    {
      label: '文件',
      submenu: [
        {
          label: '导出报告',
          accelerator: 'CmdOrCtrl+E',
          click: () => mainWindow?.webContents.send('export-report'),
        },
        { type: 'separator' },
        { role: 'quit', label: '退出' },
      ],
    },
    {
      label: '视图',
      submenu: [
        { role: 'reload', label: '刷新' },
        { role: 'toggleDevTools', label: '开发者工具' },
        { type: 'separator' },
        { role: 'zoomIn', label: '放大' },
        { role: 'zoomOut', label: '缩小' },
        { role: 'resetZoom', label: '重置缩放' },
        { type: 'separator' },
        { role: 'togglefullscreen', label: '全屏' },
      ],
    },
    {
      label: '交易',
      submenu: [
        {
          label: '查看持仓',
          accelerator: 'CmdOrCtrl+P',
          click: () => mainWindow?.webContents.send('navigate', '/trading'),
        },
        {
          label: 'AI 信号',
          accelerator: 'CmdOrCtrl+I',
          click: () => mainWindow?.webContents.send('navigate', '/ai-signals'),
        },
        {
          label: '回测',
          accelerator: 'CmdOrCtrl+B',
          click: () => mainWindow?.webContents.send('navigate', '/backtest'),
        },
      ],
    },
    {
      label: '帮助',
      submenu: [
        {
          label: '文档',
          click: () => shell.openExternal('https://docs.arcticquant.com'),
        },
        {
          label: '检查更新',
          click: () => autoUpdater.checkForUpdates(),
        },
        { type: 'separator' },
        {
          label: '关于',
          click: () => {
            dialog.showMessageBox({
              type: 'info',
              title: '关于 ArcticQuant',
              message: 'ArcticQuant',
              detail: `版本: ${app.getVersion()}\nAI 驱动的 A 股量化交易平台`,
            });
          },
        },
      ],
    },
  ];

  const menu = Menu.buildFromTemplate(template);
  Menu.setApplicationMenu(menu);
}

function setupIPC(): void {
  ipcMain.handle('get-api-base', () => API_BASE);
  
  ipcMain.handle('set-api-base', (_, url: string) => {
    store.set('apiBase', url);
    return true;
  });

  ipcMain.handle('get-setting', (_, key: string) => {
    return store.get(key);
  });

  ipcMain.handle('set-setting', (_, key: string, value: unknown) => {
    store.set(key, value);
    return true;
  });

  ipcMain.handle('show-notification', (_, title: string, body: string) => {
    const { Notification } = require('electron');
    new Notification({ title, body }).show();
    return true;
  });
}

function setupAutoUpdater(): void {
  autoUpdater.autoDownload = false;

  autoUpdater.on('update-available', () => {
    dialog.showMessageBox({
      type: 'info',
      title: '发现新版本',
      message: '发现新版本，是否立即下载？',
      buttons: ['下载', '稍后'],
    }).then((result) => {
      if (result.response === 0) {
        autoUpdater.downloadUpdate();
      }
    });
  });

  autoUpdater.on('update-downloaded', () => {
    dialog.showMessageBox({
      type: 'info',
      title: '更新已就绪',
      message: '新版本已下载完成，是否立即安装？',
      buttons: ['立即安装', '稍后'],
    }).then((result) => {
      if (result.response === 0) {
        autoUpdater.quitAndInstall();
      }
    });
  });

  if (!isDev) {
    autoUpdater.checkForUpdates();
  }
}

app.whenReady().then(() => {
  createWindow();
  createTray();
  createMenu();
  setupIPC();
  setupAutoUpdater();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});
