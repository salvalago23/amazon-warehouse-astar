import sys
from datetime import datetime

class Nodo:

    def __init__(self, dir, padre=None, posicion=None, pallet=0):
        self.dir = dir
        self.padre = padre
        self.posicion = posicion
        self.pallet = pallet
        self.x = self.posicion[1]
        self.y = self.posicion[0]

        self.g = 0
        self.h = 0
        self.f = 0
    
    def estado_pallet(self):
        return self.pallet

    def __eq__(self, other):
        return self.posicion == other.posicion
    
    def __str__(self):
        return "El nodo actual esta en la posicion: (Y: "+str(self.y)+", X: "+str(self.x)+")"



#Funcion que obtiene el plan para el robot en gazebo
def obtener_plan(dir1, dir2):

    cadena1 = 'rotateRight\nmove(1)'
    cadena2 = 'rotateLeft\nmove(1)'
    cadena3 = 'rotateLeft\nrotateLeft\nmove(1)'
    cadena4 = 'upLift'
    cadena5 = 'downlift'

    if (dir2 == 'D'):
        return(cadena5)

    elif (dir2 == 'L'):
        return(cadena4)

    elif (dir1 == dir2):
        return('move(1)')

    elif (dir1 == 'N'):
        if (dir2 == 'E'):
            return(cadena1)
        elif (dir2 == 'W'):
            return(cadena2)
        elif (dir2 == 'S'):
            return(cadena3)

    elif (dir1 == 'E'):
        if (dir2 == 'S'):
            return(cadena1)
        elif (dir2 == 'N'):
            return(cadena2)
        elif (dir2 == 'W'):
            return(cadena3)

    elif (dir1 == 'S'):
        if (dir2 == 'W'):
            return(cadena1)
        elif (dir2 == 'E'):
            return(cadena2)
        elif (dir2 == 'N'):
            return(cadena3)

    elif (dir1 == 'W'):
        if (dir2 == 'N'):
            return(cadena1)
        elif (dir2 == 'S'):
            return(cadena2)
        elif (dir2 == 'E'):
            return(cadena3)


# Esta funcion devuelve la ruta desde el nodo_inicio (se llama a la funcion desde el algoritmo de busqueda) hasta el nodo_actual en el mapa
def crear_ruta(nodo_actual, mapa):
    # Por como hemos programado las busquedas solo se van a levantar o dejar pallets en el ultimo nodo de cada busqueda, por eso usamos este booleano para
    # que no se intente dejar o subir un pallet si durante la busqueda el robot pasa por debajo de un pallet que no le interesa o si pasa por un punto de entrega vacio
    primero = True
    ruta = []
    lista_direcciones = []
    num_filas, num_columnas = len(mapa), len(mapa[0])

    # Aqui inicializamos el resultado de la funcion, que sera un nuevo mapa (mapa_ruta), completando todas sus posiciones con un '0'
    mapa_ruta = [[0 for i in range(num_columnas)] for j in range(num_filas)]
    actual = nodo_actual

    # Vamos llenando la ruta explorando (comprobando los padres de los nodos) desde el nodo_actual hasta el nodo_inicio (padre == None)
    while actual is not None:
        if primero:
            if actual.estado_pallet() != 0:
                if actual.estado_pallet() == 4:
                    lista_direcciones.append('L')
                    mapa[actual.y][actual.x] == 6

                elif actual.estado_pallet() == 6:
                    lista_direcciones.append('D')
                    mapa[actual.y][actual.x] == 4
            primero = False

        ruta.append(actual.posicion)
        lista_direcciones.append(actual.dir)

        actual = actual.padre

    # Invertimos ruta, puesto que al generarla su sentido es de la "meta" al inicio
    ruta = ruta[::-1]
    lista_direcciones = lista_direcciones[::-1]
    valor_inicial = 1
    print("La ruta generada es: ", ruta)
    print("\nLa lista de las direcciones es: ", lista_direcciones, "\n")
    # Por cada nodo en la ruta, vamos incrementando un contador, que se printea en el mapa que devuelve la funcion crear_plan en lugar del '0' por defecto
    for i in range(len(ruta)):
        mapa_ruta[ruta[i][0]][ruta[i][1]] = valor_inicial
        valor_inicial += 1
    # Al terminar devolvemos como resultado el mapa 'mapa_ruta'
    mapa_ruta = [mapa_ruta, lista_direcciones, mapa]

    return mapa_ruta


