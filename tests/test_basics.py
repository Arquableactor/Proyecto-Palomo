"""Tests básicos de la lógica pura de la v0.1.

Cubren los módulos que NO dependen de PySide6, de modo que se pueden
ejecutar sin entorno gráfico:

    python -m unittest discover -s tests

(o `pytest` si lo tienes instalado).
"""

import random
import unittest

from src.palomo.core.config import DEFAULT_CONFIG
from src.palomo.core.state_machine import StateMachine
from src.palomo.movement.movement_config import MovementConfig
from src.palomo.movement.movement_controller import MovementController
from src.palomo.movement.movement_state import MovementState
from src.palomo.movement.perch_zones import PerchZoneSelector
from src.palomo.movement.screen_bounds import ScreenBoundsHelper
from src.palomo.movement.target_selector import TargetPointSelector
from src.palomo.pet.movement import (
    distance,
    ease_towards,
    follow_stop_point,
    get_direction,
    has_arrived,
    step_towards,
)
from src.palomo.pet.palomo_pet import PalomoPet
from src.palomo.pet.states import PalomoState


class TestMovement(unittest.TestCase):
    def test_get_direction(self):
        self.assertEqual(get_direction(10, 0), "right")
        self.assertEqual(get_direction(-10, 0), "left")
        self.assertEqual(get_direction(0, 10), "down")
        self.assertEqual(get_direction(0, -10), "up")

    def test_step_towards_does_not_overshoot(self):
        # Con un paso mayor que la distancia, llega justo al destino.
        self.assertEqual(step_towards((0, 0), (3, 4), speed=100), (3, 4))

    def test_step_towards_partial(self):
        # Avanza exactamente `speed` px sobre una distancia de 10.
        x, y = step_towards((0, 0), (10, 0), speed=4)
        self.assertAlmostEqual(x, 4.0)
        self.assertAlmostEqual(y, 0.0)

    def test_has_arrived(self):
        self.assertTrue(has_arrived((0, 0), (0, 0)))
        self.assertFalse(has_arrived((0, 0), (100, 0)))


class TestFollowSmoothing(unittest.TestCase):
    def test_ease_decelerates(self):
        # Cada paso debe ser menor que el anterior (frenado suave).
        p0 = (0.0, 0.0)
        p1 = ease_towards(p0, (100, 0), 0.2)
        p2 = ease_towards(p1, (100, 0), 0.2)
        self.assertGreater(p1[0] - p0[0], p2[0] - p1[0])
        self.assertGreater(p2[0] - p1[0], 0)

    def test_stop_point_keeps_margin(self):
        # El punto de parada queda exactamente a `margin` px del cursor.
        sp = follow_stop_point(cursor=(100, 100), follower=(200, 100), margin=15)
        self.assertAlmostEqual(distance(100, 100, sp[0], sp[1]), 15.0)

    def test_inside_margin_rests(self):
        # Dentro del margen no hay punto de parada (Palomo descansa).
        self.assertIsNone(follow_stop_point((100, 100), (105, 100), margin=15))

    def test_steady_state_matches_cursor_speed(self):
        # Con el cursor a velocidad constante, Palomo acaba a esa velocidad.
        from src.palomo.pet.palomo_pet import PalomoPet

        pet = PalomoPet(x=0, y=0, pet_size=32, movement_speed=6)
        cx, vel = 200.0, 8.0
        xs = []
        for _ in range(400):
            cx += vel
            pet.follow_cursor((cx, 0), margin=15, smoothing=0.2)
            xs.append(pet.x)
        self.assertAlmostEqual(xs[-1] - xs[-2], vel, delta=0.5)


class TestStateMachine(unittest.TestCase):
    def test_starts_disabled(self):
        sm = StateMachine()
        self.assertEqual(sm.state, PalomoState.DISABLED)

    def test_valid_transition(self):
        sm = StateMachine()
        self.assertTrue(sm.transition(PalomoState.IDLE))
        self.assertEqual(sm.state, PalomoState.IDLE)

    def test_invalid_transition_blocked(self):
        sm = StateMachine()
        # No se puede ir directo de DISABLED a PERCHED.
        self.assertFalse(sm.transition(PalomoState.PERCHED))
        self.assertEqual(sm.state, PalomoState.DISABLED)


