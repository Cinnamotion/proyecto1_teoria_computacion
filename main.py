# -*- coding: utf-8 -*-
import pandas as pd
import re # Importamos la librería de expresiones regulares para un mejor tokenizador
import os # Importar el módulo os para manejar nombres de archivo


class AnalizadorSintactico:
    def __init__(self, gramatica_original, gramatica_ll1):
        self.gramatica_original = gramatica_original
        self.gramatica = gramatica_ll1 # Esta es la gramática sin recursión (LL1)
        self.simbolo_inicial = list(gramatica_ll1.keys())[0]
        self.no_terminales = set(gramatica_ll1.keys())
        self.terminales = self._encontrar_terminales()
        self.first = {nt: set() for nt in self.no_terminales}
        self.follow = {nt: set() for nt in self.no_terminales}
        self.tabla_analisis = {}

        self._calcular_first()
        self._calcular_follow()
        self._construir_tabla_analisis()
        
        # NUEVO: Llamar al método que genera los archivos
        self.generar_archivos_resultantes()

    def _encontrar_terminales(self):
        terminales = set()
        for producciones in self.gramatica.values():
            for produccion in producciones:
                for simbolo in produccion.split():
                    if simbolo not in self.no_terminales and simbolo != 'ε':
                        terminales.add(simbolo)
        return terminales

    def _calcular_first(self):
        # (El código de _calcular_first sigue siendo el mismo)
        while True:
            updated = False
            for nt in self.no_terminales:
                for produccion in self.gramatica[nt]:
                    primer_simbolo = produccion.split()[0]
                    first_set = self.first[nt]
                    original_len = len(first_set)
                    if primer_simbolo == 'ε':
                        first_set.add('ε')
                    elif primer_simbolo in self.terminales:
                        first_set.add(primer_simbolo)
                    elif primer_simbolo in self.no_terminales:
                        simbolos = produccion.split()
                        i = 0
                        while i < len(simbolos) and 'ε' in self.first[simbolos[i]]:
                            if i + 1 < len(simbolos):
                                siguiente_simbolo = simbolos[i+1]
                                if siguiente_simbolo in self.terminales:
                                    first_set.add(siguiente_simbolo)
                                    break
                                else:
                                     for f in self.first[siguiente_simbolo]:
                                        if f != 'ε':
                                            first_set.add(f)
                            i += 1
                        if i == len(simbolos) and all('ε' in self.first[s] for s in simbolos):
                             first_set.add('ε')
                        else:
                             if i < len(simbolos):
                                 simbolo_actual = simbolos[i]
                                 if simbolo_actual in self.no_terminales:
                                     first_set.update(self.first[simbolo_actual] - {'ε'})

                    if len(first_set) > original_len:
                        updated = True
            if not updated:
                break

    def _calcular_follow(self):
        # (El código de _calcular_follow sigue siendo el mismo)
        self.follow[self.simbolo_inicial].add('$')
        while True:
            updated = False
            for nt_A, producciones in self.gramatica.items():
                for produccion in producciones:
                    simbolos = produccion.split()
                    for i, B in enumerate(simbolos):
                        if B in self.no_terminales:
                            follow_B = self.follow[B]
                            original_len = len(follow_B)
                            if i + 1 < len(simbolos):
                                beta = simbolos[i+1:]
                                first_beta = set()
                                for simbolo_beta in beta:
                                    if simbolo_beta in self.terminales:
                                        first_beta.add(simbolo_beta)
                                        break
                                    else:
                                        first_beta.update(self.first[simbolo_beta] - {'ε'})
                                        if 'ε' not in self.first[simbolo_beta]:
                                            break
                                else:
                                    first_beta.add('ε')
                                follow_B.update(first_beta - {'ε'})
                                if 'ε' in first_beta:
                                    follow_B.update(self.follow[nt_A])
                            else:
                                follow_B.update(self.follow[nt_A])

                            if len(follow_B) > original_len:
                                updated = True
            if not updated:
                break

    def _construir_tabla_analisis(self):
        # (El código de _construir_tabla_analisis sigue siendo el mismo)
        for nt_A, producciones in self.gramatica.items():
            self.tabla_analisis[nt_A] = {}
            for produccion in producciones:
                first_produccion = set()
                simbolos = produccion.split()
                if simbolos[0] == 'ε':
                    first_produccion.add('ε')
                else:
                    for simbolo in simbolos:
                        if simbolo in self.terminales:
                            first_produccion.add(simbolo)
                            break
                        else:
                            first_produccion.update(self.first[simbolo] - {'ε'})
                            if 'ε' not in self.first[simbolo]:
                                break
                    else:
                        first_produccion.add('ε')
                for terminal_a in first_produccion:
                    if terminal_a != 'ε':
                        self.tabla_analisis[nt_A][terminal_a] = produccion
                if 'ε' in first_produccion:
                    for terminal_b in self.follow[nt_A]:
                        self.tabla_analisis[nt_A][terminal_b] = produccion

     # --- NUEVO MÉTODO PARA GENERAR ARCHIVOS ---
    def generar_archivos_resultantes(self):
        print("\nGenerando archivos de resultados de los procedimientos...")

        # 1. Archivo para las gramáticas (resultado de eliminar recursión)
        with open("resultado_1_gramaticas.txt", "w", encoding="utf-8") as f:
            f.write("--- Gramatica Original (Con Recursion por la Izquierda) ---\n")
            for nt, producciones in self.gramatica_original.items():
                f.write(f"{nt} -> {' | '.join(producciones)}\n")
            
            f.write("\n\n--- Gramatica Resultante LL(1) (Sin Recursion por la Izquierda) ---\n")
            for nt, producciones in self.gramatica.items():
                f.write(f"{nt} -> {' | '.join(producciones)}\n")

        # 2. Archivo para los conjuntos FIRST y FOLLOW
        with open("resultado_2_conjuntos_first_follow.txt", "w", encoding="utf-8") as f:
            f.write("--- Conjuntos FIRST ---\n")
            for nt, conjunto in self.first.items():
                f.write(f"FIRST({nt}) = {conjunto}\n")

            f.write("\n\n--- Conjuntos FOLLOW ---\n")
            for nt, conjunto in self.follow.items():
                f.write(f"FOLLOW({nt}) = {conjunto}\n")

        # 3. Archivo para la tabla sintáctica (en formato CSV)
        df = pd.DataFrame(self.tabla_analisis).fillna('Error').T
        df.to_csv("resultado_3_tabla_sintactica.csv")
        
        print("Archivos generados: resultado_1_gramaticas.txt, resultado_2_conjuntos_first_follow.txt, resultado_3_tabla_sintactica.csv")

    # --- MÉTODO ANALIZAR MODIFICADO ---
    def analizar(self, cadena, nombre_archivo_entrada):
        
        # Crear un nombre único para el archivo de log
        base_nombre = os.path.splitext(os.path.basename(nombre_archivo_entrada))[0]
        nombre_archivo_log = f"resultado_4_traza_analisis_{base_nombre}.txt"

        # Abrir archivo de log para escribir la traza
        with open(nombre_archivo_log, "w", encoding="utf-8") as log_file:
            
            log_file.write(f"--- Analizando la cadena: '{cadena}' ---\n")
            print(f"\n--- Analizando la cadena: '{cadena}' ---")
            print(f"La traza detallada se guardara en: {nombre_archivo_log}")

            tokens = re.findall(r'id|\+|-|\*|/|%|\(|\)', cadena)
            tokens.append('$')

            pila = ['$', self.simbolo_inicial]
            puntero = 0

            while len(pila) > 0:
                cima_pila = pila[-1]
                token_actual = tokens[puntero]

                traza_linea = f"Pila: {str(pila):<40} | Entrada: {tokens[puntero:]}\n"
                print(traza_linea.strip())
                log_file.write(traza_linea)

                if cima_pila == token_actual:
                    if cima_pila == '$':
                        mensaje = "Analisis exitoso: La cadena es aceptada.\n"
                        print(mensaje)
                        log_file.write(mensaje)
                        return True
                    pila.pop()
                    puntero += 1
                elif cima_pila in self.no_terminales:
                    try:
                        produccion = self.tabla_analisis[cima_pila][token_actual]
                        accion_linea = f"  -> Aplicando regla: {cima_pila} -> {produccion}\n"
                        print(accion_linea.strip())
                        log_file.write(accion_linea)
                        pila.pop()
                        if produccion != 'ε':
                            simbolos_a_anadir = produccion.split()
                            for simbolo in reversed(simbolos_a_anadir):
                                pila.append(simbolo)
                    except KeyError:
                        mensaje = f"\nError de sintaxis: No hay regla para '{cima_pila}' con el token de entrada '{token_actual}'.\n"
                        print(mensaje)
                        log_file.write(mensaje)
                        return False
                else:
                    mensaje = f"\nError de sintaxis: Se esperaba '{cima_pila}' pero se encontro '{token_actual}'.\n"
                    print(mensaje)
                    log_file.write(mensaje)
                    return False


