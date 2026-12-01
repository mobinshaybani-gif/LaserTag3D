"""Playable Panda3D offline prototype: first-person arena and laser tag."""
import math
import random

from direct.showbase.ShowBase import ShowBase
from direct.showbase.ShowBaseGlobal import globalClock
from direct.gui.OnscreenText import OnscreenText
from panda3d.core import (
 AmbientLight,DirectionalLight,PointLight,Vec3,Vec4,WindowProperties,
 CollisionTraverser,CollisionNode,CollisionRay,CollisionHandlerQueue,
 CollisionSphere,BitMask32,KeyboardButton,LineSegs
)
from lasertag.ai.bot import BotBrain
from lasertag.game.match import Match
from lasertag.game.player import Player
from lasertag.game.scoring import award_hit
from lasertag.game.team import Team


class LaserTagApp(ShowBase):
 def __init__(self,settings):
  super().__init__()
  self.settings=settings
  self.gc=settings["game"]; self.pc=settings["player"]; self.ac=settings["arena"]
  self.disableMouse()
  self.setBackgroundColor(0.025,0.035,0.07,1)
  self._lighting(); self._arena(); self._match(); self._player()
  self._hud(); self._input(); self._raycast()
  self.elapsed=0.0; self.last_shot=-10.0; self.mouse_captured=True; self.paused=False
  self.capture_mouse()
  self.taskMgr.add(self.update_game,"game-update")

 def _lighting(self):
  ambient=AmbientLight("ambient"); ambient.setColor(Vec4(.42,.46,.58,1))
  self.render.setLight(self.render.attachNewNode(ambient))
  sun=DirectionalLight("sun"); sun.setColor(Vec4(.9,.92,1,1))
  sun_np=self.render.attachNewNode(sun); sun_np.setHpr(-35,-55,0); self.render.setLight(sun_np)
  for name,pos,color in (("blue-glow",(-20,-21,4),Vec4(.08,.22,1,1)),("red-glow",(20,21,4),Vec4(1,.08,.12,1)),("center-glow",(0,0,5),Vec4(.04,.55,.9,1))):
   lamp=PointLight(name); lamp.setColor(color); lamp.setAttenuation(Vec3(1,.025,.002))
   lamp_np=self.render.attachNewNode(lamp); lamp_np.setPos(*pos); self.render.setLight(lamp_np)

 def _cube(self,name,pos,scale,color):
  node=self.loader.loadModel("models/misc/rgbCube")
  node.reparentTo(self.render); node.setName(name); node.setPos(*pos); node.setScale(*scale); node.setColor(*color)
  return node

 def _arena(self):
  size=float(self.ac["size"]); height=float(self.ac["wall_height"])
  half=size/2
  # Main floor and perimeter walls.
  self._cube("floor",(0,0,-.5),(size,size,1),(.055,.075,.12,1))
  # High-contrast floor lanes and luminous architectural details.
  tile=(.075,.105,.16,1); trim=(.04,.28,.39,1)
  for i in range(-5,6):
   self._cube(f"floor-grid-x-{i}",(i*5,0,.015),(.035,size-2,.025),trim)
   self._cube(f"floor-grid-y-{i}",(0,i*5,.016),(size-2,.035,.025),trim)
  for y in (-27,-18,-9,9,18,27):
   self._cube(f"floor-panel-{y}",(0,y,.025),(size-4,.08,.035),(.12,.2,.29,1))
  # Overhead trusses and suspended light bars give the arena a finished indoor feel.
  for x in (-18,-9,0,9,18):
   self._cube(f"ceiling-truss-{x}",(x,0,height+2),(.22,size-2,.28),(.12,.18,.27,1))
   self._cube(f"ceiling-light-{x}",(x,0,height+.9),(.16,size-5,.12),(.08,.72,1,1))
  for y in (-18,0,18):
   self._cube(f"ceiling-crossbeam-{y}",(0,y,height+2),(size-2,.22,.28),(.12,.18,.27,1))
  wall=(.11,.16,.25,1)
  self._cube("wall-n",(0,half,height/2),(size,1,height),wall)
  self._cube("wall-s",(0,-half,height/2),(size,1,height),wall)
  self._cube("wall-e",(half,0,height/2),(1,size,height),wall)
  self._cube("wall-w",(-half,0,height/2),(1,size,height),wall)

  # Bright perimeter rails make the arena easier to read at a glance.
  cyan=(.05,.72,1,1); red=(1,.12,.22,1); blue=(.12,.35,1,1)
  self._cube("rail-n",(0,half-.65,height-.35),(size-2,.12,.16),cyan)
  self._cube("rail-s",(0,-half+.65,height-.35),(size-2,.12,.16),cyan)
  self._cube("rail-e",(half-.65,0,height-.35),(.12,size-2,.16),cyan)
  self._cube("rail-w",(-half+.65,0,height-.35),(.12,size-2,.16),cyan)

  # Two recognizable team starting zones.
  for x,y,color,label in [(-20,-21,blue,"blue-base"),(20,21,red,"red-base")]:
   self._cube(label+"-pad",(x,y,.04),(10,8,.12),color)
   self._cube(label+"-back",(x,y+(-3 if y<0 else 3),1.6),(10,.45,3.2),(.12,.18,.28,1))
   self._cube(label+"-left",(x-4.8,y,1.1),(.4,6,2.2),color)
   self._cube(label+"-right",(x+4.8,y,1.1),(.4,6,2.2),color)

  self.solid_boxes=[(0,0,2.5,2.5),(-7,0,3.5,.65),(7,0,3.5,.65)]
  # Add collision footprints for base walls, pillars, bunker and every cover piece.
  self.solid_boxes.extend([(-20,-24,5,.225),(-24.8,-21,.2,3),(-15.2,-21,.2,3),(20,24,5,.225),(15.2,21,.2,3),(24.8,21,.2,3)])
  self.solid_boxes.extend([(x,y,.6,.6) for x,y in [(-25,-25),(25,-25),(-25,25),(25,25)]])
  # Perimeter walls, base walls and corner pillars also block laser beams.
  self.solid_boxes.extend([(0,half,size/2,.5),(0,-half,size/2,.5),(half,0,.5,size/2),(-half,0,.5,size/2)])
  self.solid_boxes.extend([(-20,-24,5,.225),(-24.8,-21,.2,3),(-15.2,-21,.2,3),(20,24,5,.225),(15.2,21,.2,3),(24.8,21,.2,3)])
  self.solid_boxes.extend([(x,y,.6,.6) for x,y in [(-25,-25),(25,-25),(-25,25),(25,25)]])
  # Central multi-part bunker with two firing lanes.
  bunker=(.18,.25,.34,1)
  self._cube("center-bunker-core",(0,0,1.6),(5,5,3.2),bunker)
  self._cube("center-bunker-wing-l",(-7,0,1.15),(7,1.1,2.3),bunker)
  self._cube("center-bunker-wing-r",(7,0,1.15),(7,1.1,2.3),bunker)
  self._cube("center-bunker-top",(0,0,3.35),(8,1.2,.25),(.08,.58,.82,1))

  # Alternating waist-high cover creates several routes across the map.
  cover=(.22,.31,.43,1)
  placements=[
   (-15,-10,4,2.2),(-7,-12,2.2,4),(7,-12,2.2,4),(15,-10,4,2.2),
   (-15,10,4,2.2),(-7,12,2.2,4),(7,12,2.2,4),(15,10,4,2.2),
   (-22,0,2.2,5),(22,0,2.2,5),(-3,-21,5,2),(3,21,5,2),
   (-10,2,3,1.5),(10,-2,3,1.5)
  ]
  for i,(x,y,sx,sy) in enumerate(placements):
   self._cube(f"cover-{i}",(x,y,1.35),(sx,sy,2.7),cover)
   self.solid_boxes.append((x,y,sx/2,sy/2))

  # Corner pillars and low illuminated route markers.
  for i,(x,y) in enumerate([(-25,-25),(25,-25),(-25,25),(25,25)]):
   self._cube(f"pillar-{i}",(x,y,2.2),(1.2,1.2,4.4),(.16,.22,.32,1))
  for x in (-18,-9,0,9,18):
   self._cube(f"lane-marker-{x}",(x,-17,.08),(2,.18,.12),(.08,.42,.58,1))
   self._cube(f"lane-marker-n-{x}",(x,17,.08),(2,.18,.12),(.08,.42,.58,1))

 def _player(self):
  self.player_node=self.render.attachNewNode("human")
  # Spawn in a clear lane, away from the southern starting cover.
  self.player_node.setPos(0,-26,0)
  self.camera.reparentTo(self.player_node); self.camera.setPos(0,0,1.65)
  self._build_first_person_weapon()
  self.pitch=0.0; self.keys={k:False for k in ("w","a","s","d","shift")}
  self.player_radius=.45

 def _build_first_person_weapon(self):
  """Build a lightweight sci-fi blaster attached to the first-person camera."""
  self.weapon=self.camera.attachNewNode("first-person-laser-blaster")
  def part(name,pos,scale,color):
   model=self.loader.loadModel("models/misc/rgbCube")
   model.reparentTo(self.weapon); model.setName(name)
   model.setPos(*pos); model.setScale(*scale); model.setColor(*color)
   return model
  dark=(.045,.075,.12,1); metal=(.16,.24,.34,1)
  cyan=(.08,.72,1,1); glow=(.12,.95,1,1)
  # Lower-right silhouette keeps the center of the screen clear for aiming.
  part("blaster-grip",(.43,.58,-.52),(.105,.22,.24),dark)
  part("blaster-body",(.39,.82,-.36),(.17,.48,.15),metal)
  part("blaster-barrel",(.39,1.22,-.32),(.075,.32,.075),dark)
  part("blaster-top-rail",(.39,.88,-.19),(.075,.4,.035),cyan)
  part("blaster-side-panel",(.565,.82,-.36),(.025,.25,.085),cyan)
  part("blaster-muzzle",(.39,1.43,-.32),(.095,.045,.095),glow)
  part("blaster-sight",(.39,.58,-.18),(.045,.08,.04),glow)
  self.muzzle_flash=part("blaster-muzzle-flash",(.39,1.52,-.32),(.14,.08,.14),(.2,.9,1,.85))
  self.muzzle_flash.hide()
  self.muzzle_flash_until=0.0
  self.weapon_team_color=(.12,.35,1,1) if self.human.team_id==0 else (1,.12,.18,1)
  self.weapon.setColorScale(*self.weapon_team_color)
  self.weapon_red_until=0.0


 def _spawn_laser_effect(self,start,end,color):
  """Draw a short-lived team-colored laser beam and illuminated impact."""
  segments=LineSegs("laser-beam")
  segments.setThickness(4.5)
  segments.setColor(*color)
  segments.moveTo(start)
  segments.drawTo(end)
  beam=self.render.attachNewNode(segments.create())
  beam.setLightOff(1)

  impact=self.loader.loadModel("models/misc/rgbCube")
  impact.reparentTo(self.render)
  impact.setPos(end)
  impact.setScale(.13,.13,.13)
  impact.setColor(*color)
  impact.setLightOff(1)

  lamp=PointLight("laser-impact-light")
  lamp.setColor(Vec4(*color))
  lamp.setAttenuation(Vec3(1,.12,.025))
  light_np=self.render.attachNewNode(lamp)
  light_np.setPos(end)
  self.render.setLight(light_np)

  def cleanup(task):
   self.render.clearLight(light_np)
   light_np.removeNode()
   beam.removeNode()
   impact.removeNode()
   return task.done

  self.taskMgr.doMethodLater(.13,cleanup,"laser-effect-cleanup")

 def _spawn_impact_sparks(self,position,color,count=9):
  """Create a short burst of team-colored particles at an impact point."""
  particles=[]
  for _ in range(count):
   spark=self.loader.loadModel("models/misc/rgbCube")
   spark.reparentTo(self.render)
   spark.setPos(position)
   spark.setScale(random.uniform(.025,.055))
   spark.setColor(*color)
   spark.setLightOff(1)
   velocity=Vec3(random.uniform(-1.9,1.9),random.uniform(-1.9,1.9),random.uniform(.25,2.4))
   particles.append([spark,velocity])

  state={"age":0.0}
  def animate(task):
   dt=min(globalClock.getDt(),.05)
   state["age"]+=dt
   for spark,velocity in particles:
    if not spark.isEmpty():
     velocity.z-=5.5*dt
     spark.setPos(spark.getPos()+velocity*dt)
     spark.setScale(max(.005,.045*(1.0-state["age"]/.28)))
   if state["age"]>=.28:
    for spark,_ in particles:
     spark.removeNode()
    return task.done
   return task.cont

  self.taskMgr.add(animate,f"laser-sparks-{id(particles)}")

 def _match(self):
  self.teams={0:Team(0,"BLUE"),1:Team(1,"RED")}
  self.match=Match(int(self.gc["match_duration_seconds"]),teams=self.teams)
  hp=int(self.gc["health"])
  self.human=Player("human","You",0,hp,hp); self.match.add_player(self.human)
  self.bots=[]
  count=min(int(self.gc["bots"]),int(self.gc["max_players"])-1)
  for i in range(count):
   team=1 if i%2==0 else 0
   bot=Player(f"bot-{i}",f"Bot {i+1}",team,hp,hp); self.match.add_player(bot)
   x=random.uniform(-23,23); y=random.uniform(-8,23)
   color=(1,.16,.2,1) if team else (.15,.48,1,1)
   visual,parts=self._build_bot_character(bot.player_id,(x,y,0),color)
   cnode=CollisionNode(bot.player_id); cnode.setIntoCollideMask(BitMask32.bit(1))
   cnode.setFromCollideMask(BitMask32.allOff()); cnode.addSolid(CollisionSphere(0,0,1,.8))
   visual.attachNewNode(cnode)
   self.bots.append({"player":bot,"brain":BotBrain(self.gc["bot_difficulty"]),
                     "node":visual,"parts":parts,"origin":Vec3(x,y,0),"fire":random.uniform(.5,2.0),
                     "flash_until":0.0})

 def _build_bot_character(self,name,pos,color):
  """Build a simple articulated low-poly team character from visible 3D parts."""
  root=self.render.attachNewNode(name)
  root.setPos(*pos)
  def part(label,at,scale,tint):
   model=self.loader.loadModel("models/misc/rgbCube")
   model.reparentTo(root); model.setName(label); model.setPos(*at); model.setScale(*scale); model.setColor(*tint)
   return model
  armor=(.12,.16,.23,1); dark=(.035,.05,.08,1)
  torso=part("armor-torso",(0,0,1.05),(.58,.34,.72),color)
  chest=part("chest-plate",(0,.19,1.12),(.38,.07,.35),(.72,.82,.92,1))
  head=part("helmet",(0,0,1.62),(.38,.34,.38),armor)
  visor=part("team-visor",(0,.18,1.65),(.29,.045,.12),color)
  left_arm=part("left-arm",(-.39,.02,1.12),(.19,.25,.58),armor)
  right_arm=part("right-arm",(.39,.12,1.12),(.19,.25,.58),armor)
  left_leg=part("left-leg",(-.18,0,.43),(.22,.3,.62),dark)
  right_leg=part("right-leg",(.18,0,.43),(.22,.3,.62),dark)
  blaster=part("team-blaster",(.42,.34,1.02),(.13,.48,.13),color)
  return root,{"left_leg":left_leg,"right_leg":right_leg,"left_arm":left_arm,"right_arm":right_arm}

 def _hud(self):
  self.top=OnscreenText(text="CONTROLS: W/A/S/D Move  |  SHIFT Sprint  |  Mouse Look  |  LEFT CLICK Shoot  |  ESC Release/Capture Mouse  |  Q Quit",
   pos=(0,.94),scale=.032,fg=(.78,.9,1,1),shadow=(0,0,0,.8),mayChange=True)
  self.score=OnscreenText(text="",pos=(-1.28,.82),scale=.05,fg=(1,1,1,1),align=0,mayChange=True)
  self.leaderboard=OnscreenText(text="",pos=(1.28,.82),scale=.038,fg=(.85,.95,1,1),align=2,mayChange=True)
  self.status=OnscreenText(text="READY",pos=(0,-.92),scale=.05,fg=(1,.82,.3,1),mayChange=True)
  self.results_overlay=None
  self.crosshair=OnscreenText(text="+",pos=(0,0),scale=.055,fg=(.35,1,1,1),shadow=(0,0,0,.8),mayChange=True)
  self.help=OnscreenText(text="P: PAUSE  |  WASD: MOVE  |  SHIFT: SPRINT  |  MOUSE: LOOK  |  LEFT CLICK: FIRE  |  ESC: MOUSE",pos=(0,-.98),scale=.027,fg=(.65,.78,.9,1),mayChange=True)

 def _input(self):
  for key in ("w","a","s","d","shift"):
   self.accept(key,self._key,[key,True]); self.accept(key+"-up",self._key,[key,False])
  self.accept("mouse1",self.shoot); self.accept("escape",self.toggle_mouse); self.accept("q",self.userExit); self.accept("p",self.toggle_pause)

 def _raycast(self):
  self.traverser=CollisionTraverser("laser-traverser"); self.queue=CollisionHandlerQueue()
  node=CollisionNode("laser-ray"); node.setFromCollideMask(BitMask32.bit(1)); node.setIntoCollideMask(BitMask32.allOff())
  self.ray=CollisionRay(); node.addSolid(self.ray); self.ray_np=self.camera.attachNewNode(node)
  self.traverser.addCollider(self.ray_np,self.queue)

 def _key(self,key,value): self.keys[key]=value

 def capture_mouse(self):
  props=WindowProperties(); props.setCursorHidden(True); props.setMouseMode(WindowProperties.M_absolute)
  self.win.requestProperties(props); self.mouse_captured=True

 def release_mouse(self):
  props=WindowProperties(); props.setCursorHidden(False); props.setMouseMode(WindowProperties.M_absolute)
  self.win.requestProperties(props); self.mouse_captured=False

 def toggle_mouse(self):
  self.release_mouse() if self.mouse_captured else self.capture_mouse()

 def toggle_pause(self):
  self.paused=not self.paused
  if self.paused:
   self.release_mouse()
   self.status.setText("PAUSED - press P to resume")
  else:
   self.capture_mouse()
   self.status.setText("READY")

 def _look(self):
  if not self.mouse_captured or not self.mouseWatcherNode.hasMouse(): return
  pointer=self.win.getPointer(0); cx=self.win.getXSize()//2; cy=self.win.getYSize()//2
  dx=pointer.getX()-cx; dy=pointer.getY()-cy
  if dx or dy:
   sensitivity=float(self.pc["mouse_sensitivity"])
   self.player_node.setH(self.player_node.getH()-dx*sensitivity)
   self.pitch=max(-85,min(85,self.pitch-dy*sensitivity)); self.camera.setP(self.pitch)
   self.win.movePointer(0,cx,cy)

 def shoot(self):
  now=self.elapsed
  if self.match.finished: return
  if not self.human.can_shoot(now) or now-self.last_shot<float(self.pc["fire_cooldown_seconds"]): return
  self.last_shot=now
  self.muzzle_flash.show(); self.muzzle_flash_until=now+.07
  self.human.shots_fired+=1
  scored=False
  self.ray.setFromLens(self.camNode,0,0)
  origin=self.camera.getPos(self.render)
  direction=self.camera.getQuat(self.render).xform(Vec3(0,1,0))
  beam_end=origin+direction*45
  blocker=self._ray_obstacle_distance(origin,direction,45)
  if blocker is not None:
   beam_end=origin+direction*blocker
  self.traverser.traverse(self.render)
  target_data=None
  if self.queue.getNumEntries():
   self.queue.sortEntries()
   for index in range(self.queue.getNumEntries()):
    entry=self.queue.getEntry(index)
    target_id=entry.getIntoNode().getName()
    candidate=next((b for b in self.bots if b["player"].player_id==target_id),None)
    if candidate is None:
     continue
    hit_point=entry.getSurfacePoint(self.render)
    target_distance=(hit_point-origin).length()
    blocker_distance=self._ray_obstacle_distance(origin,direction,target_distance)
    if blocker_distance is not None and blocker_distance<target_distance-.05:
     continue
    target_data=candidate
    beam_end=hit_point
    break
  laser_color=(.12,.48,1,1) if self.human.team_id==0 else (1,.12,.2,1)
  self._spawn_laser_effect(origin,beam_end,laser_color)
  if target_data is not None or blocker is not None:
   self._spawn_impact_sparks(beam_end,laser_color)
  if target_data is not None:
   target=target_data["player"]
   if target.team_id==self.human.team_id and not self.gc["friendly_fire_enabled"]:
    # Friendly fire is disabled: penalize the shooter once, without damaging the teammate.
    penalty=abs(int(self.gc["friendly_fire_penalty"]))
    self.human.shots_missed+=1
    self.human.score-=penalty
    self.teams[self.human.team_id].add_score(-penalty)
    scored=True
   elif target.eliminated or target.is_protected(now):
    # The opponent was visibly hit but is temporarily invulnerable; do not call it a miss.
    scored=True
   else:
    scored=self.resolve_hit(self.human,target)
  if not scored:
   # Only genuine misses and shots stopped by arena cover receive the miss penalty.
   self.human.shots_missed+=1
   penalty=abs(int(self.gc["friendly_fire_penalty"]))
   self.human.score-=penalty
   self.teams[self.human.team_id].add_score(-penalty)
  self.status.setText("LASER FIRED")

 def resolve_hit(self,shooter,target):
  if not target.apply_hit(self.elapsed,1,float(self.gc["protection_seconds"])): return False
  # Give the local player immediate visual feedback while hit protection is active.
  if target is self.human:
   self.weapon.setColorScale(0,0,0,1)
   self.weapon_red_until=self.elapsed+float(self.gc["protection_seconds"])
  award_hit(shooter,target,self.teams,int(self.gc["enemy_hit_points"]),int(self.gc["friendly_fire_penalty"]))
  for bot_data in self.bots:
   if bot_data["player"] is target:
    bot_data["node"].setColorScale(2.2,2.2,2.2,1)
    bot_data["flash_until"]=self.elapsed+.16
    break
  if target.eliminated:
   if shooter.team_id!=target.team_id: shooter.kills+=1
   for bot in self.bots:
    if bot["player"] is target: bot["node"].hide()
  return True

 def _move(self,dt):
  # Hit protection must never freeze movement; only elimination does.
  if not self.human.can_move(): return
  speed=float(self.pc["move_speed"])*(1.4 if self.keys["shift"] else 1)
  # Build movement from the player's facing direction so mouse-look
  # changes both the view and the WASD travel direction.
  quat=self.player_node.getQuat(self.render)
  forward=quat.xform(Vec3(0,1,0))
  right=quat.xform(Vec3(1,0,0))
  move=Vec3(0,0,0)
  if self.keys["w"]: move+=forward
  if self.keys["s"]: move-=forward
  if self.keys["d"]: move+=right
  if self.keys["a"]: move-=right
  move.z=0
  if move.lengthSquared():
   move.normalize()
   p=self.player_node.getPos()
   step=move*speed*dt
   limit=float(self.ac["size"])/2-1.2
   nx=max(-limit,min(limit,p.x+step.x))
   ny=max(-limit,min(limit,p.y+step.y))
   if not self._blocked(nx,p.y): self.player_node.setX(nx)
   if not self._blocked(self.player_node.getX(),ny): self.player_node.setY(ny)

 def _blocked(self,x,y):
  radius=self.player_radius
  return any(abs(x-cx)<hx+radius and abs(y-cy)<hy+radius
             for cx,cy,hx,hy in self.solid_boxes)

 def _ray_obstacle_distance(self,origin,direction,max_distance):
  """Return distance to the first arena cover hit by a ray, or None."""
  nearest=None
  for cx,cy,hx,hy in self.solid_boxes:
   t_min=0.0; t_max=max_distance
   valid=True
   for start,delta,low,high in ((origin.x,direction.x,cx-hx,cx+hx),
                                (origin.y,direction.y,cy-hy,cy+hy)):
    if abs(delta)<1e-8:
     if start<low or start>high: valid=False; break
    else:
     t1=(low-start)/delta; t2=(high-start)/delta
     t_min=max(t_min,min(t1,t2)); t_max=min(t_max,max(t1,t2))
     if t_min>t_max: valid=False; break
   if valid and 0<=t_min<=max_distance:
    z=origin.z+direction.z*t_min
    if 0.0<=z<=3.3 and (nearest is None or t_min<nearest):
     nearest=t_min
  return nearest

 def _has_line_of_sight(self,start,end):
  delta=end-start
  distance=delta.length()
  if distance<1e-5: return True
  direction=delta/distance
  blocker=self._ray_obstacle_distance(start,direction,distance)
  return blocker is None or blocker>=distance-.35

 def _bots_update(self,dt):
  # Every bot selects the nearest living opponent; teammates never attack the player.
  living=[(self.human,self.player_node)]
  living.extend((b["player"],b["node"]) for b in self.bots if not b["player"].eliminated)
  for data in self.bots:
   bot=data["player"]
   if bot.eliminated: continue
   pos=data["node"].getPos()
   opponents=[(p,node) for p,node in living if p.team_id!=bot.team_id and not p.eliminated]
   if not opponents: continue
   target,target_node=min(opponents,key=lambda item:(item[1].getPos()-pos).lengthSquared())
   target_pos=target_node.getPos()
   aim_start=pos+Vec3(0,0,1.0)
   aim_end=target_pos+Vec3(0,0,1.0)
   distance=(aim_end-aim_start).length()
   visible=self._has_line_of_sight(aim_start,aim_end)
   if data["brain"].should_fire(dt,visible and distance<32):
    laser_color=(.12,.48,1,1) if bot.team_id==0 else (1,.12,.2,1)
    self._spawn_laser_effect(aim_start,aim_end,laser_color)
    self._spawn_impact_sparks(aim_end,laser_color,7)
    self.resolve_hit(bot,target)
   dx=target_pos.x-pos.x; dy=target_pos.y-pos.y
   phase=self.elapsed*.9+int(bot.player_id.split("-")[-1])*1.7
   vx,vy=data["brain"].movement_vector(dx,dy,phase)
   if distance>11:
    step=data["brain"].tuning["speed"]*4.0*dt
    dx_move=vx*step; dy_move=vy*step
   elif distance<7:
    dx_move=-vx*2.0*dt; dy_move=-vy*2.0*dt
   else:
    dx_move=0.0; dy_move=0.0
   # Bots use the same arena collision volumes as the local player.
   limit=float(self.ac["size"])/2-1.2
   nx=max(-limit,min(limit,pos.x+dx_move))
   ny=max(-limit,min(limit,pos.y+dy_move))
   moved=False
   if not self._blocked(nx,pos.y): data["node"].setX(nx); moved=moved or abs(dx_move)>1e-5
   if not self._blocked(data["node"].getX(),ny): data["node"].setY(ny); moved=moved or abs(dy_move)>1e-5
   # Face the target and swing arms/legs while moving.
   data["node"].lookAt(target_node)
   swing=math.sin(self.elapsed*10.0)*.48 if moved else 0.0
   data["parts"]["left_leg"].setP(swing)
   data["parts"]["right_leg"].setP(-swing)
   data["parts"]["left_arm"].setP(-swing*.65)
   data["parts"]["right_arm"].setP(swing*.65)

 def update_game(self,task):
  # Poll keyboard state every frame so held keys cannot get stuck or missed.
  if self.mouseWatcherNode.hasMouse():
   for key in ("w","a","s","d"):
    self.keys[key]=self.mouseWatcherNode.isButtonDown(KeyboardButton.asciiKey(key.encode("ascii")))
   self.keys["shift"]=self.mouseWatcherNode.isButtonDown(KeyboardButton.shift())
  dt=min(globalClock.getDt(),.05)
  if self.paused: return task.cont
  self.elapsed+=dt
  if self.elapsed>=self.muzzle_flash_until: self.muzzle_flash.hide()
  for bot_data in self.bots:
   if bot_data["flash_until"] and self.elapsed>=bot_data["flash_until"]:
    bot_data["node"].clearColorScale()
    bot_data["flash_until"]=0.0
  if getattr(self,"weapon_red_until",0.0) and self.elapsed>=self.weapon_red_until:
   self.weapon.setColorScale(*self.weapon_team_color)
   self.weapon_red_until=0.0
  self.match.update(dt)
  if not self.match.finished:
   self._look(); self._move(dt); self._bots_update(dt)
  left=max(0,int(self.match.duration_seconds-self.match.elapsed_seconds)) if self.match.duration_seconds else 0
  self.score.setText(f"BLUE {self.teams[0].score}     RED {self.teams[1].score}\nHEALTH {self.human.health}/{self.human.max_health}\nSHOTS {self.human.shots_fired}  HITS {self.human.shots_hit}  ACC {self.human.accuracy:.0f}%")
  ranked=sorted(self.match.players.values(),key=lambda player:(player.score,player.shots_hit,-player.deaths),reverse=True)[:5]
  self.leaderboard.setText("PLAYER RANK\n"+"\n".join(f"{i+1}. {player.name}  {player.score:+d}" for i,player in enumerate(ranked)))
  if self.match.duration_seconds: self.status.setText(f"TIME {left//60:02d}:{left%60:02d}")
  if self.human.is_protected(self.elapsed): self.status.setText(f"PROTECTED {self.human.protected_until-self.elapsed:.1f}s")
  if self.human.eliminated: self.status.setText("ELIMINATED - waiting for match end")
  if self.match.finished:
   winner=self.match.winner(); self.status.setText(f"MATCH OVER - {winner.name if winner else 'DRAW'}")
   if self.results_overlay is None:
    ranked=sorted(self.match.players.values(),key=lambda player:(player.score,player.kills,player.shots_hit,-player.deaths),reverse=True)
    lines=['LASERTAG 3D - MATCH MVP',f'WINNER: {winner.name if winner else "DRAW"}',f'BLUE TEAM: {self.teams[0].score}     RED TEAM: {self.teams[1].score}','','PLAYER  KILLS  DEATHS  HITS  SHOTS  ACCURACY  SCORE']
    lines.extend(f'{i+1}. {p.name}  {p.kills}  {p.deaths}  {p.shots_hit}  {p.shots_fired}  {p.accuracy:.0f}%  {p.score:+d}' for i,p in enumerate(ranked))
    self.results_overlay=OnscreenText(text='\n'.join(lines),pos=(-1.22,.72),scale=.038,fg=(.9,.97,1,1),align=0,mayChange=False,bg=(.015,.025,.06,.96),shadow=(0,0,0,1),wordwrap=48)
    for bot_data in self.bots: bot_data['node'].hide()
  return task.cont
