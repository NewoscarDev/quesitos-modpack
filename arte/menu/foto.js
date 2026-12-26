// Fotografía el boceto. Uso: electron arte/menu/foto.js CARPETA
const { app, BrowserWindow } = require('electron'), fs = require('fs'), path = require('path')
app.commandLine.appendSwitch('force-device-scale-factor', '1'); app.disableHardwareAcceleration()
app.whenReady().then(async () => {
    for (const [a, b] of [[1920, 1080], [2560, 1440], [1280, 720]]) {
        const w = new BrowserWindow({ width: a, height: b, show: false, frame: false, useContentSize: true, webPreferences: { offscreen: true } })
        w.setContentSize(a, b); await w.loadFile(path.join(__dirname, 'boceto.html')); await w.webContents.executeJavaScript('document.fonts.ready.then(()=>0)')
        await new Promise(r => setTimeout(r, 900)); const i = await w.webContents.capturePage()
        fs.writeFileSync(path.join(path.resolve(process.argv[2]), `menu-${b}.png`), i.toPNG()); console.log(i.getSize())
    }
    app.quit()
})
