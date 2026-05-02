#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
游戏配置文件
"""

import pygame
import os

# 基础配置
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

# 屏幕配置
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (64, 64, 64)
BROWN = (165, 42, 42)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
PINK = (255, 192, 203)

# 玩家颜色
PLAYER_COLORS = [
    (255, 0, 0),    # 红色
    (0, 0, 255),    # 蓝色
    (0, 255, 0),    # 绿色
    (255, 255, 0),  # 黄色
]

# 地产颜色
PROPERTY_COLORS = [
    (139, 69, 19),   # 棕色
    (173, 216, 230), # 浅蓝色
    (144, 238, 144), # 浅绿色
    (255, 182, 193), # 浅粉色
    (255, 165, 0),   # 橙色
    (255, 0, 0),     # 红色
    (255, 215, 0),   # 金色
    (0, 0, 139),     # 深蓝色
]

# 字体配置
FONT_SIZE_SMALL = 14
FONT_SIZE_MEDIUM = 20
FONT_SIZE_LARGE = 28
FONT_SIZE_XLARGE = 36

# 棋盘配置
BOARD_SIZE = 680
BOARD_MARGIN = 30
TILE_SIZE = 65  # 每个格子的大小
CORNER_TILE_SIZE = 85  # 角落格子大小
GRID_SIZE = 11  # 11x11的棋盘

# 初始资金
INITIAL_MONEY = 15000
START_BONUS = 2000  # 经过起点奖励

# 监狱配置
JAIL_TILE = 10
JAIL_BAIL = 500
MAX_JAIL_TURNS = 3

# 骰子配置
DICE_SIZE = 60
MAX_DICE_VALUE = 6

# 房屋配置
HOUSE_SIZE = 15
HOTEL_SIZE = 25
MAX_HOUSES = 4
MAX_HOTELS = 1

# 卡牌配置
CARD_WIDTH = 200
CARD_HEIGHT = 150

# 游戏状态
GAME_STATE_MENU = "menu"
GAME_STATE_PLAYING = "playing"
GAME_STATE_ROLLING = "rolling"
GAME_STATE_MOVING = "moving"
GAME_STATE_ACTION = "action"
GAME_STATE_GAME_OVER = "game_over"

# 事件类型
EVENT_DICE_ROLLED = "dice_rolled"
EVENT_PLAYER_MOVED = "player_moved"
EVENT_PROPERTY_BOUGHT = "property_bought"
EVENT_RENT_PAID = "rent_paid"
EVENT_CARD_DRAWN = "card_drawn"
EVENT_PLAYER_JAILED = "player_jailed"
EVENT_PLAYER_RELEASED = "player_released"
EVENT_PLAYER_BANKRUPT = "player_bankrupt"
EVENT_TURN_END = "turn_end"
EVENT_GAME_OVER = "game_over"


def init_pygame():
    """初始化Pygame"""
    pygame.init()
    pygame.font.init()
    pygame.mixer.init()
    
    # 创建屏幕
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("大富翁 - 简化版")
    
    return screen


def get_font(size):
    """获取字体"""
    # 优先尝试Windows系统中文字体
    windows_fonts = [
        "microsoftyahei",    # 微软雅黑
        "msyh",              # 微软雅黑(短名)
        "simhei",            # 黑体
        "simsun",            # 宋体
        "kaiti",             # 楷体
        "fangsong",          # 仿宋
    ]
    
    # 尝试其他系统的中文字体
    other_fonts = [
        "wqy-microhei",      # 文泉驿微米黑(Linux)
        "wqy-zenhei",        # 文泉驿正黑(Linux)
        "notosanscjkc",      # Noto Sans CJK
        "notosanscjksc",     # Noto Sans CJK SC
        "pingfangsc",        # 苹方(Mac)
        "hiraginosansgb",    # 冬青黑体(Mac)
        "stheitisc",         # 华文黑体(Mac)
    ]
    
    # 英文字体备选
    english_fonts = [
        "arial",
        "dejavusans",
        "freesans",
        "liberationsans",
    ]
    
    # 尝试查找系统字体
    for font_name in windows_fonts + other_fonts + english_fonts:
        try:
            # 使用SysFont尝试加载
            font = pygame.font.SysFont(font_name, size)
            if font:
                # 测试是否能渲染中文字符
                test_surface = font.render("测试", True, BLACK)
                if test_surface:
                    return font
        except:
            continue
    
    # 尝试使用match_font查找中文字体
    try:
        font_path = pygame.font.match_font("microsoftyahei")
        if font_path:
            font = pygame.font.Font(font_path, size)
            return font
    except:
        pass
    
    # 最后尝试使用默认字体
    try:
        font = pygame.font.Font(None, size)
        return font
    except:
        pass
    
    # 终极备选：创建一个简单的字体
    return pygame.font.SysFont(None, size)
