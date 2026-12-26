// Exporta marca.html a PNG. Uso: electron arte/vector/exportar.js CARPETA
const { app, BrowserWindow } = require('electron'), fs = require('fs'), path = require('path')
app.commandLine.appendSwitch('force-device-scale-factor', '1'); app.disableHardwareAcceleration()
app.whenReady().then(async () => {
    const out = path.resolve(process.argv[2]); fs.mkdirSync(out, { recursive: true })
    const w = new BrowserWindow({ width: 1600, height: 700, show: false, transparent: true, frame: false, webPreferences: { offscreen: true } })
    await w.loadFile(path.join(__dirname, 'marca.html')); await w.webContents.executeJavaScript('document.fonts.load("20px Meta").then(()=>0)')
    for (const id of ['escudo-512', 'logo', 'tablon', 'tablon-luz', 'tablon-queso', 'tablon-queso-luz']) {
        const s = await w.webContents.executeJavaScript(`document.querySelectorAll('svg[id]').forEach(e=>e.classList.toggle('on',e.id==='${id}'));(()=>{const e=document.getElementById('${id}');return [+e.getAttribute('width'),+e.getAttribute('height')]})()`)
        await new Promise(r => setTimeout(r, 700))
        const img = await w.webContents.capturePage({ x: 0, y: 0, width: s[0], height: s[1] })
        fs.writeFileSync(path.join(out, id + '.png'), img.toPNG()); console.log(id, img.getSize())
    }
    app.quit()
})
