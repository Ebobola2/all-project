"""
DEAD SIGNAL — Zombie Escape Roguelike v3
pip install ursina  →  python zombie_escape.py

УПРАВЛЕНИЕ:
  WASD + мышь — движение/обзор
  ЛКМ / E     — выстрел
  R           — перезарядка
  Пробел      — прыжок
  ESC         — выход / рестарт (R) после смерти
"""

from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import random, math
from time import perf_counter

app = Ursina(title='DEAD SIGNAL', borderless=False)
window.fps_counter.enabled = True
window.exit_button.visible = False

# ── КОНСТАНТЫ ────────────────────────────────
FLOOR_COUNT    = 5
MAZE_W         = 18
MAZE_H         = 18
WALL_H         = 3
ZOMBIE_COUNT   = 6
AMMO_PICKUPS   = 4
HEALTH_ITEMS   = 2
PLAYER_HP      = 100
ZOMBIE_HP      = 3
ZOMBIE_SPEED   = 2.2
ZOMBIE_DAMAGE  = 15
SHOOT_CD       = 0.35
PICKUP_DIST    = 1.6

# ── ЦВЕТА ────────────────────────────────────
C_WALL   = color.rgb(110, 110, 110)
C_FLOOR  = color.rgb(90,  90,  90)
C_CEIL   = color.rgb(70,  70,  70)
C_ZOMBIE = color.rgb(70,  180, 50)
C_KEY    = color.rgb(255, 210, 0)
C_DOOR   = color.rgb(0,   180, 255)
C_TRAP   = color.rgb(220, 30,  30)
C_AMMO   = color.rgb(255, 140, 0)
C_HEALTH = color.rgb(220, 50,  80)

def E(*args, **kw):
    """Entity с unlit=True — цвет не зависит от освещения."""
    kw.setdefault('unlit', True)
    return Entity(*args, **kw)

# ── СОСТОЯНИЕ ИГРЫ ───────────────────────────
class GS:
    def reset(self):
        self.floor=1; self.hp=PLAYER_HP; self.has_key=False
        self.ammo=30; self.kills=0; self.dead=False; self.won=False
        self.shoot_t=0; self.reloading=False; self.inv_t=0; self.flash_t=0
gs = GS(); gs.reset()

class LM:
    def __init__(self):
        self.ents=[]; self.zombies=[]; self.bullets=[]
        self.traps=[]; self.ammos=[]; self.healths=[]
        self.key=None; self.door=None; self.start=(2,1,2)
    def clear(self):
        for e in list(self.ents):
            try: destroy(e)
            except: pass
        self.ents=[]; self.zombies=[]; self.bullets=[]
        self.traps=[]; self.ammos=[]; self.healths=[]
        self.key=None; self.door=None; self.start=(2,1,2)
lm = LM(); lm.clear()

