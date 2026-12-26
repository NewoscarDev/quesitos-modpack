const { DistributionAPI } = require('helios-core/common')

const ConfigManager = require('./configmanager')

const isDev = require('./isdev')

// En desarrollo, QUESITOS_DISTRO permite probar con un servidor local.
exports.REMOTE_DISTRO_URL = (isDev && process.env.QUESITOS_DISTRO) || 'https://newoscardev.github.io/quesitos-modpack/distribution.json'

const api = new DistributionAPI(
    ConfigManager.getLauncherDirectory(),
    null, // Injected forcefully by the preloader.
    null, // Injected forcefully by the preloader.
    exports.REMOTE_DISTRO_URL,
    false
)

exports.DistroAPI = api