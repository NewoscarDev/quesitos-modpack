package dev.quesitos.interfaz;

import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;

@Mod(Interfaz.ID)
public class Interfaz {
    public static final String ID = "quesitos_interfaz";

    public Interfaz() {
        if (FMLEnvironment.dist.isClient()) { Pantallas.iniciar(); Luz.iniciar(); Entrada.iniciar(); Ram.iniciar(); }
    }
}
