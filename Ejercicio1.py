# ==========================================
# CONFIGURACIÓN DE LA SIMULACIÓN
# ==========================================
ANCHO_GRID = 10          # Ancho del entorno
ALTO_GRID = 10           # Alto del entorno
NUM_SUCIEDAD = 20        # Cantidad inicial de basura
MAX_PASOS = 100          # Límite de pasos para la simulación
TIEMPO_ESPERA = 0.1      # Velocidad de la animación (segundos)
COLOR_AGENTE = '#E74C3C' # Color rojo
COLOR_VISITADO = '#AED6F1' # Color azul claro
# ==========================================

import random
import time
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

class AgenteLimpiadorConMemoria:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.suciedad_limpiada = 0
        self.lugares_visitados = set()
        self.lugares_visitados.add((x, y))
        self.pasos_dados = 0

    def percibir(self, entorno):
        return entorno.hay_suciedad(self.x, self.y)

    def decidir_y_actuar(self, percepcion, entorno):
        self.pasos_dados += 1
        if percepcion:
            return "limpiar"
        else:
            # Lógica: Preferir casillas no visitadas vecinas
            movimientos = [("arriba", 0, -1), ("abajo", 0, 1), 
                          ("izquierda", -1, 0), ("derecha", 1, 0)]
            random.shuffle(movimientos) # Mezclar para aleatoriedad
            
            opciones_no_visitadas = []
            opciones_visitadas = []

            for direccion, dx, dy in movimientos:
                nx, ny = self.x + dx, self.y + dy
                if entorno.es_valido(nx, ny):
                    if (nx, ny) not in self.lugares_visitados:
                        opciones_no_visitadas.append(direccion)
                    else:
                        opciones_visitadas.append(direccion)
            
            # Prioridad a lo no visitado
            if opciones_no_visitadas:
                return opciones_no_visitadas[0]
            elif opciones_visitadas:
                return opciones_visitadas[0]
            return "esperar"

    def registrar_visita(self):
        self.lugares_visitados.add((self.x, self.y))

class EntornoGrid:
    def __init__(self, ancho, alto, num_suciedad):
        self.ancho = ancho
        self.alto = alto
        self.suciedad = set()
        self.total_suciedad_inicial = num_suciedad
        
        while len(self.suciedad) < num_suciedad:
            self.suciedad.add((random.randint(0, ancho-1), random.randint(0, alto-1)))

    def es_valido(self, x, y):
        return 0 <= x < self.ancho and 0 <= y < self.alto

    def hay_suciedad(self, x, y):
        return (x, y) in self.suciedad

    def limpiar(self, x, y):
        if (x, y) in self.suciedad:
            self.suciedad.remove((x, y))
            return True
        return False

    def mover_agente(self, agente, direccion):
        dx, dy = 0, 0
        if direccion == "arriba": dy = -1
        elif direccion == "abajo": dy = 1
        elif direccion == "izquierda": dx = -1
        elif direccion == "derecha": dx = 1
        
        nx, ny = agente.x + dx, agente.y + dy
        if self.es_valido(nx, ny):
            agente.x, agente.y = nx, ny

class Visualizador:
    def __init__(self, entorno, agente):
        self.entorno = entorno
        self.agente = agente
        # Configuración visual básica
        self.fig, self.ax = plt.subplots(figsize=(6, 6))
        self.fig.canvas.manager.set_window_title('Ejercicio 1: Memoria')

    def actualizar(self):
        self.ax.clear()
        self.ax.set_xlim(-0.5, self.entorno.ancho - 0.5)
        self.ax.set_ylim(-0.5, self.entorno.alto - 0.5)
        self.ax.invert_yaxis()
        self.ax.set_aspect('equal')
        self.ax.set_xticks([]) # Ocultar numeros ejes
        self.ax.set_yticks([])

        # Dibujar Grid y Visitados
        for x in range(self.entorno.ancho):
            for y in range(self.entorno.alto):
                color = 'white'
                if (x, y) in self.agente.lugares_visitados:
                    color = COLOR_VISITADO
                rect = Rectangle((x-0.5, y-0.5), 1, 1, facecolor=color, edgecolor='#DDDDDD')
                self.ax.add_patch(rect)

        # Dibujar Suciedad
        for (sx, sy) in self.entorno.suciedad:
            self.ax.text(sx, sy, "*", ha='center', va='center', fontsize=12)

        # Dibujar Agente
        circle = Circle((self.agente.x, self.agente.y), 0.4, color=COLOR_AGENTE)
        self.ax.add_patch(circle)
        self.ax.text(self.agente.x, self.agente.y, "🤖", ha='center', va='center', color='white')

        plt.title(f"Pasos: {self.agente.pasos_dados} | Basura: {len(self.entorno.suciedad)}")
        plt.pause(TIEMPO_ESPERA)

# --- EJECUCIÓN ---
if __name__ == "__main__":
    entorno = EntornoGrid(ANCHO_GRID, ALTO_GRID, NUM_SUCIEDAD)
    agente = AgenteLimpiadorConMemoria(0, 0)
    gui = Visualizador(entorno, agente)
    
    start_time = time.time()
    
    for i in range(MAX_PASOS):
        gui.actualizar()
        
        # Lógica Agente
        percepcion = agente.percibir(entorno)
        accion = agente.decidir_y_actuar(percepcion, entorno)
        
        if accion == "limpiar":
            if entorno.limpiar(agente.x, agente.y):
                agente.suciedad_limpiada += 1
        else:
            entorno.mover_agente(agente, accion)
            agente.registrar_visita()
            
        if not plt.fignum_exists(gui.fig.number): break # Si cierran ventana
        if len(entorno.suciedad) == 0: break

    end_time = time.time()
    plt.show() # Mantener ventana al final

    # --- REPORTE FINAL ---
    total_celdas = ANCHO_GRID * ALTO_GRID
    celdas_visitadas = len(agente.lugares_visitados)
    eficiencia = agente.suciedad_limpiada / agente.pasos_dados if agente.pasos_dados > 0 else 0

    print("\n" + "="*40)
    print("---- Resultados de la Simulación (Ej. 1) ----")
    print(f"Pasos totales      : {agente.pasos_dados}")
    print(f"Tiempo total       : {end_time - start_time:.2f}s")
    print(f"Objetivos cumplidos: {agente.suciedad_limpiada}/{entorno.total_suciedad_inicial} basuras")
    print(f"% Cumplimiento     : {(agente.suciedad_limpiada/entorno.total_suciedad_inicial)*100:.1f}%")
    print("-" * 40)
    print(f"Eficiencia         : {eficiencia:.2f} basuras/step")
    print(f"Cobertura entorno  : {celdas_visitadas}/{total_celdas} ({celdas_visitadas/total_celdas*100:.1f}%)")
    print("="*40 + "\n")