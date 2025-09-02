# -*- coding: utf-8 -*-
# Meu jogo de plataforma para o teste python Kodland! Aventura Alien!
# Pensei em usar so o que a especificacao pediu: PgZero, Pygame.Rect e mais umas coisinhas.

import math
import random
from pygame import Rect # A regra permite essa parte do Pygame, entao ta de boa.
from pgzero.builtins import Actor, music, sounds, images # Importei o essencial do PgZero

WIDTH = 1050
HEIGHT = 600
TITLE = "Aventura Alien"

# ------------------------
# Minhas imagens e sons (estao nas pastas /images e /sounds)
# ------------------------

HERO_IDLE = ["character_beige_idle"]
HERO_WALK = ["character_beige_walk_a", "character_beige_walk_b"]
HERO_JUMP = ["character_beige_jump"]
ENEMY_IDLE = ["slime_normal_idle"]
ENEMY_WALK = ["slime_normal_walk_a", "slime_normal_walk_b"]
COIN_FRAMES = ["coin_gold_idle", "coin_gold_idle"]

BG_IMAGE = "background_color_hills"

# ------------------------
# Onde o jogo esta agora (menu, rodando, acabou)
# ------------------------
STATE_MENU = "menu"
STATE_RUNNING = "running"
STATE_GAME_OVER = "game_over"

game_state = STATE_MENU
music_on = True

