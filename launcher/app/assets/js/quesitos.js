/**
 * Pasos propios de Quesitos antes de abrir el juego.
 * Los datos vienen en la sección "quesitos" del servidor (distribution.json).
 */
const { spawn } = require('child_process')
const crypto = require('crypto')
const fs = require('fs-extra')
const path = require('path')
const { downloadFile } = require('helios-core/dl')
const { LoggerUtil } = require('helios-core')

const logger = LoggerUtil.getLogger('Quesitos')

async function tieneHash(archivo, algoritmo, esperado){
    try {
        const hash = crypto.createHash(algoritmo).update(await fs.readFile(archivo)).digest('hex')
        return hash === esperado.toLowerCase()
    } catch(_err) {
        return false
    }
}

async function forgeListo(commonDir, generados){
    for(const g of generados){
        if(!await tieneHash(path.join(commonDir, 'libraries', g.path), 'md5', g.MD5)) return false
    }
    return true
}

/**
 * Genera con el instalador oficial de Forge los archivos derivados de
 * Minecraft. No se distribuyen: cada PC crea los suyos.
 */
exports.prepararForge = async function(server, commonDir, javaExec, onInicio){
    const datos = server.rawServer.quesitos
    if(!datos?.forgeInstaller || await forgeListo(commonDir, datos.generated)) return
    onInicio()

    const instalador = path.join(commonDir, 'forge-installer.jar')
    await fs.ensureDir(commonDir)
    if(!await tieneHash(instalador, 'md5', datos.forgeInstaller.MD5)){
        await downloadFile(datos.forgeInstaller.url, instalador)
        if(!await tieneHash(instalador, 'md5', datos.forgeInstaller.MD5)){
            throw new Error('El instalador de Forge se ha descargado mal.')
        }
    }
    // El instalador de Forge exige que exista este archivo.
    const perfiles = path.join(commonDir, 'launcher_profiles.json')
    if(!await fs.pathExists(perfiles)) await fs.writeJson(perfiles, {})

    const codigo = await new Promise((resolve, reject) => {
        const hijo = spawn(javaExec, ['-jar', instalador, '--installClient', commonDir], { cwd: commonDir, windowsHide: true })
        hijo.stdout.on('data', d => logger.debug(d.toString().trim()))
        hijo.stderr.on('data', d => logger.warn(d.toString().trim()))
        hijo.on('error', reject)
        hijo.on('close', resolve)
    })
    if(codigo !== 0 || !await forgeListo(commonDir, datos.generated)){
        throw new Error(`El instalador de Forge ha fallado (código ${codigo}).`)
    }
    await fs.remove(instalador)
}

/** Mods que su autor no permite descargar automáticamente y que aún faltan. */
exports.modsManualesPendientes = async function(server, instanceDir){
    const pendientes = []
    for(const mod of server.rawServer.quesitos?.manualMods ?? []){
        const destino = path.join(instanceDir, server.rawServer.id, 'mods', mod.file)
        if(!await tieneHash(destino, 'sha1', mod.sha1)) pendientes.push({ ...mod, destino })
    }
    return pendientes
}

/**
 * Busca el mod en Descargas por su huella, aunque el navegador le haya
 * cambiado el nombre, y lo copia a su sitio.
 */
exports.recogerDeDescargas = async function(mod, carpetaDescargas){
    const prefijo = mod.file.split(/[-_.]/)[0].toLowerCase()
    const candidatos = (await fs.readdir(carpetaDescargas).catch(() => []))
        .filter(f => f.toLowerCase().endsWith('.jar') && f.toLowerCase().startsWith(prefijo))
    for(const f of candidatos){
        const origen = path.join(carpetaDescargas, f)
        if(await tieneHash(origen, 'sha1', mod.sha1)){
            await fs.copy(origen, mod.destino)
            return true
        }
    }
    return false
}
