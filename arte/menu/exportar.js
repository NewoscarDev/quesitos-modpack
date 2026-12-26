// Genera las imágenes del menú. Uso: electron arte/menu/exportar.js CARPETA
// Si existe arte/fondo-original.png se usa ese dibujo; si no, el paisaje provisional.
const { app, BrowserWindow } = require('electron'), fs = require('fs'), path = require('path')
app.commandLine.appendSwitch('force-device-scale-factor', '1'); app.disableHardwareAcceleration()
app.whenReady().then(async () => {
    const out = path.resolve(process.argv[2]); fs.mkdirSync(out, { recursive: true })
    const nueva = async (w, h, f, o) => { const v = new BrowserWindow({ width: w, height: h, show: false, frame: false, transparent: true, webPreferences: { offscreen: true } }); v.setContentSize(w, h); await v.loadFile(path.join(__dirname, f), o); await v.webContents.executeJavaScript('document.fonts.ready.then(()=>0)'); await new Promise(r => setTimeout(r, 900)); return v }
    const fondo = await nueva(2560, 1440, 'boceto.html', { search: 'fondo' })
    if (fs.existsSync(path.join(__dirname, '../fondo-original.png'))) { await fondo.webContents.executeJavaScript(`document.querySelector('canvas').outerHTML='<img src="../fondo-original.png" style="position:fixed;width:100%;height:100%;object-fit:cover">';new Promise(r=>setTimeout(r,1500))`) }
    fs.writeFileSync(path.join(out, 'fondo.jpg'), (await fondo.webContents.capturePage()).toJPEG(92))
    const v = await nueva(900, 300, 'piezas.html')
    for (const id of await v.webContents.executeJavaScript('[...document.querySelectorAll("[id]")].map(e=>e.id)')) {
        const [w, h] = await v.webContents.executeJavaScript(`document.querySelectorAll('[id]').forEach(e=>e.classList.toggle('on',e.id==='${id}'));(()=>{const e=document.getElementById('${id}');e.style.width=e.dataset.w+'px';e.style.height=e.dataset.h+'px';return [+e.dataset.w,+e.dataset.h]})()`)
        await new Promise(r => setTimeout(r, 350)); fs.writeFileSync(path.join(out, id + '.png'), (await v.webContents.capturePage({ x: 0, y: 0, width: w, height: h })).toPNG())
    }
    app.quit()
})