BUTTONS = {
	"start": Rect(WIDTH // 2 - 110, 230, 220, 48),
	"music": Rect(WIDTH // 2 - 110, 290, 220, 48),
	"exit": Rect(WIDTH // 2 - 110, 350, 220, 48),
}

# ------------------------
# Funcoes que me ajudam
# ------------------------
def check_assets():
	# So um teste rapido pra ver se todas as imagens estao aqui.
	for asset in HERO_IDLE + HERO_WALK + HERO_JUMP + ENEMY_IDLE + ENEMY_WALK + COIN_FRAMES + [BG_IMAGE]:
		if not hasattr(images, asset):
			print(f"Erro: Eita! A imagem '{asset}' nao ta na pasta 'images'.")
			raise SystemExit

def load_music():
	# Liga ou desliga a musica de fundo.
	global music_on
	if music_on:
		try:
			music.play("sfx_bgm") # Toca a musica, sem precisar da extensao do arquivo.
			music.set_volume(0.3)
		except Exception as e:
			print(f"Ops, nao consegui carregar a musica de fundo: {e}")
	else:
		music.stop()

def draw_button(r: Rect, text: str, active: bool = True):
	# Desenhei esse botao aqui pra usar no menu.
	color = (40, 160, 90) if active else (120, 120, 120)
	outline = (255, 255, 255)
	screen.draw.filled_rect(r, color)
	screen.draw.rect(r, outline)
	screen.draw.text(
		text,
		center=(r.centerx, r.centery),
		fontsize=36,
		shadow=(1, 1),
		scolor="black",
		color="white",
	)

def rect_from_actor(a):
	# Pega a imagem do ator e cria um retangulo de colisao pra ele.
	w, h = getattr(images, a.image).get_size()
	# Lembre-se: no Pgzero, Actor.x/y e o centro do sprite.
	return Rect(int(a.x - w/2), int(a.y - h/2), w, h)

def sfx_click():
	# O som que toca quando a gente clica nos botoes.
	try:
		sounds.sfx_select.play()
	except Exception:
		print("Erro ao tocar som de clique")

# ------------------------
# O mundo (as plataformas do meu jogo)
# ------------------------
# As constantes de fisica estao em pixels por segundo pra ficar mais suave.
MOVE_SPEED = 220.0       # px/s (velocidade horizontal)
GRAVITY = 2200.0         # px/s^2 (aceleracao)
JUMP_VELOC = 900.0       # px/s (o empurrao inicial do pulo)
MAX_FALL = 1400.0        # px/s (velocidade maxima de queda)
COYOTE_TIME = 0.12       # Esse e o "Coyote Time" pra pular no ar.
JUMP_BUFFER = 0.12       # O buffer pra pular logo depois de tocar no chao.
AIR_CONTROL = 0.65       # O quanto de controle eu tenho no ar.

class Platform:
	def __init__(self, x, y, w, h):
		self.rect = Rect(x, y, w, h)

	def draw(self):
		screen.draw.filled_rect(self.rect, (60, 60, 80))
		screen.draw.rect(self.rect, (160, 160, 200))

PLATFORMS = [
	Platform(0, HEIGHT - 20, WIDTH, 24),
	Platform(150, 420, 220, 18),
	Platform(400, 360, 200, 18),
	Platform(680, 300, 220, 18),
	Platform(160, 260, 160, 16),
]

# ------------------------
# Minha logica de colisao
# ------------------------
def move_and_collide(rect: Rect, dx: float, dy: float, solids):
	"""
	Tenta mover o retangulo e se bater, resolve o problema por eixo pra nao bugar.
	Devolve o novo retangulo e onde bateu (chao ou teto).
	"""
	new = rect.copy()
	hit_y = None

	# Primeiro move no eixo X
	if dx != 0:
		step_x = int(round(dx))
		new.x += step_x
		for s in solids:
			if new.colliderect(s.rect):
				if step_x > 0:
					new.right = s.rect.left
				else:
					new.left = s.rect.right
				break

	# Depois move no eixo Y
	if dy != 0:
		step_y = int(round(dy))
		new.y += step_y
		for s in solids:
			if new.colliderect(s.rect):
				if step_y > 0:
					# Bateu no chao
					new.bottom = s.rect.top
					hit_y = "floor"
				else:
					# Bateu no teto
					new.top = s.rect.bottom
					hit_y = "ceiling"
				break

	return new, hit_y

# ------------------------
# Minha classe de ator animado
# ------------------------
class AnimatedActor:
	def __init__(self, frames, pos):
		self.frames = frames[:]
		self.index = 0
		self.timer = 0.0
		self.rate = 0.18
		# Comeca com o primeiro quadro e a posicao que eu dei
		self.actor = Actor(self.frames[0], pos=pos)
		self.flip_x = False

	@property
	def image(self):
		return self.actor.image

	@image.setter
	def image(self, name):
		self.actor.image = name

	@property
	def x(self):
		return self.actor.x

	@x.setter
	def x(self, value):
		self.actor.x = value

	@property
	def y(self):
		return self.actor.y

	@y.setter
	def y(self, value):
		self.actor.y = value

	def update_anim(self, dt):
		# Mudo pro proximo quadro da animacao.
		self.timer += dt
		if self.timer >= self.rate:
			self.timer -= self.rate
			self.index = (self.index + 1) % max(1, len(self.frames))
			self.actor.image = self.frames[self.index]

	def draw(self):
		self.actor.flip_x = self.flip_x
		self.actor.draw()

	def rect(self):
		return rect_from_actor(self.actor)

# ------------------------
# A classe do meu jogador
# ------------------------
class Player:
	def __init__(self, pos):
		# 'pos' e a posicao inicial (centro) que eu vou dar pra ele.
		self.anim_idle = AnimatedActor(HERO_IDLE, pos)
		self.anim_walk = AnimatedActor(HERO_WALK, pos)
		self.anim_jump = AnimatedActor(HERO_JUMP, pos)
		self.state = "idle"
		# velocidades em pixels/segundo
		self.vx = 0.0
		self.vy = 0.0
		self.grounded = False
		self.coyote = 0.0
		self.jump_buf = 0.0
		self.facing = 1
		self.hit_cooldown = 0.0
		self.score = 0
		self.health = 3

	def image_actor(self):
		# Qual animacao usar agora?
		if self.state == "jump":
			return self.anim_jump
		if self.state == "walk":
			return self.anim_walk
		return self.anim_idle

	def rect(self):
		return self.image_actor().rect()

	def fix_spawn_collision(self, platforms):
		"""
		Pra ter certeza que o jogador nao nasce preso em uma plataforma.
		Move ele pra fora se precisar.
		"""
		act = self.image_actor()
		r = act.rect()
		for p in platforms:
			if r.colliderect(p.rect):
				# Coloco ele em cima da plataforma.
				r.bottom = p.rect.top
				# E se o centro dele estiver dentro da plataforma, empurro pra esquerda.
				if (r.centerx > p.rect.left) and (r.centerx < p.rect.right):
					r.right = p.rect.left - 6
				# Finalmente, atualizo a posicao dele.
				act.actor.x = r.x + r.w / 2
				act.actor.y = r.y + r.h / 2
				self.vy = 0.0
				self.grounded = True
				break

	def update(self, dt):
		# Lendo o teclado pra saber pra onde mover.
		global keyboard

		# --- Checa o input horizontal
		move = 0
		if keyboard.left or keyboard.a:
			move -= 1
		if keyboard.right or keyboard.d:
			move += 1

		# Velocidade que eu quero
		target_vx = MOVE_SPEED * move
		accel = 6000.0 * (AIR_CONTROL if not self.grounded else 1.0)
		self.vx = _approach(self.vx, target_vx, accel * dt)

		if move != 0:
			self.facing = 1 if move > 0 else -1

		# --- Aplica a gravidade
		self.vy = min(self.vy + GRAVITY * dt, MAX_FALL)

		# --- Controlando os pulos
		if self.grounded:
			self.coyote = COYOTE_TIME
		else:
			self.coyote = max(0.0, self.coyote - dt)

		if (keyboard.space or keyboard.up or keyboard.w):
			self.jump_buf = JUMP_BUFFER
		else:
			self.jump_buf = max(0.0, self.jump_buf - dt)

		# Pulo se der certo!
		if self.jump_buf > 0 and self.coyote > 0:
			self.vy = -JUMP_VELOC
			self.grounded = False
			self.coyote = 0.0
			self.jump_buf = 0.0
			try:
				sounds.sfx_jump.play()
			except Exception:
				pass

		# --- Move e checa as colisoes
		act = self.image_actor()
		r = act.rect()
		r_after_x, _ = move_and_collide(r, self.vx * dt, 0, PLATFORMS)
		r_after_xy, hit_y = move_and_collide(r_after_x, 0, self.vy * dt, PLATFORMS)

		# Atualizo a posicao do meu personagem.
		act.actor.x = r_after_xy.x + (r_after_xy.w / 2)
		act.actor.y = r_after_xy.y + (r_after_xy.h / 2)

		# O que fazer se eu bati em alguma coisa.
		if hit_y == "floor":
			self.vy = 0
			self.grounded = True
		elif hit_y == "ceiling":
			if self.vy < 0:
				self.vy = 0
			self.grounded = False
		else:
			self.grounded = False

		# Nao vou deixar o jogador sair da tela!
		if act.actor.left < 0:
			act.actor.left = 0
			self.vx = 0
		if act.actor.right > WIDTH:
			act.actor.right = WIDTH
			self.vx = 0

		# Mudo a animacao de acordo com o que ele esta fazendo.
		if not self.grounded:
			self.state = "jump"
		elif abs(self.vx) > 20:
			self.state = "walk"
		else:
			self.state = "idle"

		# Mantenho a posicao e a direcao de todas as animacoes sincronizadas.
		for anim in (self.anim_idle, self.anim_walk, self.anim_jump):
			anim.x = round(act.actor.x)
			anim.y = round(act.actor.y)
			anim.flip_x = (self.facing < 0)

		# Abaixo o tempo de invulnerabilidade.
		if self.hit_cooldown > 0:
			self.hit_cooldown = max(0.0, self.hit_cooldown - dt)

	def draw(self):
		self.image_actor().draw()

def _approach(value, target, delta):
	# Essa funcao serve pra suavizar a aceleracao, nao ficar tao brusco.
	if value < target:
		return min(value + delta, target)
	return max(value - delta, target)

# ------------------------
# Meus inimigos e moedas
# ------------------------
class PatrollingEnemy:
	def __init__(self, x1, x2, y):
		self.left = x1
		self.right = x2
		self.speed = 90.0  # px/s
		self.dir = 1
		self.anim_idle = AnimatedActor(ENEMY_IDLE, (x1, y))
		self.anim_walk = AnimatedActor(ENEMY_WALK, (x1, y))
		self.state = "walk"

	def update(self, dt):
		act = self.anim_walk if self.state == "walk" else self.anim_idle
		act.x += self.dir * self.speed * dt
		# Chegou no limite? Vira pro outro lado.
		if act.x < self.left:
			act.x = self.left
			self.dir = 1
		if act.x > self.right:
			act.x = self.right
			self.dir = -1
		act.flip_x = (self.dir < 0)
		# Mantenho as animacoes na mesma posicao e direcao.
		self.anim_walk.x = self.anim_idle.x = act.x
		self.anim_walk.y = self.anim_idle.y = act.y
		self.anim_walk.flip_x = self.anim_idle.flip_x = act.flip_x
		self.anim_walk.update_anim(dt)
		self.anim_idle.update_anim(dt)

	def draw(self):
		(self.anim_walk if self.state == "walk" else self.anim_idle).draw()

	def rect(self):
		return (self.anim_walk if self.state == "walk" else self.anim_idle).rect()

class Coin:
	def __init__(self, pos):
		self.initial_pos = pos
		self.anim = AnimatedActor(COIN_FRAMES, pos)
		self.value = 1
		self.alive = True
		self.anim.rate = 0.15

	def update(self, dt):
		self.anim.update_anim(dt)

	def draw(self):
		if self.alive:
			self.anim.draw()

	def rect(self):
		return self.anim.rect()

	def reset(self):
		self.alive = True
		self.anim.x, self.anim.y = self.initial_pos

# ------------------------
# Os personagens do jogo
# ------------------------
player = Player((80, HEIGHT - 80))
# Garanto que o jogador nao comece dentro de uma plataforma.
player.fix_spawn_collision(PLATFORMS)

enemies = [
PatrollingEnemy(160, 300, 392),
PatrollingEnemy(440, 580, 332),
PatrollingEnemy(720, 860, 272),
]
coins = [
Coin((200, 380)),
Coin((480, 320)),
Coin((760, 260)),
Coin((860, 480)),
]

# ------------------------
# Minha funcao de desenhar tudo na tela
# ------------------------
def draw():
	screen.clear()
	try:
		screen.blit(BG_IMAGE, (0, 0))
	except Exception:
		screen.fill((20, 26, 36))

	if game_state == STATE_MENU:
		draw_menu()
	elif game_state == STATE_RUNNING:
		draw_game()
	elif game_state == STATE_GAME_OVER:
		draw_game_over()

def draw_menu():
	screen.draw.text(
		"Aventura Alien",
		center=(WIDTH // 2, 130),
		fontsize=64,
		color="yellow",
		shadow=(2, 2),
		scolor="black",
	)
	draw_button(BUTTONS["start"], "Comecar")
	draw_button(BUTTONS["music"], f"Musica: {'Ligada' if music_on else 'Desligada'}")
	draw_button(BUTTONS["exit"], "Sair")
	screen.draw.text(
		"Setas ou A/D para mover, Espaco ou W para pular",
		center=(WIDTH // 2, 460),
		fontsize=28,
		color="yellow",
	)

def draw_hud():
	screen.draw.text(f"Pontos: {player.score}  Vidas: {player.health}", (16, 18), fontsize=36, color="yellow")

def draw_game():
	for p in PLATFORMS:
		p.draw()
	for c in coins:
		c.draw()
	for e in enemies:
		e.draw()
	player.draw()
	draw_hud()

def draw_game_over():
	draw_game()
	r = Rect(WIDTH // 2 - 220, HEIGHT // 2 - 90, 440, 180)
	screen.draw.filled_rect(r, (0, 0, 0))
	screen.draw.rect(r, (255, 255, 255))
	screen.draw.text("Fim de Jogo!", center=r.center, fontsize=64, color="white")
	screen.draw.text("Clique para voltar ao menu", center=(r.centerx, r.centery + 50),
					 fontsize=32, color="white")

# ------------------------
# O loop do meu jogo
# ------------------------
def update(dt):
	if game_state != STATE_RUNNING:
		return

	player.update(dt)
	for e in enemies:
		e.update(dt)
	for c in coins:
		c.update(dt)

	# Colisao com inimigos
	for e in enemies:
		if player.hit_cooldown <= 0 and player.rect().colliderect(e.rect()):
			try:
				sounds.sfx_hurt.play()
			except Exception:
				pass
			player.health -= 1
			player.hit_cooldown = 1.2
			# Empurro ele pra longe pra dar um tempo
			if player.rect().centerx > e.rect().centerx:
				player.vx = -220.0
			else:
				player.vx = 220.0
			player.vy = -420.0
			player.grounded = False
			if player.health <= 0:
				set_state(STATE_GAME_OVER)

	# Moedas!
	for c in coins:
		if c.alive and player.rect().colliderect(c.rect()):
			c.alive = False
			player.score += c.value
			try:
				sounds.sfx_coin.play()
			except Exception:
				pass

# Reseto as moedas quando ele pegar todas.
if all(not c.alive for c in coins):
	for c in coins:
		c.reset()
	player.score += 10  # Um bonus por completar o nivel!

# ------------------------
# Minhas funcoes de input
# ------------------------
def on_mouse_down(pos):
	global music_on
	if game_state == STATE_MENU:
		if BUTTONS["start"].collidepoint(pos):
			sfx_click()
			start_game()
		elif BUTTONS["music"].collidepoint(pos):
			sfx_click()
			music_on = not music_on
			load_music()
		elif BUTTONS["exit"].collidepoint(pos):
			sfx_click()
			raise SystemExit
	elif game_state == STATE_GAME_OVER:
		set_state(STATE_MENU)

def on_key_down(key):
	if key == key.ESCAPE:
		set_state(STATE_MENU)

def set_state(s):
	global game_state
	game_state = s

def start_game():
	# Reseto tudo pra comecar de novo!
	player.anim_idle.x = player.anim_walk.x = player.anim_jump.x = 80
	player.anim_idle.y = player.anim_walk.y = player.anim_jump.y = HEIGHT - 80
	player.vx = player.vy = 0.0
	player.grounded = True
	player.hit_cooldown = 0.0
	player.score = 0
	player.health = 3
	player.coyote = 0.0
	player.jump_buf = 0.0
	# reseto as moedas
	for c in coins:
		c.reset()
	# Garanto que ele nao comece preso em alguma plataforma.
	player.fix_spawn_collision(PLATFORMS)
	set_state(STATE_RUNNING)

# ------------------------
# Comecando o jogo de verdade!
# ------------------------
check_assets()
load_music()