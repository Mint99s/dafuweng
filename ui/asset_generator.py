#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
素材生成器
用于自动生成游戏所需的各种素材：角色、房屋、卡牌、骰子等
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame
from config.settings import (
    WHITE, BLACK, RED, BLUE, GREEN, YELLOW, CYAN, MAGENTA, GRAY,
    LIGHT_GRAY, DARK_GRAY, ORANGE, PURPLE, PINK, BROWN,
    DICE_SIZE, HOUSE_SIZE, HOTEL_SIZE, PLAYER_COLORS
)


class AssetGenerator:
    """素材生成器类"""
    
    def __init__(self):
        """初始化素材生成器"""
        self.assets = {}
        self.player_tokens = {}
        self.house_images = {}
        self.dice_images = {}
        self.card_images = {}
    
    def generate_player_token(self, color, size=30):
        """
        生成玩家角色图标
        
        Args:
            color: 角色颜色 (R, G, B)
            size: 图标大小
            
        Returns:
            pygame.Surface: 角色图标表面
        """
        # 创建表面
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        
        # 绘制圆形背景
        pygame.draw.circle(surface, color, (size//2, size//2), size//2 - 2)
        pygame.draw.circle(surface, BLACK, (size//2, size//2), size//2 - 2, 2)
        
        # 绘制简单的人脸
        eye_size = size // 8
        eye_offset = size // 4
        
        # 眼睛
        pygame.draw.circle(surface, WHITE, (size//2 - eye_offset, size//3), eye_size)
        pygame.draw.circle(surface, WHITE, (size//2 + eye_offset, size//3), eye_size)
        pygame.draw.circle(surface, BLACK, (size//2 - eye_offset, size//3), eye_size // 2)
        pygame.draw.circle(surface, BLACK, (size//2 + eye_offset, size//3), eye_size // 2)
        
        # 嘴巴（微笑）
        mouth_rect = pygame.Rect(size//4, size//2, size//2, size//4)
        pygame.draw.arc(surface, BLACK, mouth_rect, 3.14, 0, 2)
        
        return surface
    
    def generate_all_player_tokens(self, colors=None, size=30):
        """
        生成所有玩家角色图标
        
        Args:
            colors: 颜色列表
            size: 图标大小
            
        Returns:
            dict: {color: surface}
        """
        if colors is None:
            colors = PLAYER_COLORS
        
        for i, color in enumerate(colors):
            self.player_tokens[color] = self.generate_player_token(color, size)
        
        return self.player_tokens
    
    def generate_house(self, size=HOUSE_SIZE, color=GREEN):
        """
        生成房屋图标
        
        Args:
            size: 房屋大小
            color: 房屋颜色
            
        Returns:
            pygame.Surface: 房屋图标表面
        """
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        
        # 绘制房屋主体
        # 墙体
        wall_height = size // 2
        wall_rect = pygame.Rect(size//6, size - wall_height, size*2//3, wall_height)
        pygame.draw.rect(surface, color, wall_rect)
        pygame.draw.rect(surface, BLACK, wall_rect, 1)
        
        # 屋顶
        roof_points = [
            (size//2, size - wall_height - size//3),
            (size//6, size - wall_height),
            (size*5//6, size - wall_height)
        ]
        pygame.draw.polygon(surface, (150, 75, 0), roof_points)  # 棕色屋顶
        pygame.draw.polygon(surface, BLACK, roof_points, 1)
        
        # 门
        door_width = size // 5
        door_height = wall_height // 2
        door_rect = pygame.Rect(size//2 - door_width//2, size - door_height, door_width, door_height)
        pygame.draw.rect(surface, (139, 69, 19), door_rect)
        pygame.draw.rect(surface, BLACK, door_rect, 1)
        
        return surface
    
    def generate_hotel(self, size=HOTEL_SIZE, color=RED):
        """
        生成酒店图标
        
        Args:
            size: 酒店大小
            color: 酒店颜色
            
        Returns:
            pygame.Surface: 酒店图标表面
        """
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        
        # 绘制酒店主体（更大更豪华）
        wall_height = size * 3 // 4
        wall_rect = pygame.Rect(size//8, size - wall_height, size*3//4, wall_height)
        pygame.draw.rect(surface, color, wall_rect)
        pygame.draw.rect(surface, BLACK, wall_rect, 2)
        
        # 屋顶
        roof_points = [
            (size//2, size - wall_height - size//4),
            (size//8, size - wall_height),
            (size*7//8, size - wall_height)
        ]
        pygame.draw.polygon(surface, (150, 75, 0), roof_points)
        pygame.draw.polygon(surface, BLACK, roof_points, 2)
        
        # 窗户（多行）
        window_size = size // 6
        window_spacing = size // 4
        rows = 2
        cols = 2
        
        for row in range(rows):
            for col in range(cols):
                wx = size//8 + (col + 0.5) * window_spacing - window_size//2
                wy = size - wall_height + (row + 1) * (wall_height // (rows + 1)) - window_size//2
                pygame.draw.rect(surface, YELLOW, (wx, wy, window_size, window_size))
                pygame.draw.rect(surface, BLACK, (wx, wy, window_size, window_size), 1)
        
        # 门
        door_width = size // 4
        door_height = wall_height // 3
        door_rect = pygame.Rect(size//2 - door_width//2, size - door_height, door_width, door_height)
        pygame.draw.rect(surface, (139, 69, 19), door_rect)
        pygame.draw.rect(surface, BLACK, door_rect, 2)
        
        return surface
    
    def generate_dice_face(self, value, size=DICE_SIZE, bg_color=WHITE, dot_color=BLACK):
        """
        生成骰子面
        
        Args:
            value: 骰子值 (1-6)
            size: 骰子大小
            bg_color: 背景色
            dot_color: 点数颜色
            
        Returns:
            pygame.Surface: 骰子面表面
        """
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        
        # 背景
        pygame.draw.rect(surface, bg_color, (0, 0, size, size))
        pygame.draw.rect(surface, BLACK, (0, 0, size, size), 2)
        
        # 点数位置
        dot_radius = size // 10
        center_x = size // 2
        center_y = size // 2
        offset = size // 4
        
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
        
        return surface
    
    def generate_all_dice_faces(self, size=DICE_SIZE):
        """
        生成所有骰子面（1-6）
        
        Args:
            size: 骰子大小
            
        Returns:
            dict: {value: surface}
        """
        self.dice_images = {}
        for value in range(1, 7):
            self.dice_images[value] = self.generate_dice_face(value, size)
        return self.dice_images
    
    def generate_card(self, card_type, title, description, width=200, height=150):
        """
        生成卡牌
        
        Args:
            card_type: 卡牌类型 ('chance' 或 'community')
            title: 卡牌标题
            description: 卡牌描述
            width: 卡牌宽度
            height: 卡牌高度
            
        Returns:
            pygame.Surface: 卡牌表面
        """
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        
        # 根据卡牌类型选择颜色
        if card_type == 'chance':
            bg_color = (255, 200, 150)  # 橙色
            border_color = (200, 100, 50)
            title_color = (150, 50, 0)
        else:  # community
            bg_color = (150, 200, 255)  # 蓝色
            border_color = (50, 100, 200)
            title_color = (0, 50, 150)
        
        # 背景
        pygame.draw.rect(surface, bg_color, (0, 0, width, height))
        pygame.draw.rect(surface, border_color, (0, 0, width, height), 4)
        
        # 内边框
        margin = 10
        pygame.draw.rect(surface, border_color, (margin, margin, width-2*margin, height-2*margin), 2)
        
        return surface
    
    def generate_button(self, text, width, height, 
                       bg_color=LIGHT_GRAY, text_color=BLACK,
                       hover_color=GRAY, border_color=BLACK):
        """
        生成按钮素材
        
        Args:
            text: 按钮文字
            width: 按钮宽度
            height: 按钮高度
            bg_color: 背景色
            text_color: 文字颜色
            hover_color: 悬停色
            border_color: 边框色
            
        Returns:
            tuple: (normal_surface, hover_surface)
        """
        # 普通状态
        normal = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(normal, bg_color, (0, 0, width, height))
        pygame.draw.rect(normal, border_color, (0, 0, width, height), 2)
        
        # 悬停状态
        hover = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(hover, hover_color, (0, 0, width, height))
        pygame.draw.rect(hover, border_color, (0, 0, width, height), 2)
        
        return normal, hover
    
    def generate_panel(self, width, height, bg_color=LIGHT_GRAY, 
                       border_color=BLACK, alpha=230):
        """
        生成面板背景
        
        Args:
            width: 面板宽度
            height: 面板高度
            bg_color: 背景色
            border_color: 边框色
            alpha: 透明度
            
        Returns:
            pygame.Surface: 面板表面
        """
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        
        # 填充背景
        r, g, b = bg_color
        surface.fill((r, g, b, alpha))
        
        # 边框
        pygame.draw.rect(surface, border_color, (0, 0, width, height), 3)
        
        # 内阴影效果（简化）
        pygame.draw.line(surface, (r-30, g-30, b-30, alpha), 
                        (5, 5), (width-5, 5), 2)
        pygame.draw.line(surface, (r-30, g-30, b-30, alpha),
                        (5, 5), (5, height-5), 2)
        
        return surface
    
    def draw_text_on_surface(self, surface, text, x, y, font, 
                             color=BLACK, center_x=False, center_y=False):
        """
        在表面上绘制文字
        
        Args:
            surface: Pygame表面
            text: 文字内容
            x: X坐标
            y: Y坐标
            font: 字体对象
            color: 文字颜色
            center_x: 是否水平居中
            center_y: 是否垂直居中
        """
        text_surface = font.render(str(text), True, color)
        text_rect = text_surface.get_rect()
        
        if center_x:
            x = (surface.get_width() - text_rect.width) // 2
        if center_y:
            y = (surface.get_height() - text_rect.height) // 2
        
        surface.blit(text_surface, (x, y))
    
    def get_player_token(self, color):
        """
        获取玩家角色图标
        
        Args:
            color: 角色颜色
            
        Returns:
            pygame.Surface: 角色图标
        """
        if color not in self.player_tokens:
            self.player_tokens[color] = self.generate_player_token(color)
        return self.player_tokens[color]
    
    def get_dice_face(self, value):
        """
        获取骰子面
        
        Args:
            value: 骰子值 (1-6)
            
        Returns:
            pygame.Surface: 骰子面
        """
        if not self.dice_images:
            self.generate_all_dice_faces()
        return self.dice_images.get(value)


# 全局素材生成器实例
_asset_generator = None


def get_asset_generator():
    """获取全局素材生成器"""
    global _asset_generator
    if _asset_generator is None:
        _asset_generator = AssetGenerator()
    return _asset_generator