def coste_movimiento(dir1, dir2):

    cadena1 = "Giro a la derecha"
    cadena2 = "Giro a la izquierda"
    cadena3 = "Giro de 180 grados"

    if (dir1 == dir2):
            g = 1
            print("Avance al frente")

    elif (dir1 == 'N'):
        g = 2
        if (dir2 == 'E'):
            print(cadena1)
        elif (dir2 == 'W'):
            print(cadena2)
        elif (dir2 == 'S'):
            g = 4
            print(cadena3)

    elif (dir1 == 'E'):
        g = 2
        if (dir2 == 'S'):
            print(cadena1)
        elif (dir2 == 'N'):
            print(cadena2)
        elif (dir2 == 'W'):
            g = 4
            print(cadena3)

    elif (dir1 == 'S'):
        g = 2
        if (dir2 == 'W'):
            print(cadena1)
        elif (dir2 == 'E'):
            print(cadena2)
        elif (dir2 == 'N'):
            g = 4
            print(cadena3)

    elif (dir1 == 'W'):
        g = 2
        if (dir2 == 'N'):
            print(cadena1)
        elif (dir2 == 'S'):
            print(cadena2)
        elif (dir2 == 'E'):
            g = 4
            print(cadena3)

    return g


def a_estrella(mapa, inicio, meta, dir_inicio, orientacion_pallets, orientacion_entrega, coste):

    pallet = 0

    orientacion_destino = orientacion_entrega

    # Inicializo los nodos de inicio y meta, sin padre (None) y con valores de g, h y f igual a 0
    nodo_inicio = Nodo(dir_inicio, None, tuple(inicio), pallet)
    nodo_inicio.h = 0
    nodo_inicio.g = nodo_inicio.f = coste
    print("El nodo de inicio tiene un coste de:", nodo_inicio.f)
    nodo_meta = Nodo(None, None, tuple(meta), pallet)
    nodo_meta.g = nodo_meta.h = nodo_meta.f = 0
    #checkpoint_list = [nodo_meta]
    # Inicializo lista_abierta y lista_cerrada como listas vacias
    # En lista_abierta se iran colocando los nodos disponibles para explorar, ordenados por coste (f) de menor a mayor
    lista_abierta = []  
    # En la lista_cerrada se colocan los nodos que ya han sido explorados
    lista_cerrada = [] 
    
    # Se coloca el nodo_inicio en la lista_abierta
    lista_abierta.append(nodo_inicio)
    
    # Se usa un contador de nodos_expandidos para limitar la exploracion en caso de que suceda un bucle infinito (p.e. cuando la meta esta totalmente rodeada de muros)
    nodos_explorados = 0
    max_nodos = (len(mapa) // 2) ** 10
    print("Num maximo de nodos que se pueden expandir: ", max_nodos)

    # Definimos los 4 posibles movimientos potenciales que se pueden realizar para cada nodo (excepto si esta en un borde, esquina o es contiguo a un muro)

    move  =  [[-1, 0], # direccion Norte
              [0, -1], # direccion Oeste
              [1, 0], # direccion Sur
              [0, 1]] # direccion Este

    num_filas, num_columnas = len(mapa), len(mapa[0])
    
    # Comienza el bucle para buscar la ruta hasta el nodo_meta (condicion: que la lista_abierta contenga al menos un nodo)
    while len(lista_abierta) > 0:
        
        # Cada vez que se extrae un nodo de lista_abierta para explorar se incrementa en 1 el valor de la variable nodos_explorados
        nodos_explorados += 1

        # Sacamos el primer nodo de la lista abierta y lo vamos comparando con el resto hasta encontrar el que tenga menor coste 'f', para usarlo como nodo_actual
        nodo_actual = lista_abierta[0]
        indice_actual = 0
        for indice, nodo in enumerate(lista_abierta):
            if nodo.f < nodo_actual.f:
                nodo_actual = nodo
                indice_actual = indice

       

        # Sacamos el nodo_actual de la lista abierta con el metodo 'pop', gracias al valor de indice_actual
        # Acto seguido colocamos al nodo_actual en la lista_cerrada con el metodo 'append'
        lista_abierta.pop(indice_actual)
        lista_cerrada.append(nodo_actual)

        # Si alcanzamos el numero maximo de nodos a explorar, se devuelve la ruta posible hasta nodo_actual (en lugar de a nodo_meta)
        # Se devuelve un mensaje de aviso y se sale finaliza el algoritmo de busqueda
        
        if nodos_explorados > max_nodos:
            print ("Se ha alcanzado el numero maximo de nodos a explorar. Se devolvera la ruta hasta nodo_actual")
            return crear_ruta(nodo_actual, mapa)

        # Comprobamos si el nodo_actual es el nodo_meta. Si es asi, se finaliza el algoritmo y se devuelve el resultado de la funcion 'crear_plan' (la ruta hasta nodo_actual)
        if nodo_actual == nodo_meta:
            #print("\n\n")
            #print(nodos_explorados)
            #print("Coste: ", nodo_actual.f)
            #print("Se ha encontrado el nodo meta. ", nodo_actual, "\n")
            print("\nExito")
            plan = crear_ruta(nodo_actual, mapa)
            
            return plan, nodo_actual.f, nodos_explorados
            
        #print(nodos_explorados)
        #print(nodo_actual)
        #print("El nodo de inicio tiene un coste de:", nodo_actual.f)
        #print(nodo_actual.estado_pallet())
        # Si no se ha encontrado el nodo_meta, se inicializa un array vacio que contendra los cuatro posibles hijos de nodo_actual
        hijos = []
        pallet = 0
        # Para ello, comprobamos los hijos que nos generan los 4 posibles desplazamientos que inicializamos anteriormente en 'move'
        for desplazamiento in move: 
            # Obtenemos la posicion del posible nodo hijo para este desplazamiento
            hijo_pos = (nodo_actual.posicion[0] + desplazamiento[0], nodo_actual.posicion[1] + desplazamiento[1])

            # Comprobamos que la posicion del hijo no sea una posicion fuera del rango de nuestro mapa
            if ((hijo_pos[0] > (num_filas - 1)) or (hijo_pos[0]) < 0 or (hijo_pos[1] > (num_columnas -1)) or (hijo_pos[1] < 0)):
                continue

            # Comprobamos que el nodo hijo no sea una pared o una estanteria
            if mapa[hijo_pos[0]][hijo_pos[1]] == 1:
                continue

            if mapa[hijo_pos[0]][hijo_pos[1]] == 4:
                pallet = 4
            
            if mapa[hijo_pos[0]][hijo_pos[1]] == 6:
                pallet = 6

            if pallet == 0:
                #Aqui se decide, dependiendo de el padre y la direccion relativa a la que tiene a sus hijos, en que direccion termina apuntado tras avanzar al hijo
                if desplazamiento[0] == 0:
                    if desplazamiento[1] > 0:
                        dir_hijo = 'E'
                    else:
                        dir_hijo = 'W'
                else:
                    if desplazamiento[0] > 0:
                        dir_hijo = 'S'
                    else:
                        dir_hijo = 'N'

            elif pallet == 4:
                if orientacion_pallets == 'NS':
                    if desplazamiento[0] == 0:
                        if desplazamiento[1] > 0:
                            dir_hijo = 'E'
                        else:
                            dir_hijo = 'W'
                    else:
                        continue

                elif orientacion_pallets == 'WE':
                    if desplazamiento[0] == 0:
                        continue
                    else:
                        if desplazamiento[0] > 0:
                            dir_hijo = 'S'
                        else:
                            dir_hijo = 'N'
            
            elif pallet == 6:
                if orientacion_destino == 'NS':
                    if desplazamiento[0] == 0:
                        if desplazamiento[1] > 0:
                            dir_hijo = 'E'
                        else:
                            dir_hijo = 'W'
                    else:
                        continue

                elif orientacion_destino == 'WE':
                    if desplazamiento[0] == 0:
                        continue
                    else:
                        if desplazamiento[0] > 0:
                            dir_hijo = 'S'
                        else:
                            dir_hijo = 'N'

            # Una vez comprobado que el hijo existe y es alcanzable, lo inicializamos como nodo_nuevo, dandole como parametro self.padre 
            # el nodo_actual (del que se ha expandido) y con self.posicion igual a hijo_pos
            nodo_nuevo = Nodo(dir_hijo, nodo_actual, hijo_pos, pallet)
            pallet = 0
            # Colocamos al hijo generado en esta iteracion del bucle (nodo_nuevo) en la lista de hijos
            #print("Tiene pallet: ", nodo_nuevo.estado_pallet(), nodo_nuevo)
            hijos.append(nodo_nuevo)


        # Bucle para recorrer todos los hijos (del nodo_actual) una vez hemos generado la lista de hijos
        for hijo in hijos:
            
            # Si el hijo ya ha sido colocado en la lista_cerrada (ya se ha visitado), rompemos el ciclo del bucle sin hacer nada con el 
            if len([hijo_visitado for hijo_visitado in lista_cerrada if hijo_visitado == hijo]) > 0:
                continue

            coste_nuevo = coste_movimiento(nodo_actual.dir, hijo.dir)

            # Si no, calculamos los valores de h, g y f 
            # El coste 'g' se calcula como la suma del coste g del nodo_actual mas el coste de moverse a este hijo
            hijo.g = nodo_actual.g + coste_nuevo
            # El coste 'h' se calcula como una distancia euclidiana, (la suma del cuadrado de las distancias del nodo hasta la meta tanto en X como en Y)
            hijo.h = abs(hijo.posicion[0] - nodo_meta.posicion[0]) + abs(hijo.posicion[1] - nodo_meta.posicion[1]) 
            #(((hijo.posicion[0] - nodo_meta.posicion[0]) ** 2) + ((hijo.posicion[1] - nodo_meta.posicion[1]) ** 2)) 

            #Si comentamos la suma lo convertimos en Dijkstra
            hijo.f = hijo.g + hijo.h

            # Si el hijo ya estaba en la lista abierta y con un coste G menor, no lo colocaremos en la lista_abierta (no es la manera mas economica de haber llegado a esa casilla)
            if len([i for i in lista_abierta if hijo == i and hijo.g > i.g]) > 0:
                continue

            # Si todo es correcto el hijo se coloca en la lista_abierta
            lista_abierta.append(hijo)

    return "Fracaso"


if __name__ == '__main__':

    arg = sys.argv

    if len(sys.argv) == 1:
        entrada = '(0,15),(14,6),WE;(12,1),(0,6),NS;(12,14),(7,1),NS'

    elif len(sys.argv) == 2:
        entrada = arg[1]    

    else:
        print("Comando erroneo. Debe tener la estructura:", arg[0], "(Px,Py),(Ex,Ey),O -> (opcional)")
        sys.exit(2)

    mapa = [[0, 0, 0, 1, 0, 0, 6, 0, 0, 0, 0, 1, 0, 0, 0, 4],
            [0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0],
            [0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0],
            [1, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0],
            [0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 1, 0],
            [0, 1, 1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0],
            [0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 0, 1, 1],
            [0, 6, 1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0],
            [1, 1, 1, 0, 0, 1, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0],
            [1, 1, 1, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 1, 0],
            [0, 4, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 4, 0],
            [0, 0, 1, 0, 1, 1, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0],
            [0, 0, 0, 0, 1, 0, 6, 0, 0, 0, 0, 1, 0, 0, 0, 0],
            [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0]]
    
    inicio = [7, 7] # posicion de inicio


    orientacion_pallets = 'NS'


    entrada = entrada.split(';')
    #print(entrada)
    lonx = len(entrada)

    buffer = []
    buffer_t = []

    for i in range(0 , len(entrada), 1):
        i = entrada[i]
        i = i.split(')')
        buffer.append(i)

    for i in range(0 , len(buffer), 1):
        for j in range(0 , len(buffer[i]), 1):
            buffer[i][j] = buffer[i][j].lstrip(',')
            buffer[i][j] = buffer[i][j].lstrip('(')

    #print (buffer)


    while len(buffer) > 0:
        temp = buffer.pop(0)
        
        for i in 0, 1:
            temp[i] = temp[i].split(',')
            y = int(temp[i][0])
            x = int(temp[i][1])
            temp2 = [y, x]
            temp[i] = temp2
        
        buffer_t.append(temp)


    coste = 0
    cont = 0
    nodos_explorados_totales = 0
    primera_busqueda = True
    ruta_robot = []

    while len(buffer_t) > 0:
        comando = buffer_t.pop(0)

        lista_destinos = []
        if primera_busqueda:
            lista_destinos.append(inicio)
            primera_busqueda = False
            direccion_inicio = 'N'
        else:
            lista_destinos.append(ultimo_destino)
            

        for i in range(0, len(comando) - 1, 1):
            lista_destinos.append(comando[i])
        
        t_inicio = datetime.now()

        while len(lista_destinos) > 1:
            ruta, coste, nodos_explorados = a_estrella(mapa, lista_destinos[0], lista_destinos[1], direccion_inicio, orientacion_pallets, comando[2], coste)
            
            nodos_explorados_totales = nodos_explorados_totales + nodos_explorados
            
            lista_destinos.pop(0)
            
            mapa = ruta[2]

            #print(ruta[1])

            ruta_robot.append(ruta[1])
            direccion_inicio = ruta_robot[cont][len(ruta_robot[cont]) - 2]
            cont = cont + 1
            
            ultimo_destino = lista_destinos[0]


        
    ruta_final, coste_final, nodos_explorados = a_estrella(mapa, ultimo_destino, inicio, direccion_inicio, orientacion_pallets, comando[2], coste)

    t_final = datetime.now()

    nodos_explorados_totales = nodos_explorados_totales + nodos_explorados

    ruta_robot.append(ruta_final[1])

    # Para calcular la longitud de la ruta:
    lonx_plan = 0
    for i in range(0, len(ruta_robot), 1):
        lonx_plan = lonx_plan + len(ruta_robot[i])

    f = open('./statistics.txt', 'a')
    f.write('PRUEBA 6\n')
    f.write('Tiempo total \t\t\t{} microsegundos\n'.format((t_final - t_inicio).microseconds))
    f.write('Coste total \t\t\t{}\n'.format(coste))
    f.write('Longitud de la ruta \t\t{}\n'.format(lonx_plan))
    f.write('Nodos expandidos \t\t{}\n\n'.format(nodos_explorados_totales)) 
    f.close()

    print("La longitud de la ruta generada es", lonx_plan)
    print("El coste total del algoritmo", coste)
    print("El algoritmo ha expandido un total de", nodos_explorados_totales, "nodos")
    print(ruta_robot)

    plan = []
    el_plan = ''

    for i in range(0, len(ruta_robot) - 1, 1):

        for j in range(0, len(ruta_robot[i]) - 1, 1):
            
            if obtener_plan(ruta_robot[i][j], ruta_robot[i][j + 1]) != None:
                plan.append(obtener_plan(ruta_robot[i][j], ruta_robot[i][j + 1]))

    f = open('./plan6.txt','w')

    for n in range(0, len(plan) - 1, 1):
        s = plan[n]
        f.write(s + '\n')

    f.close()
