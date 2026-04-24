from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

import random
import sys

COLS = 10
ROWS = 20

grid = [[0 for _ in range(COLS)] for _ in range(ROWS)]

formas = [
    ([(0,0),(1,0),(0,1),(1,1)], (1,1,0)),  # quadrado
    ([(0,0),(1,0),(2,0),(3,0)], (0,1,1)),  # linha
    ([(0,0),(1,0),(2,0),(1,1)], (1,0,1)),  # T
    ([(0,0),(1,0),(1,1),(2,1)], (0,1,0)),  # S
    ([(1,0),(2,0),(0,1),(1,1)], (1,0,0))   # Z
]

peca, cor = random.choice(formas)
px = 3
py = ROWS - 1

game_over = False
pontuacao = 0

# ---------------- DESENHO ----------------

def desenhar_bloco(x, y, cor):
    glColor3f(*cor)
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x+1, y)
    glVertex2f(x+1, y+1)
    glVertex2f(x, y+1)
    glEnd()

def desenhar_grid():
    for y in range(ROWS):
        for x in range(COLS):
            if grid[y][x] != 0:
                desenhar_bloco(x, y, grid[y][x])

def desenhar_peca():
    for bloco in peca:
        desenhar_bloco(px + bloco[0], py + bloco[1], cor)

def desenhar_texto(x, y, texto):
    glRasterPos2f(x, y)
    for c in texto:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(c))

# ---------------- LÓGICA ----------------

def colisao(nx, ny, forma):
    for bloco in forma:
        x = nx + bloco[0]
        y = ny + bloco[1]

        if x < 0 or x >= COLS or y < 0:
            return True
        if y < ROWS and grid[y][x] != 0:
            return True
    return False

def fixar_peca():
    global grid
    for bloco in peca:
        x = px + bloco[0]
        y = py + bloco[1]

        if y >= ROWS:
            return True  # GAME OVER

        grid[y][x] = cor
    return False

def nova_peca():
    global peca, cor, px, py, game_over

    peca, cor = random.choice(formas)
    px = 3
    py = ROWS - 1

    if colisao(px, py, peca):
        game_over = True

def limpar_linhas():
    global grid, pontuacao

    linhas_restantes = []

    for linha in grid:
        if not all(linha):
            linhas_restantes.append(linha)

    linhas_removidas = ROWS - len(linhas_restantes)

    # pontuação
    if linhas_removidas == 1:
        pontuacao += 100
    elif linhas_removidas == 2:
        pontuacao += 300
    elif linhas_removidas == 3:
        pontuacao += 500
    elif linhas_removidas >= 4:
        pontuacao += 800

    # gravidade correta
    for _ in range(linhas_removidas):
        linhas_restantes.append([0 for _ in range(COLS)])

    grid = linhas_restantes

def resetar_jogo():
    global grid, peca, cor, px, py, game_over, pontuacao

    grid = [[0 for _ in range(COLS)] for _ in range(ROWS)]
    peca, cor = random.choice(formas)
    px = 3
    py = ROWS - 1
    game_over = False
    pontuacao = 0

# ---------------- RENDER ----------------

def display():
    glClear(GL_COLOR_BUFFER_BIT)

    if game_over:
        glColor3f(1, 0, 0)
        desenhar_texto(2.5, 12, "GAME OVER")

        glColor3f(1, 1, 1)
        desenhar_texto(2, 10, f"Pontuação final: {pontuacao}")
        desenhar_texto(1.5, 8, "Pressione R para reiniciar")
    else:
        desenhar_grid()
        desenhar_peca()

        glColor3f(1, 1, 1)
        desenhar_texto(0.5, ROWS - 1, f"Score: {pontuacao}")

    glutSwapBuffers()

# ---------------- CONTROLES ----------------

def teclado(tecla, x, y):
    global px, py, peca

    if game_over:
        if tecla == b'r':
            resetar_jogo()
        return

    if tecla == b'a' and not colisao(px-1, py, peca):
        px -= 1
    elif tecla == b'd' and not colisao(px+1, py, peca):
        px += 1
    elif tecla == b's' and not colisao(px, py-1, peca):
        py -= 1
    elif tecla == b'w':
        nova = [(y, -x) for (x, y) in peca]
        if not colisao(px, py, nova):
            peca = nova

    glutPostRedisplay()

# ---------------- LOOP ----------------

def timer(v):
    global py, game_over

    if not game_over:
        if not colisao(px, py-1, peca):
            py -= 1
        else:
            if fixar_peca():
                game_over = True
            else:
                limpar_linhas()
                nova_peca()

    glutPostRedisplay()
    glutTimerFunc(300, timer, 1)

# ---------------- INIT ----------------

def init():
    glClearColor(0, 0, 0, 1)
    glMatrixMode(GL_PROJECTION)
    gluOrtho2D(0, COLS, 0, ROWS)

glutInit(sys.argv)
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
glutInitWindowSize(400, 800)
glutCreateWindow(b"Tetris OpenGL")

init()

glutDisplayFunc(display)
glutKeyboardFunc(teclado)
glutTimerFunc(300, timer, 1)

glutMainLoop()
