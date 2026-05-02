#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
骰子类
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import random
import pygame
from config.settings import (
    DICE_SIZE, MAX_DICE_VALUE, WHITE, BLACK, RED, BLUE, GREEN, YELLOW
)


class Dice:
    """骰子类"""
    
    def __init__(self, size=DICE_SIZE):
        """
        初始化骰子
        
        Args:
            size: 骰子大小
        """
        self.size = size
        self.value1 = 1
        self.value2 = 1
        self.is_rolling = False
        self.roll_frame = 0
        self.roll_frames = 20  # 滚动动画帧数
        self.is_double = False
        
        # 骰子显示位置
        self.x1 = 0
        self.y1 = 0
        self.x2 = 0
        self.y2 = 0
    
    def roll(self):
        """
        掷骰子
        
        Returns:
            tuple: (value1, value2, is_double)
        """
        self.value1 = random.randint(1, MAX_DICE_VALUE)
        self.value2 = random.randint(1, MAX_DICE_VALUE)
        self.is_double = (self.value1 == self.value2)
        self.is_rolling = False
        self.roll_frame = 0
        
        return self.value1, self.value2, self.is_double
    
    def start_roll_animation(self):
        """开始滚动动画"""
        self.is_rolling = True
        self.roll_frame = 0
    
    def update_animation(self):
        """
        更新动画帧
        
        Returns:
            bool: 动画是否结束
        """
        if not self.is_rolling:
            return True
        
        self.roll_frame += 1
        
        # 在动画过程中随机显示值
        if self.roll_frame % 3 == 0:
            self.value1 = random.randint(1, MAX_DICE_VALUE)
            self.value2 = random.randint(1, MAX_DICE_VALUE)
        
        # 检查动画是否结束
        if self.roll_frame >= self.roll_frames:
            self.is_rolling = False
            return True
        
        return False
    
    def get_total(self):
        """
        获取两个骰子的总和
        
        Returns:
            int: 总和
        """
        return self.value1 + self.value2
    
    def set_position(self, x1, y1, x2, y2):
        """
        设置骰子显示位置
        
        Args:
            x1: 第一个骰子X坐标
            y1: 第一个骰子Y坐标
            x2: 第二个骰子X坐标
            y2: 第二个骰子Y坐标
        """
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
    
    def draw(self, surface, x=None, y=None, dice_index=1):
        """
        绘制骰子
        
        Args:
            surface: Pygame表面
            x: X坐标（如果为None则使用预设位置）
            y: Y坐标（如果为None则使用预设位置）
            dice_index: 骰子索引（1或2）
        """
        if x is None or y is None:
            if dice_index == 1:
                x, y = self.x1, self.y1
            else:
                x, y = self.x2, self.y2
        
        value = self.value1 if dice_index == 1 else self.value2
        
        # 绘制骰子背景
        pygame.draw.rect(surface, WHITE, (x, y, self.size, self.size))
        pygame.draw.rect(surface, BLACK, (x, y, self.size, self.size), 2)
        
        # 绘制骰子点数
        self._draw_dots(surface, x, y, value)
    
    def _draw_dots(self, surface, x, y, value):
        """
        绘制骰子点数
        
        Args:
            surface: Pygame表面
            x: 骰子左上角X坐标
            y: 骰子左上角Y坐标
            value: 骰子值（1-6）
        """
        dot_color = BLACK
        dot_radius = self.size // 10
        center_x = x + self.size // 2
        center_y = y + self.size // 2
        offset = self.size // 4
        
        # 定义每个点数的位置
        dot_positions = {
            1: [(center_x, center_y)],
            2: [(center_x - offset, center_y - offset), (center_x + offset, center_y + offset)],
            3: [(center_x - offset, center_y - offset), (center_x, center_y), (center_x + offset, center_y + offset)],
            4: [(center_x - offset, center_y - offset), (center_x + offset, center_y - offset),
                (center_x - offset, center_y + offset), (center_x + offset, center_y + offset)],
            5: [(center_x - offset, center_y - offset), (center_x + offset, center_y - offset),
                (center_x, center_y),
                (center_x - offset, center_y + offset), (center_x + offset, center_y + offset)],
            6: [(center_x - offset, center_y - offset), (center_x + offset, center_y - offset),
                (center_x - offset, center_y), (center_x + offset, center_y),
                (center_x - offset, center_y + offset), (center_x + offset, center_y + offset)],
        }
        
        # 绘制点数
        for dot_x, dot_y in dot_positions.get(value, []):
            pygame.draw.circle(surface, dot_color, (dot_x, dot_y), dot_radius)
    
    def draw_both(self, surface, spacing=20):
        """
        绘制两个骰子
        
        Args:
            surface: Pygame表面
            spacing: 两个骰子之间的间距
        """
        # 如果没有设置位置，使用默认位置
        if self.x1 == 0 and self.y1 == 0:
            # 居中绘制
            total_width = self.size * 2 + spacing
            start_x = (surface.get_width() - total_width) // 2
            start_y = (surface.get_height() - self.size) // 2
            
            self.x1, self.y1 = start_x, start_y
            self.x2, self.y2 = start_x + self.size + spacing, start_y
        
        self.draw(surface, self.x1, self.y1, 1)
        self.draw(surface, self.x2, self.y2, 2)


class AnimatedDice(Dice):
    """带动画的骰子"""
    
    def __init__(self, size=DICE_SIZE):
        """初始化带动画的骰子"""
        super().__init__(size)
        self.animation_values = []
        self.current_anim_index = 0
    
    def generate_animation_sequence(self, final_value1, final_value2, frames=20):
        """
        生成动画序列
        
        Args:
            final_value1: 第一个骰子最终值
            final_value2: 第二个骰子最终值
            frames: 动画帧数
        """
        self.animation_values = []
        
        for i in range(frames):
            # 前几帧快速变化，后面变慢
            if i < frames - 3:
                val1 = random.randint(1, MAX_DICE_VALUE)
                val2 = random.randint(1, MAX_DICE_VALUE)
            else:
                # 最后几帧逐渐接近最终值
                val1 = final_value1
                val2 = final_value2
            
            self.animation_values.append((val1, val2))
        
        # 确保最后一帧是最终值
        self.animation_values[-1] = (final_value1, final_value2)
        self.current_anim_index = 0
    
    def update_animation(self):
        """
        更新动画
        
        Returns:
            bool: 动画是否结束
        """
        if not self.is_rolling:
            return True
        
        if self.current_anim_index < len(self.animation_values):
            self.value1, self.value2 = self.animation_values[self.current_anim_index]
            self.current_anim_index += 1
            
            if self.current_anim_index >= len(self.animation_values):
                self.is_rolling = False
                return True
        else:
            self.is_rolling = False
            return True
        
        return False
    
    def roll_with_animation(self):
        """
        掷骰子并准备动画
        
        Returns:
            tuple: (value1, value2, is_double)
        """
        value1, value2, is_double = self.roll()
        self.generate_animation_sequence(value1, value2, self.roll_frames)
        self.is_rolling = True
        self.current_anim_index = 0
        return value1, value2, is_double


# 测试代码
if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((400, 300))
    pygame.display.set_caption("Dice Test")
    
    dice = Dice()
    
    # 测试掷骰子
    for i in range(10):
        v1, v2, is_double = dice.roll()
        print(f"Roll {i+1}: {v1} + {v2} = {v1+v2}, Double: {is_double}")
    
    pygame.quit()
