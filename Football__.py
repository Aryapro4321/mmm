# ba_meta require api 9

from __future__ import annotations

import os

import bascenev1 as bs
from bascenev1lib.gameutils import SharedObjects
from bascenev1lib.maps import HockeyStadium


class Player(bs.Player['Team']):
    pass


class Team(bs.Team[Player]):
    pass


class GreenHockeyStadium(HockeyStadium):
    name = 'Green Hockey'

    @classmethod
    def on_preload(cls):
        data = super().on_preload()

        ground_material = bs.Material()

        ground_material.add_actions(
            actions=(
                'modify_part_collision',
                'friction',
                1.0,
            )
        )

        data['ice_material'] = ground_material

        return data

    def __init__(self) -> None:
        super().__init__()

        try:
            self.floor.color = (
                0.55,
                1.0,
                0.55,
            )
        except Exception:
            pass


bs.register_map(GreenHockeyStadium)


# ba_meta export bascenev1.GameActivity
class MapInspectorGame(
    bs.TeamGameActivity[
        Player,
        Team,
    ]
):

    name = 'Map Inspector'
    description = 'Inspect Green Hockey map.'
    slow_motion = True
    available_settings = []

    @classmethod
    def supports_session_type(
        cls,
        sessiontype: type[bs.Session],
    ) -> bool:

        return issubclass(
            sessiontype,
            bs.DualTeamSession,
        )

    @classmethod
    def get_supported_maps(
        cls,
        sessiontype: type[bs.Session],
    ) -> list[str]:

        del sessiontype

        return ['Green Hockey']

    def on_begin(self) -> None:

        super().on_begin()

        self._scores = [0, 0]
        self._max_score = 5
        self._game_finished = False
        self._goal_detected_this_shot = False
        self._last_ball_position = None

        self._score_text = bs.newnode(
            'text',
            attrs={
                'text': 'TEAM 0  0   -   0  TEAM 1',
                'h_align': 'center',
                'v_align': 'center',
                'h_attach': 'center',
                'v_attach': 'top',
                'position': (0, -80),
                'scale': 1.2,
                'shadow': 1.0,
                'flatness': 1.0,
                'color': (1, 1, 1),
            },
        )

        self._creator_text = bs.newnode(
            'text',
            attrs={
                'text': (
                    'CreatorMap: Belingham\n'
                    'Id Tel: @darkofgang\n'
                    'Id rubika: @HaCkKeR'
                ),
                'h_align': 'left',
                'v_align': 'top',
                'h_attach': 'left',
                'v_attach': 'top',
                'position': (25, -100),
                'scale': 0.75,
                'shadow': 1.0,
                'flatness': 1.0,
                'color': (1, 1, 1),
            },
        )

        self._update_score_text()
        self._inspect_map()

        for player in self.players:
            self.spawn_player(player)

        self._create_ball()
        self._check_ball()

    def _update_score_text(self) -> None:

        try:

            if self._game_finished:

                if self._scores[0] >= self._max_score:
                    winner = 'TEAM 0 WINS!'
                else:
                    winner = 'TEAM 1 WINS!'

                self._score_text.text = (
                    'TEAM 0  '
                    + str(self._scores[0])
                    + '   -   '
                    + str(self._scores[1])
                    + '  TEAM 1\n'
                    + winner
                )

            else:

                self._score_text.text = (
                    'TEAM 0  '
                    + str(self._scores[0])
                    + '   -   '
                    + str(self._scores[1])
                    + '  TEAM 1'
                )

        except Exception:
            pass

    def _create_ball(self) -> None:

        if self._game_finished:
            return

        shared = SharedObjects.get()

        ball_material = bs.Material()

        ball_material.add_actions(
            conditions=(
                'they_have_material',
                shared.player_material,
            ),
            actions=(
                (
                    'modify_part_collision',
                    'collide',
                    True,
                ),
                (
                    'modify_part_collision',
                    'friction',
                    0.85,
                ),
            ),
        )

        self.ball = bs.newnode(
            'prop',
            attrs={
                'position': (
                    -0.0169,
                    1.10,
                    -0.0766,
                ),

                'body': 'sphere',
                'body_scale': 0.62,

                'mesh': bs.getmesh('bomb'),

                'color_texture': bs.gettexture(
                    'landMineLit'
                ),

                # توپ سبک
                'density': 1.0,

                'shadow_size': 0.45,
                'reflection': 'soft',
                'reflection_scale': [0.15],

                'materials': (
                    shared.object_material,
                    ball_material,
                ),
            },
        )

        try:
            self._last_ball_position = tuple(
                self.ball.position
            )
        except Exception:
            self._last_ball_position = None

    def _check_ball(self) -> None:

        bs.timer(
            0.01,
            self._check_ball,
        )

        if self._game_finished:
            return

        if self.ball is None:
            return

        try:

            if not self.ball.exists():
                return

            current_position = tuple(
                self.ball.position
            )

        except Exception:
            return

        try:

            boxes = self.map.defs.boxes

            goal1 = boxes.get('goal1')
            goal2 = boxes.get('goal2')

        except Exception:
            return

        previous_position = self._last_ball_position

        if previous_position is not None:

            if self._crossed_goal(
                previous_position,
                current_position,
                goal1,
                1,
            ):
                self._goal_scored(1)
                return

            if self._crossed_goal(
                previous_position,
                current_position,
                goal2,
                0,
            ):
                self._goal_scored(0)
                return

        self._last_ball_position = current_position

    def _crossed_goal(
        self,
        previous_position,
        current_position,
        box,
        direction: int,
    ) -> bool:

        if box is None:
            return False

        try:

            px, py, pz = previous_position
            cx, cy, cz = current_position

            center_x = float(box[0])
            center_y = float(box[1])
            center_z = float(box[2])

            depth = abs(float(box[6]))
            height = abs(float(box[7]))
            width = abs(float(box[8]))

        except Exception:
            return False

        min_y = center_y - height * 0.5
        max_y = center_y + height * 0.5

        min_z = center_z - width * 0.5
        max_z = center_z + width * 0.5

        y_margin = 0.20
        z_margin = 0.20

        min_y -= y_margin
        max_y += y_margin

        min_z -= z_margin
        max_z += z_margin

        if not (
            min_y <= cy <= max_y
            and min_z <= cz <= max_z
        ):
            return False

        if direction == 1:

            goal_plane = (
                center_x - depth * 0.5
            )

            crossed = (
                px < goal_plane
                and cx >= goal_plane
            )

        else:

            goal_plane = (
                center_x + depth * 0.5
            )

            crossed = (
                px > goal_plane
                and cx <= goal_plane
            )

        if not crossed:
            return False

        dx = cx - px

        if abs(dx) < 0.00001:
            return False

        t = (
            goal_plane - px
        ) / dx

        if t < 0.0 or t > 1.0:
            return False

        crossing_y = (
            py + (cy - py) * t
        )

        crossing_z = (
            pz + (cz - pz) * t
        )

        return (
            min_y <= crossing_y <= max_y
            and min_z <= crossing_z <= max_z
        )

    def _goal_fireworks(self) -> None:

        try:

            if self.ball is None:
                return

            position = tuple(
                self.ball.position
            )

            bs.emitfx(
                position=(
                    position[0],
                    position[1] + 0.15,
                    position[2],
                ),
                velocity=(
                    0.0,
                    3.0,
                    0.0,
                ),
                count=35,
                scale=0.8,
                spread=1.4,
                chunk_type='spark',
            )

            bs.emitfx(
                position=(
                    position[0],
                    position[1] + 0.35,
                    position[2],
                ),
                velocity=(
                    0.0,
                    1.8,
                    0.0,
                ),
                count=25,
                scale=0.7,
                spread=0.8,
                chunk_type='spark',
                emit_type='stickers',
            )

            def extra_sparks() -> None:

                try:

                    bs.emitfx(
                        position=(
                            position[0],
                            position[1] + 0.7,
                            position[2],
                        ),
                        velocity=(
                            0.0,
                            1.2,
                            0.0,
                        ),
                        count=20,
                        scale=0.6,
                        spread=1.5,
                        chunk_type='spark',
                    )

                except Exception:
                    pass

            bs.timer(
                0.08,
                extra_sparks,
            )

        except Exception:
            pass

    def _goal_scored(
        self,
        team_id: int,
    ) -> None:

        if self._game_finished:
            return

        if self._goal_detected_this_shot:
            return

        if team_id not in (0, 1):
            return

        self._goal_detected_this_shot = True
        self._scores[team_id] += 1

        self._goal_fireworks()
        self._update_score_text()
        self._save_score()

        if self._scores[team_id] >= self._max_score:

            self._game_finished = True

            self._update_score_text()
            self._finish_game()

            return

        self._replace_ball()

    def _finish_game(self) -> None:

        try:

            old_ball = self.ball
            self.ball = None

            if old_ball is not None:
                old_ball.delete()

        except Exception:
            pass

        self._save_score()

        bs.timer(
            1.0,
            self.end_game,
        )

    def _save_score(self) -> None:

        try:

            directory = os.path.dirname(
                os.path.abspath(__file__)
            )

            path = os.path.join(
                directory,
                'MapInspector_Score.txt',
            )

            winner = 'NONE'

            if self._scores[0] >= self._max_score:
                winner = 'TEAM 0'

            elif self._scores[1] >= self._max_score:
                winner = 'TEAM 1'

            text = (
                'TEAM 0 SCORE = '
                + str(self._scores[0])
                + '\n'
                + 'TEAM 1 SCORE = '
                + str(self._scores[1])
                + '\n'
                + 'MAX SCORE = '
                + str(self._max_score)
                + '\n'
                + 'WINNER = '
                + winner
                + '\n'
            )

            with open(
                path,
                'w',
                encoding='utf-8',
            ) as file:

                file.write(text)

        except Exception:
            pass

    def _replace_ball(self) -> None:

        if self._game_finished:
            return

        old_ball = self.ball
        self.ball = None

        try:

            if old_ball is not None:
                old_ball.delete()

        except Exception:
            pass

        self._last_ball_position = None

        for player in self.players:

            try:

                spaz = player.actor

                if spaz is not None:
                    spaz.handlemessage(
                        bs.DieMessage()
                    )

            except Exception:
                pass

        bs.timer(
            0.20,
            self._respawn_all_players,
        )

        bs.timer(
            0.20,
            self._new_round,
        )

    def _new_round(self) -> None:

        if self._game_finished:
            return

        self._goal_detected_this_shot = False
        self._create_ball()

    def _respawn_all_players(self) -> None:

        if self._game_finished:
            return

        for player in self.players:

            try:
                self.spawn_player(player)
            except Exception:
                pass

    def _inspect_map(self) -> None:

        lines: list[str] = []

        lines.append(
            '================================\n'
        )
        lines.append(
            'MAP INSPECTOR\n'
        )
        lines.append(
            '================================\n\n'
        )

        try:

            lines.append('MAP CLASS:\n')

            lines.append(
                str(type(self.map))
                + '\n\n'
            )

        except Exception as exc:

            lines.append(
                'MAP CLASS ERROR:\n'
                + str(exc)
                + '\n\n'
            )

        try:

            lines.append('MAP NAME:\n')

            lines.append(
                str(self.map.name)
                + '\n\n'
            )

        except Exception as exc:

            lines.append(
                'MAP NAME ERROR:\n'
                + str(exc)
                + '\n\n'
            )

        try:

            lines.append('MAP MODULE:\n')

            lines.append(
                str(type(self.map).__module__)
                + '\n\n'
            )

        except Exception as exc:

            lines.append(
                'MAP MODULE ERROR:\n'
                + str(exc)
                + '\n\n'
            )

        try:

            lines.append('MAP CLASS NAME:\n')

            lines.append(
                str(type(self.map).__name__)
                + '\n\n'
            )

        except Exception as exc:

            lines.append(
                'MAP CLASS NAME ERROR:\n'
                + str(exc)
                + '\n\n'
            )

        lines.append(
            '================================\n'
        )
        lines.append(
            'BOXES\n'
        )
        lines.append(
            '================================\n'
        )

        try:

            boxes = self.map.defs.boxes

            if boxes:

                for name, value in boxes.items():

                    lines.append(
                        '\n'
                        + str(name)
                        + ' = '
                        + str(value)
                        + '\n'
                    )

            else:

                lines.append(
                    '<NO BOXES>\n'
                )

        except Exception as exc:

            lines.append(
                'BOX ERROR:\n'
                + str(exc)
                + '\n'
            )

        lines.append(
            '\n================================\n'
        )
        lines.append(
            'POINTS\n'
        )
        lines.append(
            '================================\n'
        )

        try:

            points = self.map.defs.points

            if points:

                for name, value in points.items():

                    lines.append(
                        '\n'
                        + str(name)
                        + ' = '
                        + str(value)
                        + '\n'
                    )

            else:

                lines.append(
                    '<NO POINTS>\n'
                )

        except Exception as exc:

            lines.append(
                'POINT ERROR:\n'
                + str(exc)
                + '\n'
            )

        lines.append(
            '\n================================\n'
        )
        lines.append(
            'INSPECTION FINISHED\n'
        )
        lines.append(
            '================================\n'
        )

        self._save_result(
            ''.join(lines)
        )

    def _save_result(
        self,
        text: str,
    ) -> None:

        try:

            directory = os.path.dirname(
                os.path.abspath(__file__)
            )

            path = os.path.join(
                directory,
                'MapInspector_Result.txt',
            )

            with open(
                path,
                'w',
                encoding='utf-8',
            ) as file:

                file.write(text)

        except Exception:
            pass

    def spawn_player(
        self,
        player: Player,
    ) -> None:

        try:

            position = (
                self.map.get_start_position(
                    player.team.id
                )
            )

            self.spawn_player_spaz(
                player,
                position=position,
            )

        except Exception:
            pass