# ── ЛАБИРИНТ DFS ─────────────────────────────
def gen_maze(w, h):
    g = [[1]*w for _ in range(h)]
    def carve(cx, cy):
        for dx,dy in random.sample([(0,2),(0,-2),(2,0),(-2,0)],4):
            nx,ny=cx+dx,cy+dy
            if 0<nx<w-1 and 0<ny<h-1 and g[ny][nx]:
                g[cy+dy//2][cx+dx//2]=0; g[ny][nx]=0; carve(nx,ny)
    g[1][1]=0; carve(1,1)
    return g

# ── ЗОМБИ ────────────────────────────────────
class Zombie(Entity):
    def __init__(self, pos):
        super().__init__(model='cube', color=C_ZOMBIE, unlit=True,
                         scale=(0.75,1.7,0.75), position=pos, collider='box')
        self.hp=ZOMBIE_HP; self.spd=ZOMBIE_SPEED*random.uniform(.75,1.25)
        self.atk=random.uniform(0,1); self.alive=True
        self._t=random.uniform(0,6.28)
        self.head=E(parent=self, model='cube', color=color.rgb(90,200,65),
                    scale=(0.9,0.55,0.9), position=(0,0.63,0))
        self.el=E(parent=self.head, model='sphere', color=color.red,
                  scale=0.28, position=(-0.22,0.05,-0.46))
        self.er=E(parent=self.head, model='sphere', color=color.red,
                  scale=0.28, position=(0.22,0.05,-0.46))
        lm.zombies.append(self); lm.ents.append(self)

    def update(self):
        if not self.alive or gs.dead or gs.won: return
        d=distance(self.position, player.position)
        if d<26:
            self.position+=(player.position-self.position).normalized()*self.spd*time.dt
            self.look_at(Vec3(player.x,self.y,player.z))
            self._t+=time.dt*4
            self.rotation_z=math.sin(self._t)*10
        if d<1.3:
            self.atk-=time.dt
            if self.atk<=0:
                self.atk=1.0; hit_player(ZOMBIE_DAMAGE)

    def hit(self):
        self.hp-=1
        self.color=color.white
        invoke(lambda: setattr(self,'color',C_ZOMBIE) if self.alive else None, delay=0.08)
        if self.hp<=0: self.die()

    def die(self):
        self.alive=False; gs.kills+=1
        fx=E(model='sphere',color=color.rgba(70,200,50,150),scale=1.2,position=self.position)
        lm.ents.append(fx); invoke(lambda:destroy(fx),delay=0.25)
        destroy(self)
        if self in lm.zombies: lm.zombies.remove(self)
        update_hud()

# ── ПУЛЯ ─────────────────────────────────────
class Bullet(Entity):
    def __init__(self, pos, d):
        super().__init__(model='sphere', color=color.rgb(255,240,80),
                         unlit=True, scale=0.09, position=pos)
        self.d=d.normalized(); self.life=1.8; self.ok=True
        lm.bullets.append(self); lm.ents.append(self)
    def update(self):
        if not self.ok: return
        self.position+=self.d*38*time.dt
        self.life-=time.dt
        if self.life<=0: self._die(); return
        for z in list(lm.zombies):
            if z.alive and distance(self.position,z.position)<0.95:
                z.hit(); self._die(); return
    def _die(self):
        self.ok=False
        if self in lm.bullets: lm.bullets.remove(self)
        destroy(self)

# ── ПОСТРОЕНИЕ УРОВНЯ ─────────────────────────
def build_level(fn):
    lm.clear(); gs.has_key=False
    grid=gen_maze(MAZE_W,MAZE_H)
    opens=[(x,z) for z in range(MAZE_H) for x in range(MAZE_W) if not grid[z][x]]
    random.shuffle(opens); used=set()
    def pick():
        for c in opens:
            if c not in used: used.add(c); return c
        return opens[0]
    sx,sz=opens[0]; used.add((sx,sz))
    lm.start=(sx*2,1,sz*2)

    for row in range(MAZE_H):
        for col in range(MAZE_W):
            if not grid[row][col]:
                sh=85+((row+col)%2)*15
                E(model='cube', color=color.rgb(sh,sh,sh),
                  scale=(2,.2,2), position=(col*2,-.1,row*2), collider='box')
    for row in range(MAZE_H):
        for col in range(MAZE_W):
            if grid[row][col]:
                w=E(model='cube', color=C_WALL,
                    scale=(2,WALL_H,2), position=(col*2,WALL_H/2,row*2), collider='box')
                lm.ents.append(w)
                lm.ents.append(E(model='cube', color=color.rgb(140,140,140),
                      scale=(2.02,.18,2.02), position=(col*2,WALL_H-.05,row*2)))
    ceil=E(model='plane', color=C_CEIL, scale=(MAZE_W*2,1,MAZE_H*2),
           position=(MAZE_W-1,WALL_H,MAZE_H-1), rotation=(180,0,0), collider='box')
    lm.ents.append(ceil)
    for row in range(0,MAZE_H,4):
        for col in range(0,MAZE_W,4):
            if not grid[row][col]:
                lm.ents.append(E(model='sphere',color=color.rgb(255,200,100),
                                 scale=0.3,position=(col*2,WALL_H-.1,row*2)))

    kx,kz=pick()
    key=E(model='cube',color=C_KEY,scale=(.45,.65,.12),
          position=(kx*2,.6,kz*2),collider='box')
    E(parent=key,model='cube',color=C_KEY,scale=(1.5,.35,1))
    key.animate('rotation_y',360,duration=2.5,loop=True)
    key.animate_y(.85,duration=1,curve=curve.in_out_sine,loop=True)
    E(model='plane',color=color.rgba(255,215,0,100),
      scale=(1.2,1,1.2),position=(kx*2,.04,kz*2))
    lm.key=key; lm.ents.append(key)

    ex,ez=opens[-2]
    door=E(model='cube',color=C_DOOR,scale=(1.6,WALL_H,.25),
           position=(ex*2,WALL_H/2,ez*2),collider='box')
    lift=E(model='plane',color=color.rgba(0,200,255,180),
           scale=(1.8,1,1.8),position=(ex*2,.05,ez*2))
    lift.animate('color',color.rgba(0,255,200,60),duration=.8,loop=True,curve=curve.in_out_sine)
    for dy in [.3,.7,1.1]:
        lm.ents.append(E(model='cube',color=color.rgba(0,220,255,220),
                         scale=(.22,.16,.22),position=(ex*2,dy+.1,ez*2-.22)))
    lm.door=door; lm.ents+=[door,lift]

    for _ in range(3+fn):
        tx,tz=pick()
        lm.ents.append(E(model='cube',color=C_TRAP,scale=(1.9,.12,1.9),position=(tx*2,.04,tz*2)))
        lm.ents.append(E(model='cube',color=color.rgb(255,80,0),scale=(.3,.15,1.9),position=(tx*2,.09,tz*2)))
        lm.ents.append(E(model='cube',color=color.rgb(255,80,0),scale=(1.9,.15,.3),position=(tx*2,.09,tz*2)))
        lm.traps.append((tx*2,tz*2))

    for _ in range(AMMO_PICKUPS):
        ax,az=pick()
        a=E(model='cube',color=C_AMMO,scale=(.22,.42,.22),position=(ax*2,.3,az*2),collider='box')
        a.animate('rotation_y',360,duration=3,loop=True)
        lm.ammos.append(a); lm.ents.append(a)

    for _ in range(HEALTH_ITEMS):
        hx,hz=pick()
        h=E(model='cube',color=C_HEALTH,scale=(.45,.45,.45),position=(hx*2,.35,hz*2),collider='box')
        E(parent=h,model='cube',color=color.white,scale=(1.1,.35,.35))
        E(parent=h,model='cube',color=color.white,scale=(.35,1.1,.35))
        h.animate('rotation_y',360,duration=3,loop=True)
        h.animate_y(.55,duration=1.2,curve=curve.in_out_sine,loop=True)
        lm.healths.append(h); lm.ents.append(h)

    for _ in range(ZOMBIE_COUNT+fn*2):
        zx,zz=pick()
        Zombie((zx*2,1,zz*2))
    update_hud()

# ── HUD ──────────────────────────────────────
hud={}; hit_overlay=None

def build_hud():
    global hit_overlay
    for v in list(hud.values()):
        try: destroy(v)
        except: pass
    hud.clear()
    hud['cross']=Text('+',origin=(0,0),scale=2.2,color=color.rgba(255,255,255,200))
    hud['hp']   =Text('',origin=(-.5,-.5),position=window.bottom_left+Vec2(.015,.04),scale=1.3,color=color.rgb(230,60,60))
    hud['ammo'] =Text('',origin=(.5,-.5),position=window.bottom_right+Vec2(-.015,.04),scale=1.3,color=color.rgb(255,160,40))
    hud['floor']=Text('',origin=(0,.5),position=Vec2(0,.46),scale=1.1,color=color.rgb(100,220,255))
    hud['key']  =Text('',origin=(0,.5),position=Vec2(0,.41),scale=1.0,color=C_KEY)
    hud['kills']=Text('',origin=(-.5,.5),position=window.top_left+Vec2(.015,-.04),scale=.95,color=color.rgb(100,255,100))
    hud['msg']  =Text('',origin=(0,0),scale=1.6,color=color.white)
    hud['msg'].visible=False
    hit_overlay=Entity(model='quad',color=color.rgba(255,0,0,0),scale=(2,1),z=-.1,parent=camera.ui)

def update_hud():
    if 'hp' not in hud: return
    hud['hp'].text   =f'HP  {gs.hp} / {PLAYER_HP}'
    hud['ammo'].text ='ПЕРЕЗАРЯДКА...' if gs.reloading else f'ПАТРОНЫ  {gs.ammo}'
    hud['floor'].text=f'ЭТАЖ  {gs.floor} / {FLOOR_COUNT}  ▶  КРЫША'
    hud['key'].text  ='★ КЛЮЧ НАЙДЕН — ищи синий лифт!' if gs.has_key else ''
    hud['kills'].text=f'☠  {gs.kills}'

def msg(text,dur=2,col=color.white):
    if 'msg' not in hud: return
    hud['msg'].text=text; hud['msg'].color=col; hud['msg'].visible=True
    invoke(lambda: hud['msg'].__setattr__('visible',False),delay=dur)

# ── УРОН ─────────────────────────────────────
def hit_player(dmg):
    if gs.inv_t>0 or gs.dead: return
    gs.hp-=dmg; gs.inv_t=.7; gs.flash_t=.25
    update_hud()
    if gs.hp<=0: die_screen()

def die_screen():
    gs.dead=True; mouse.locked=False
    Entity(model='quad',scale=(2,1),color=color.rgba(0,0,0,200),z=-.15,parent=camera.ui)
    Text('ВЫ ПОГИБЛИ',origin=(0,0),scale=3.2,color=color.red,position=(0,.18),parent=camera.ui)
    Text(f'Этаж: {gs.floor}/{FLOOR_COUNT}   Убито: {gs.kills}',origin=(0,0),scale=1.1,color=color.white,position=(0,0),parent=camera.ui)
    Text('[R] — заново',origin=(0,0),scale=.95,color=color.gray,position=(0,-.15),parent=camera.ui)

def win_screen():
    gs.won=True; mouse.locked=False
    Entity(model='quad',scale=(2,1),color=color.rgba(0,0,0,210),z=-.15,parent=camera.ui)
    Text('ЭВАКУАЦИЯ!',origin=(0,0),scale=3.6,color=color.rgb(255,220,0),position=(0,.22),parent=camera.ui)
    Text('Вертолёт заберёт вас с крыши!',origin=(0,0),scale=1.2,color=color.white,position=(0,.07),parent=camera.ui)
    Text(f'Зомби уничтожено: {gs.kills}',origin=(0,0),scale=1,color=color.cyan,position=(0,-.08),parent=camera.ui)
    Text('[R] — снова',origin=(0,0),scale=.9,color=color.gray,position=(0,-.22),parent=camera.ui)

# ── СТРЕЛЬБА ─────────────────────────────────
def shoot():
    if gs.reloading or gs.shoot_t>0 or gs.dead or gs.won: return
    if gs.ammo<=0: msg('НЕТ ПАТРОНОВ! [R] — перезарядка',1.5,color.red); return
    gs.ammo-=1; gs.shoot_t=SHOOT_CD
    Bullet(camera.world_position+camera.forward*.4, camera.forward)
    update_hud()

def reload():
    if gs.reloading or gs.ammo>=30 or gs.dead: return
    gs.reloading=True; update_hud()
    msg('Перезарядка...',1.8,color.orange)
    invoke(_fin_reload,delay=1.8)

def _fin_reload():
    gs.ammo=30; gs.reloading=False; update_hud()
    msg('Готов!',1,color.lime)

# ── ПРЕДМЕТЫ / ЛОВУШКИ ───────────────────────
def check_world():
    pp=player.position
    if lm.key and not gs.has_key:
        if distance(pp,lm.key.position)<PICKUP_DIST:
            gs.has_key=True; destroy(lm.key); lm.key=None
            msg('★ КЛЮЧ НАЙДЕН! Ищи синий лифт!',3.5,C_KEY); update_hud()
    if lm.door and gs.has_key:
        if distance(pp,lm.door.position)<PICKUP_DIST+1.2:
            next_floor()
    for a in list(lm.ammos):
        if distance(pp,a.position)<PICKUP_DIST:
            n=random.randint(8,15); gs.ammo=min(gs.ammo+n,60)
            lm.ammos.remove(a); destroy(a)
            msg(f'+{n} патронов',1.5,C_AMMO); update_hud()
    for h in list(lm.healths):
        if distance(pp,h.position)<PICKUP_DIST:
            n=random.randint(20,35); gs.hp=min(gs.hp+n,PLAYER_HP)
            lm.healths.remove(h); destroy(h)
            msg(f'+{n} HP',1.5,C_HEALTH); update_hud()
    for (tx,tz) in lm.traps:
        if abs(pp.x-tx)<.9 and abs(pp.z-tz)<.9:
            hit_player(ZOMBIE_DAMAGE); msg('☠ ЗАРАЖЁННАЯ ЗОНА!',1.2,color.red); break

def next_floor():
    gs.floor+=1
    if gs.floor>FLOOR_COUNT: win_screen(); return
    msg(f'ЭТАЖ {gs.floor} — выше!',3,color.cyan)
    build_level(gs.floor)
    player.position=Vec3(*lm.start)
    try: player.velocity=Vec3(0,0,0)
    except: pass

def restart():
    gs.reset()
    for e in [e for e in scene.entities if getattr(e,'parent',None) is camera.ui and e is not hit_overlay]:
        try: destroy(e)
        except: pass
    build_level(gs.floor); player.position=Vec3(*lm.start)
    try: player.velocity=Vec3(0,0,0)
    except: pass
    mouse.locked=True; build_hud(); update_hud()
    msg('Зомби всюду. Доберись до крыши!',3.5,color.orange)

# ── ИНИЦИАЛИЗАЦИЯ ────────────────────────────
sky=Sky(); sky.color=color.rgb(50,50,50)
scene.fog_color=color.rgb(80,80,80)
scene.fog_density=0.04

player=FirstPersonController(position=(2,1,2),gravity=1.0,jump_height=2.5,speed=6,mouse_sensitivity=Vec2(40,40))
player.cursor.visible=False
mouse.locked=True; mouse.visible=False

build_hud(); build_level(gs.floor); player.position=Vec3(*lm.start)
msg('DEAD SIGNAL\nЗолотой ключ → Синий лифт → Крыша\n[ЛКМ] стрелять  [R] перезарядка  [Пробел] прыжок',6,color.orange)

# ── ГЛАВНЫЙ ЦИКЛ ─────────────────────────────
def update():
    if gs.dead or gs.won:
        if held_keys['r']: restart()
        return
    if held_keys['escape']: application.quit()
    if gs.shoot_t>0: gs.shoot_t-=time.dt
    if gs.inv_t>0:   gs.inv_t  -=time.dt
    if hit_overlay:
        if gs.flash_t>0:
            gs.flash_t-=time.dt
            hit_overlay.color=color.rgba(255,0,0,max(0,int(180*gs.flash_t/.25)))
        else:
            hit_overlay.color=color.rgba(255,0,0,0)
    if held_keys['left mouse'] or held_keys['e']: shoot()
    if held_keys['r']: reload()
    check_world()
    if player.y<-4:
        hit_player(35); player.position=Vec3(*lm.start)
        try: player.velocity=Vec3(0,0,0)
        except: pass
        msg('Упал!',1,color.red)

app.run()