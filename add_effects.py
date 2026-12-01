
from pathlib import Path

path = Path("src/lasertag/app.py")
s = path.read_text(encoding="utf-8")

if "from panda3d.core import LineSegs" not in s:
    s = s.replace(
        "CollisionSphere,BitMask32,KeyboardButton",
        "CollisionSphere,BitMask32,KeyboardButton,LineSegs"
    )

helper = '''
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

'''

if "def _spawn_laser_effect" not in s:
    s = s.replace(" def _match(self):", helper + " def _match(self):", 1)

old = '''  self.ray.setFromLens(self.camNode,0,0)
  self.traverser.traverse(self.render)
  target_data=None
'''
new = '''  self.ray.setFromLens(self.camNode,0,0)
  origin=self.camera.getPos(self.render)
  direction=self.camera.getQuat(self.render).xform(Vec3(0,1,0))
  beam_end=origin+direction*45
  blocker=self._ray_obstacle_distance(origin,direction,45)
  if blocker is not None:
   beam_end=origin+direction*blocker
  self.traverser.traverse(self.render)
  target_data=None
'''
if old not in s:
    raise SystemExit("خطای ساختار شلیک؛ فایل تغییر نکرد.")

s = s.replace(old,new,1)

s = s.replace(
'''   origin=self.camera.getPos(self.render)
   direction=self.camera.getQuat(self.render).xform(Vec3(0,1,0))
''','',
1
)

s = s.replace(
'''    target_data=candidate
    break
  if target_data is not None:
''',
'''    target_data=candidate
    beam_end=hit_point
    break
  self._spawn_laser_effect(
   origin,beam_end,
   (.12,.48,1,1) if self.human.team_id==0 else (1,.12,.2,1)
  )
  if target_data is not None:
''',1
)

s = s.replace(
'''   if data["brain"].should_fire(dt,visible and distance<32):
    self.resolve_hit(bot,target)
''',
'''   if data["brain"].should_fire(dt,visible and distance<32):
    laser_color=(.12,.48,1,1) if bot.team_id==0 else (1,.12,.2,1)
    self._spawn_laser_effect(aim_start,aim_end,laser_color)
    self.resolve_hit(bot,target)
''',1
)

path.write_text(s,encoding="utf-8")
print("افکت‌های لیزر و نور برخورد اضافه شدند.")
