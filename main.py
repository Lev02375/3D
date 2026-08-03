"""
Neon Shooter 3D
A simple first-person shooter built with Ursina Engine.
"""

from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import random


class Target(Entity):
    """Floating target that can be destroyed."""
    def __init__(self, position=(0, 0, 0)):
        super().__init__(
            model='cube',
            position=position,
            scale=1.5,
            color=color.rgb(255, 0, 200),
            collider='box',
            double_sided=True
        )
        self.health = 1
        self.animate_y(position[1] + 0.5, duration=1, loop=True, curve=curve.sin)
        self.animate_rotation_y(360, duration=4, loop=True)
    
    def on_hit(self):
        """Called when target is shot."""
        self.health -= 1
        if self.health <= 0:
            self.color = color.white
            self.scale *= 1.3
            destroy(self, delay=0.1)
            return True
        return False


class Game(Ursina):
    """Main game class."""
    
    def __init__(self):
        super().__init__()
        
        window.title = 'Neon Shooter 3D'
        window.borderless = False
        window.exit_button.visible = False
        window.fps_counter.enabled = True
        
        self.neon_blue = color.rgb(0, 200, 255)
        self.neon_pink = color.rgb(255, 0, 200)
        self.neon_green = color.rgb(0, 255, 100)
        
        self.score = 0
        self.score_text = Text(
            text='Score: 0',
            position=(-0.85, 0.45),
            scale=2,
            color=self.neon_green
        )
        
        self._setup_level()
        self._setup_player()
        self._setup_ui()
        self._spawn_targets(8)
        
        self.can_shoot = True
        self.reload_time = 0.25
    
    def _setup_level(self):
        Entity(
            model='plane',
            scale=(100, 1, 100),
            color=color.dark_gray,
            texture='white_cube',
            texture_scale=(50, 50),
            collider='box'
        )
        
        wall_data = [
            {'pos': (0, 2, -50), 'scale': (100, 4, 2)},
            {'pos': (0, 2, 50), 'scale': (100, 4, 2)},
            {'pos': (-50, 2, 0), 'scale': (2, 4, 100)},
            {'pos': (50, 2, 0), 'scale': (2, 4, 100)},
        ]
        for w in wall_data:
            Entity(
                model='cube',
                position=w['pos'],
                scale=w['scale'],
                color=color.gray,
                collider='box',
                texture='white_cube'
            )
        
        for _ in range(12):
            x = random.uniform(-40, 40)
            z = random.uniform(-40, 40)
            if abs(x) > 5 or abs(z) > 5:
                Entity(
                    model='cube',
                    position=(x, 1, z),
                    scale=(random.uniform(2, 5), 2, random.uniform(2, 5)),
                    color=color.random_color(),
                    collider='box'
                )
    
    def _setup_player(self):
        self.player = FirstPersonController(
            position=(0, 2, 0),
            speed=10,
            mouse_sensitivity=Vec2(80, 80)
        )
        
        self.gun = Entity(
            parent=camera,
            model='cube',
            position=(0.5, -0.25, 1.2),
            scale=(0.15, 0.15, 0.7),
            color=self.neon_blue,
            rotation=(0, 90, 0)
        )
        
        self.muzzle = Entity(
            parent=self.gun,
            model='sphere',
            position=(0, 0, 0.5),
            scale=0.2,
            color=color.yellow,
            enabled=False
        )
    
    def _setup_ui(self):
        Entity(
            parent=camera.ui,
            model='circle',
            color=color.red,
            scale=0.015
        )
        
        Text(
            text='WASD - Move | Mouse - Look | LMB - Shoot | ESC - Exit',
            position=(0, -0.45),
            origin=(0, 0),
            scale=1.2
        )
    
    def _spawn_targets(self, count):
        self.targets = []
        for _ in range(count):
            self._spawn_single_target()
    
    def _spawn_single_target(self):
        x = random.uniform(-45, 45)
        z = random.uniform(-45, 45)
        y = random.uniform(1.5, 4)
        target = Target(position=(x, y, z))
        self.targets.append(target)
    
    def shoot(self):
        if not self.can_shoot:
            return
        
        self.can_shoot = False
        
        self.muzzle.enabled = True
        invoke(setattr, self.muzzle, 'enabled', False, delay=0.05)
        
        self.gun.position_z -= 0.2
        self.gun.animate_position(
            (0.5, -0.25, 1.2),
            duration=0.15,
            curve=curve.out_back
        )
        
        hit_info = raycast(
            camera.world_position,
            camera.forward,
            distance=100,
            ignore=[self.player, self.gun]
        )
        
        if hit_info.hit and hasattr(hit_info.entity, 'on_hit'):
            destroyed = hit_info.entity.on_hit()
            if destroyed:
                self.score += 10
                self.score_text.text = f'Score: {self.score}'
                if hit_info.entity in self.targets:
                    self.targets.remove(hit_info.entity)
                invoke(self._spawn_single_target, delay=0.5)
        
        invoke(self._enable_shoot, delay=self.reload_time)
    
    def _enable_shoot(self):
        self.can_shoot = True
    
    def input(self, key):
        if key == 'left mouse down':
            self.shoot()
        elif key == 'escape':
            application.quit()
    
    def update(self):
        if len(self.targets) < 3:
            self._spawn_single_target()


if __name__ == '__main__':
    game = Game()
    game.run()
      
