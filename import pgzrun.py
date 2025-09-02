import pgzrun
import pgzrun.music as music   # pode variar dependendo da versão

def draw():
    screen.clear()
    screen.draw.text("Testando música...", (50, 50), fontsize=50, color="white")

def update():
    pass

def on_key_down():
    # toca a música ao apertar uma tecla
    music.play("sfx_bgm")

pgzrun.go()