# --- EJECUCIÓN DEL PROGRAMA ---

def main():
    # Definir ambas gramáticas
    gramatica_original = {
        'E': ["E + T", "E - T", "T"],
        'T': ["T * F", "T / F", "T % F", "F"],
        'F': ["( E )", 'id']
    }
    gramatica_ll1 = {
        'E': ["T E'"],
        "E'": ["+ T E'", "- T E'", 'ε'],
        'T': ["F T'"],
        "T'": ["* F T'", "/ F T'", "% F T'", 'ε'],
        'F': ["( E )", 'id']
    }

    try:
        # Pasamos ambas gramáticas al constructor
        analizador = AnalizadorSintactico(gramatica_original, gramatica_ll1)
        print("\nAnalizador sintactico inicializado correctamente.")
        print("Tabla de Analisis Sintactico (Parsing Table) generada en consola:")
        df = pd.DataFrame(analizador.tabla_analisis).fillna('Error').T
        print(df)
    except Exception as e:
        print(f"Error fatal al inicializar el analizador: {e}")
        return

    while True:
        # (El bucle del menú sigue igual...)
        print("\n--- Menu Principal ---")
        print("1. Analizar archivo de entrada")
        print("2. Salir")
        opcion = input("Seleccione una opcion: ")

        if opcion == '1':
            nombre_archivo = input("Ingrese el nombre del archivo (ej: prueba.java): ")
            try:
                with open(nombre_archivo, 'r', encoding='utf-8') as archivo:
                    contenido_total = archivo.read()
                    expresion_a_analizar = ""
                    match = re.search(r'=\s*(.*?);', contenido_total)
                    if match:
                        expresion_a_analizar = match.group(1)
                    else:
                        expresion_a_analizar = contenido_total
                    
                    expresion_limpia = re.sub(r'//.*', '', expresion_a_analizar)
                    expresion_limpia = expresion_limpia.replace('\n', ' ').replace('\t', ' ')

                    if not expresion_limpia.strip():
                        print("El archivo o la expresion resultante esta vacia.")
                        continue
                    
                    # MODIFICACIÓN: Pasamos el nombre del archivo al método analizar
                    analizador.analizar(expresion_limpia, nombre_archivo)
            # (El resto del bucle y el manejo de errores sigue igual)
            except FileNotFoundError:
                print(f"Error: El archivo '{nombre_archivo}' no fue encontrado.")
            except Exception as e:
                print(f"Ocurrio un error inesperado: {e}")
        elif opcion == '2':
            print("Saliendo del programa.")
            break
        else:
            print("Opcion no valida. Por favor, intente de nuevo.")

if __name__ == "__main__":
    main()