class TestPerchZones(unittest.TestCase):
    def _selector(self):
        bounds = ScreenBoundsHelper(1920, 1080, pet_size=64, margin=20)
        return PerchZoneSelector(bounds, random.Random(0)), bounds

    def test_zones_within_safe_area(self):
        selector, bounds = self._selector()
        zones = selector.zones()
        self.assertGreaterEqual(len(zones), 8)
        for x, y in zones:
            self.assertTrue(bounds.is_within(x, y), (x, y))

    def test_next_zone_avoids_repeating(self):
        selector, _ = self._selector()
        first = selector.next_zone()
        second = selector.next_zone()
        self.assertNotEqual(first, second)


class TestMovementController(unittest.TestCase):
    def _make(self, **cfg_overrides):
        bounds = ScreenBoundsHelper(800, 600, pet_size=32, margin=20)
        rng = random.Random(0)
        cfg = MovementConfig(**cfg_overrides)
        pet = PalomoPet(x=400, y=300, pet_size=32)
        ctrl = MovementController(
            pet,
            bounds,
            TargetPointSelector(bounds, cfg.min_target_distance, rng),
            PerchZoneSelector(bounds, rng),
            cfg,
            rng,
        )
        return ctrl, pet, bounds

    def _run_until(self, ctrl, target, max_ticks, dt=0.05, cursor=None):
        """Avanza el controlador hasta alcanzar ``target`` o agotar ticks."""
        for _ in range(max_ticks):
            ctrl.update(dt, cursor)
            if ctrl.state == target:
                return True
        return False

    def test_wander_is_not_infinite(self):
        ctrl, _, _ = self._make(
            wander_seconds_min=1.0, wander_seconds_max=1.0, speed_min=5, speed_max=5
        )
        ctrl.request(MovementState.WANDER)
        self.assertEqual(ctrl.state, MovementState.WANDER)
        for _ in range(20):  # 2 s
            ctrl.update(0.1)
        self.assertEqual(ctrl.state, MovementState.IDLE)

    def test_follow_has_priority(self):
        ctrl, _, _ = self._make()
        ctrl.set_follow(True)
        for _ in range(50):
            ctrl.update(0.1, cursor=(100, 100))
        self.assertEqual(ctrl.state, MovementState.FOLLOW_CURSOR)
        self.assertTrue(ctrl.follow_enabled)

    def test_stays_within_bounds(self):
        ctrl, pet, bounds = self._make(speed_min=50, speed_max=50)
        ctrl.request(MovementState.WANDER)
        for _ in range(300):
            ctrl.update(0.05)
            self.assertTrue(bounds.is_within(pet.x, pet.y), (pet.x, pet.y))

    def test_menu_open_pauses_autonomous(self):
        ctrl, _, _ = self._make(idle_seconds_min=0.01, idle_seconds_max=0.01)
        ctrl.menu_open = True
        for _ in range(50):  # aunque venza el idle, no debe arrancar wander/perch
            ctrl.update(0.1)
        self.assertEqual(ctrl.state, MovementState.IDLE)

    def test_perch_lands_then_idles(self):
        # Perch no es infinito: aterriza y acaba volviendo a Idle.
        ctrl, _, _ = self._make(
            perch_seconds_min=0.5, perch_seconds_max=0.5, speed_min=80, speed_max=80
        )
        ctrl.request(MovementState.PERCH)
        self.assertTrue(self._run_until(ctrl, MovementState.IDLE, max_ticks=200))

    def test_scared_returns_to_idle_within_bounds(self):
        # Scared huye y regresa: termina en Idle y dentro de la pantalla.
        ctrl, pet, bounds = self._make(scared_speed=60)
        ctrl.scare()
        self.assertEqual(ctrl.state, MovementState.SCARED)
        self.assertTrue(self._run_until(ctrl, MovementState.IDLE, max_ticks=500))
        self.assertTrue(bounds.is_within(pet.x, pet.y))


class TestSecurityDefaults(unittest.TestCase):
    """Las opciones de seguridad deben venir desactivadas por defecto."""

    def test_clicks_disabled_by_default(self):
        self.assertFalse(DEFAULT_CONFIG["palomo"]["allow_mouse_clicks"])

    def test_disabled_by_default(self):
        self.assertFalse(DEFAULT_CONFIG["palomo"]["start_enabled"])

    def test_click_through_enabled(self):
        self.assertTrue(DEFAULT_CONFIG["ui"]["click_through"])


if __name__ == "__main__":
    unittest.main()
