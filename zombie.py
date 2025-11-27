from binascii import a2b_base64

from pico2d import *

import random
import math
import game_framework
import game_world
from behavior_tree import BehaviorTree, Action, Sequence, Condition, Selector
import common

# zombie Run Speed
PIXEL_PER_METER = (10.0 / 0.3)  # 10 pixel 30 cm
RUN_SPEED_KMPH = 10.0  # Km / Hour
RUN_SPEED_MPM = (RUN_SPEED_KMPH * 1000.0 / 60.0)
RUN_SPEED_MPS = (RUN_SPEED_MPM / 60.0)
RUN_SPEED_PPS = (RUN_SPEED_MPS * PIXEL_PER_METER)

# zombie Action Speed
TIME_PER_ACTION = 0.5
ACTION_PER_TIME = 1.0 / TIME_PER_ACTION
FRAMES_PER_ACTION = 10.0

animation_names = ['Walk', 'Idle']


class Zombie:
    images = None

    def load_images(self):
        if Zombie.images == None:
            Zombie.images = {}
            for name in animation_names:
                Zombie.images[name] = [load_image("./zombie/" + name + " (%d)" % i + ".png") for i in range(1, 11)]
            Zombie.font = load_font('ENCR10B.TTF', 40)
            Zombie.marker_image = load_image('hand_arrow.png')


    def __init__(self, x=None, y=None):
        self.x = x if x else random.randint(100, 1180)
        self.y = y if y else random.randint(100, 924)
        self.load_images()
        self.dir = 0.0      # radian 값으로 방향을 표시
        self.speed = 0.0
        self.frame = random.randint(0, 9)
        self.state = 'Idle'
        self.ball_count = 0


        self.tx, self.ty = 1000, 1000
        self.patrol_locations = [(43, 274), (1118, 274), (1050, 494), (575, 804), (235, 991), (575, 804), (1050, 494),
                                 (1118, 274)]
        self.loc_no = 0
        self.build_behavior_tree()


    def get_bb(self):
        return self.x - 50, self.y - 50, self.x + 50, self.y + 50


    def update(self):
        self.frame = (self.frame + FRAMES_PER_ACTION * ACTION_PER_TIME * game_framework.frame_time) % FRAMES_PER_ACTION
        # fill here
        self.bt.run()

    def draw(self):
        if math.cos(self.dir) < 0:
            Zombie.images[self.state][int(self.frame)].composite_draw(0, 'h', self.x, self.y, 100, 100)
        else:
            Zombie.images[self.state][int(self.frame)].draw(self.x, self.y, 100, 100)
        self.font.draw(self.x - 10, self.y + 60, f'{self.ball_count}', (0, 0, 255))
        Zombie.marker_image.draw(self.tx+25, self.ty-25)
        draw_rectangle(*self.get_bb())
        draw_circle(self.x,self.y,int(PIXEL_PER_METER*7),255) # 추적 범위 표시용

    def handle_event(self, event):
        pass

    def handle_collision(self, group, other):
        if group == 'zombie:ball':
            self.ball_count += 1


    def set_target_location(self, x=None, y=None):
        # 여기를 채우시오.
        self.tx, self.ty = x, y
        return BehaviorTree.SUCCESS
        pass



    def distance_less_than(self, x1, y1, x2, y2, r):
        # 여기를 채우시오.
        # 제곱근을 쓰지 않고, 그냥 제곱끼리의 대소 비교로 판별 why? -> 불필요한 계산을 줄이기위해
        # 두 점사이의 거리가 r보다 작은걸 판별
        distance2 = (x2 - x1)**2 + (y2 - y1)**2
        return distance2 < (r * PIXEL_PER_METER)**2  # 픽셀단위로 판별
        pass



    def move_little_to(self, tx, ty): # 목표 지점으로 살짝씩 이동하는 함수
        # 여기를 채우시오.
        # 각도 구하기
        self.dir = math.atan2(ty - self.y, tx - self.x)
        # 거리 구하기
        distance = RUN_SPEED_PPS * game_framework.frame_time
        self.x += distance * math.cos(self.dir)
        self.y += distance * math.sin(self.dir)
        pass

    def move_run_to(self, tx, ty): # 목표 지점으로 살짝씩 이동하는 함수
        # 여기를 채우시오.
        # 각도 구하기
        self.dir = math.atan2(ty - self.y, tx - self.x)
        # 거리 구하기
        distance = RUN_SPEED_PPS * game_framework.frame_time
        self.x -= distance * math.cos(self.dir)
        self.y -= distance * math.sin(self.dir)
        pass

    def run_to_boy(self, r=0.5):
        # 여기를 채우시오.
        self.state = 'Walk'
        self.move_run_to(common.boy.x, common.boy.y)

        if self.distance_less_than(common.boy.x, common.boy.y, self.x, self.y, r):
            return BehaviorTree.SUCCESS
        else:
            return BehaviorTree.RUNNING
        pass

    def move_to(self, r=0.5):
        # 여기를 채우시오.
        self.state = 'Walk'
        self.move_little_to(self.tx, self.ty)

        if self.distance_less_than(self.tx, self.ty, self.x, self.y, r):
            return BehaviorTree.SUCCESS
        else:
            return BehaviorTree.RUNNING
        pass

    def ball_count1(self):
        if self.ball_count >= common.boy.ball_count:
            return BehaviorTree.SUCCESS
        else:
            return BehaviorTree.FAIL

    def ball_count2(self):
        if common.boy.ball_count > self.ball_count:
            return BehaviorTree.SUCCESS
        else:
            return BehaviorTree.FAIL

    def set_random_location(self):
        # 여기를 채우시오.
        self.tx = random.randint(0, 1180)
        self.ty = random.randint(0, 924)

        pass


    def if_boy_nearby(self, distance):
        # 여기를 채우시오.
        if self.distance_less_than(common.boy.x, common.boy.y, self.x,self.y, distance):
            return BehaviorTree.SUCCESS
        else:
            return BehaviorTree.FAIL
        pass


    def move_to_boy(self, r=0.5):
        # 여기를 채우시오.
        self.state = 'Walk'
        self.move_little_to(common.boy.x, common.boy.y)

        if self.distance_less_than(common.boy.x, common.boy.y, self.x, self.y, r):
            return BehaviorTree.SUCCESS
        else:
            return BehaviorTree.RUNNING
        pass


    def get_patrol_location(self):
        # 여기를 채우시오.
        self.tx,self.ty = self.patrol_locations[self.loc_no]
        self.loc_no = (self.loc_no + 1) % len(self.patrol_locations)
        return BehaviorTree.SUCCESS
        pass


    def build_behavior_tree(self):
        # 여기를 채우시오.
        a1 = Action('목표 지점 설정', self.set_target_location,800,800)
        a2 = Action('목표 지점으로 이동',self.move_to)
        move_to_target_location = Sequence('지정된 목표 지점으로 이동',a1,a2)

        a3 = Action('랜덤 위치 설정', self.set_random_location)
        wander = Sequence('배회',a3,a2)

        c1 = Condition('소년이 근처에 있는가?', self.if_boy_nearby,7)
        a4 = Action('소년 추척',self.move_to_boy)
        a5 = Action('소년 도망',self.run_to_boy)


        c2 = Condition("좀비가 공이 더 많거나 같다", self.ball_count1)
        c3 = Condition("좀비가 공이 더 적다", self.ball_count2)

        ball_bi = Sequence('좀비와 소년의 공 개수 비교',c2, a4)
        ball_bi2 = Sequence('좀비와 소년의 공 개수 비교2',c3, a5)


        zombie_ball_count = Selector('공의 개수가 어떻게 되는가?',ball_bi,ball_bi2)

        chase_if_boy_nearby = Sequence('소년이 근처에 있으면 추적',c1,zombie_ball_count)

        root = chase_or_wander = Selector('소년이 가까이 있으면 추적하고, 아니면 배회',chase_if_boy_nearby,wander)

        a5 = Action('다음 순찰 위치를 가져오기', self.get_patrol_location)
        partrol = Sequence('순찰',a5,a2)

        chase_or_partrol = Selector('소년이 가까이 있으면 추적 아니면 순찰',chase_if_boy_nearby,partrol)

        self.bt = BehaviorTree(root)
        pass


