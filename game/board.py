#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
棋盘类
包含40个格子的定义和管理
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame
from config.settings import (
    BOARD_SIZE, BOARD_MARGIN, TILE_SIZE, CORNER_TILE_SIZE,
    PROPERTY_COLORS, WHITE, BLACK, GRAY, LIGHT_GRAY, DARK_GRAY,
    RED, BLUE, GREEN, YELLOW, CYAN, MAGENTA, ORANGE, PURPLE
)
from core.property import Property


class Tile:
    """棋盘格子类"""
    
    def __init__(self, tile_index, tile_type, name, color=None, property_obj=None):
        """
        初始化格子
        
        Args:
            tile_index: 格子索引（0-39）
            tile_type: 格子类型
                'go': 起点
                'property': 普通地产
                'railroad': 铁路
                'utility': 公共事业
                'chance': 机会卡
                'community': 命运卡（公共基金）
                'tax': 税收
                'jail': 监狱（仅访问）
                'free_parking': 免费停车
                'go_to_jail': 进入监狱
            name: 格子名称
            color: 格子颜色（用于地产）
            property_obj: 关联的地产对象
        """
        self.tile_index = tile_index
        self.tile_type = tile_type
        self.name = name
        self.color = color
        self.property_obj = property_obj
        
        # 显示位置
        self.x = 0
        self.y = 0
        self.width = 0
        self.height = 0
    
    def __str__(self):
        """字符串表示"""
        return f"Tile({self.tile_index}: {self.name}, Type: {self.tile_type})"
    
    def __repr__(self):
        """表示"""
        return self.__str__()


class Board:
    """棋盘类"""
    
    def __init__(self):
        """初始化棋盘"""
        self.tiles = []
        self.properties = []  # 所有可购买的地产
        self.railroads = []   # 铁路
        self.utilities = []   # 公共事业
        self.property_groups = {}  # 地产组（按颜色分组）
        
        self._create_board()
    
    def _create_board(self):
        """创建棋盘，定义40个格子"""
        
        # 定义格子配置
        # 格式: (索引, 类型, 名称, 颜色组ID, 价格, 租金列表, 房屋价格)
        # 颜色组ID: 0=棕色, 1=浅蓝色, 2=浅紫色, 3=橙色, 4=红色, 5=黄色, 6=绿色, 7=深蓝色
        tile_configs = [
            # 底部行（0-10）
            (0, 'go', '起点', None, 0, [0], 0),
            (1, 'property', '地中海大道', 0, 600, [20, 100, 300, 900, 1600, 2500], 500),
            (2, 'community', '命运卡', None, 0, [0], 0),
            (3, 'property', '波罗的海大道', 0, 600, [40, 200, 600, 1800, 3200, 4500], 500),
            (4, 'tax', '所得税', None, 0, [0], 0),  # 支付2000或10%
            (5, 'railroad', '雷丁铁路', None, 2000, [250, 500, 1000, 2000], 0),
            (6, 'property', '东方大道', 1, 1000, [60, 300, 900, 2700, 4000, 5500], 500),
            (7, 'chance', '机会卡', None, 0, [0], 0),
            (8, 'property', '佛蒙特大道', 1, 1000, [60, 300, 900, 2700, 4000, 5500], 500),
            (9, 'property', '康涅狄格大道', 1, 1200, [80, 400, 1000, 3000, 4500, 6000], 500),
            (10, 'jail', '监狱/仅访问', None, 0, [0], 0),
            
            # 左侧行（11-20）
            (11, 'property', '圣查尔斯广场', 2, 1400, [100, 500, 1500, 4500, 6250, 7500], 1000),
            (12, 'utility', '电力公司', None, 1500, [0, 0, 0, 0, 0, 0], 0),
            (13, 'property', '州际大道', 2, 1400, [100, 500, 1500, 4500, 6250, 7500], 1000),
            (14, 'property', '圣詹姆斯广场', 2, 1600, [120, 600, 1800, 5000, 7000, 9000], 1000),
            (15, 'railroad', '宾夕法尼亚铁路', None, 2000, [250, 500, 1000, 2000], 0),
            (16, 'property', '田纳西大道', 3, 1800, [140, 700, 2000, 5500, 7500, 9500], 1000),
            (17, 'community', '命运卡', None, 0, [0], 0),
            (18, 'property', '纽约大道', 3, 1800, [140, 700, 2000, 5500, 7500, 9500], 1000),
            (19, 'property', '肯塔基大道', 3, 2000, [160, 800, 2200, 6000, 8000, 10000], 1000),
            (20, 'free_parking', '免费停车', None, 0, [0], 0),
            
            # 顶部行（21-30）
            (21, 'property', '印第安纳大道', 4, 2200, [180, 900, 2500, 7000, 8750, 10500], 1500),
            (22, 'chance', '机会卡', None, 0, [0], 0),
            (23, 'property', '伊利诺伊大道', 4, 2200, [180, 900, 2500, 7000, 8750, 10500], 1500),
            (24, 'property', '大西洋大道', 4, 2400, [200, 1000, 3000, 7500, 9250, 11000], 1500),
            (25, 'railroad', 'B&O铁路', None, 2000, [250, 500, 1000, 2000], 0),
            (26, 'property', '太平洋大道', 5, 2600, [220, 1100, 3300, 8000, 9750, 12000], 1500),
            (27, 'property', '北卡罗来纳大道', 5, 2600, [220, 1100, 3300, 8000, 9750, 12000], 1500),
            (28, 'utility', '自来水厂', None, 1500, [0, 0, 0, 0, 0, 0], 0),
            (29, 'property', '宾夕法尼亚大道', 5, 2800, [240, 1200, 3600, 8500, 10250, 12000], 1500),
            (30, 'go_to_jail', '进入监狱', None, 0, [0], 0),
            
            # 右侧行（31-40）
            (31, 'property', '公园广场', 6, 3000, [260, 1300, 3900, 9000, 11000, 12750], 2000),
            (32, 'property', '木板路', 6, 3000, [260, 1300, 3900, 9000, 11000, 12750], 2000),
            (33, 'community', '命运卡', None, 0, [0], 0),
            (34, 'property', '马文花园', 6, 3200, [280, 1500, 4500, 10000, 12000, 14000], 2000),
            (35, 'railroad', '短线铁路', None, 2000, [250, 500, 1000, 2000], 0),
            (36, 'chance', '机会卡', None, 0, [0], 0),
            (37, 'property', '太平洋大道', 7, 3500, [350, 1750, 5000, 11000, 13000, 15000], 2000),
            (38, 'tax', '奢侈税', None, 0, [0], 0),  # 支付1000
            (39, 'property', '海滨大道', 7, 4000, [500, 2000, 6000, 14000, 17000, 20000], 2000),
        ]
        
        # 创建格子和地产对象
        for config in tile_configs:
            tile_index, tile_type, name, group_id, price, rent_values, house_price = config
            
            # 确定颜色
            color = None
            if group_id is not None:
                color = PROPERTY_COLORS[group_id]
            
            # 创建地产对象（如果是可购买的）
            property_obj = None
            if tile_type in ['property', 'railroad', 'utility']:
                property_obj = Property(
                    property_id=tile_index,
                    name=name,
                    tile_index=tile_index,
                    property_type=tile_type,
                    price=price,
                    rent_values=rent_values,
                    house_price=house_price,
                    color=color,
                    owner=None
                )
                property_obj.group_id = group_id
                
                # 添加到对应列表
                self.properties.append(property_obj)
                
                if tile_type == 'railroad':
                    self.railroads.append(property_obj)
                elif tile_type == 'utility':
                    self.utilities.append(property_obj)
                
                # 添加到地产组
                if group_id is not None:
                    if group_id not in self.property_groups:
                        self.property_groups[group_id] = []
                    self.property_groups[group_id].append(property_obj)
            
            # 创建格子
            tile = Tile(
                tile_index=tile_index,
                tile_type=tile_type,
                name=name,
                color=color,
                property_obj=property_obj
            )
            self.tiles.append(tile)
        
        # 设置每个地产的同组地产引用
        for group_id, properties in self.property_groups.items():
            for prop in properties:
                prop.group_properties = properties
    
    def get_tile(self, index):
        """
        获取指定索引的格子
        
        Args:
            index: 格子索引（0-39）
            
        Returns:
            Tile: 格子对象
        """
        return self.tiles[index % 40]
    
    def get_property(self, index):
        """
        获取指定索引的地产
        
        Args:
            index: 地产索引
            
        Returns:
            Property: 地产对象，如果不是可购买的格子则返回None
        """
        tile = self.get_tile(index)
        return tile.property_obj
    
    def get_properties_by_group(self, group_id):
        """
        获取指定颜色组的所有地产
        
        Args:
            group_id: 颜色组ID
            
        Returns:
            list: 地产列表
        """
        return self.property_groups.get(group_id, [])
    
    def get_owned_properties(self, player):
        """
        获取玩家拥有的所有地产
        
        Args:
            player: 玩家对象
            
        Returns:
            list: 地产列表
        """
        return [p for p in self.properties if p.owner == player]
    
    def calculate_tile_positions(self, board_x, board_y, board_size):
        """
        计算每个格子的显示位置
        
        Args:
            board_x: 棋盘左上角X坐标
            board_y: 棋盘左上角Y坐标
            board_size: 棋盘大小
        """
        # 11x11的棋盘，边缘有格子，中间是空的
        # 底部：0-10（从左到右）
        # 左侧：11-19（从下到上，不包括10和20）
        # 顶部：20-30（从右到左）
        # 右侧：31-39（从上到下，不包括30和0）
        
        corner_size = CORNER_TILE_SIZE
        edge_size = TILE_SIZE
        
        # 计算边缘格子的数量（每边去掉两个角落）
        tiles_per_edge = 9
        
        # 计算每个边缘格子的大小
        edge_tile_width = (board_size - 2 * corner_size) / tiles_per_edge
        edge_tile_height = edge_size
        
        # 底部行（0-10）
        # 角落: 0, 角落: 10
        self.tiles[0].x = board_x
        self.tiles[0].y = board_y + board_size - corner_size
        self.tiles[0].width = corner_size
        self.tiles[0].height = corner_size
        
        for i in range(1, 10):
            tile = self.tiles[i]
            tile.x = board_x + corner_size + (i - 1) * edge_tile_width
            tile.y = board_y + board_size - edge_size
            tile.width = edge_tile_width
            tile.height = edge_size
        
        self.tiles[10].x = board_x + board_size - corner_size
        self.tiles[10].y = board_y + board_size - corner_size
        self.tiles[10].width = corner_size
        self.tiles[10].height = corner_size
        
        # 左侧行（11-19），从下到上
        # 注意：11在底部（监狱旁边），19在顶部（免费停车旁边）
        for i in range(11, 20):
            tile = self.tiles[i]
            # 从下往上数：i=11是第1个，i=19是第9个
            position_from_bottom = i - 10  # 1-9
            tile.x = board_x
            tile.y = board_y + board_size - corner_size - position_from_bottom * edge_tile_width
            tile.width = edge_size
            tile.height = edge_tile_width
        
        # 顶部行（20-30），从右到左
        # 角落: 20, 角落: 30
        self.tiles[20].x = board_x
        self.tiles[20].y = board_y
        self.tiles[20].width = corner_size
        self.tiles[20].height = corner_size
        
        for i in range(21, 30):
            tile = self.tiles[i]
            # 从右往左：21在20右边，29在30左边
            position_from_left = 30 - i  # 1-9
            tile.x = board_x + corner_size + (position_from_left - 1) * edge_tile_width
            tile.y = board_y
            tile.width = edge_tile_width
            tile.height = edge_size
        
        self.tiles[30].x = board_x + board_size - corner_size
        self.tiles[30].y = board_y
        self.tiles[30].width = corner_size
        self.tiles[30].height = corner_size
        
        # 右侧行（31-39），从上到下
        # 注意：31在顶部（进入监狱旁边），39在底部（起点旁边）
        for i in range(31, 40):
            tile = self.tiles[i]
            # 从上往下数：i=31是第1个，i=39是第9个
            position_from_top = i - 30  # 1-9
            tile.x = board_x + board_size - edge_size
            tile.y = board_y + corner_size + (position_from_top - 1) * edge_tile_width
            tile.width = edge_size
            tile.height = edge_tile_width
    
    def get_tile_center(self, tile_index):
        """
        获取格子的中心坐标
        
        Args:
            tile_index: 格子索引
            
        Returns:
            tuple: (x, y) 中心坐标
        """
        tile = self.tiles[tile_index]
        return (tile.x + tile.width // 2, tile.y + tile.height // 2)
    
    def draw(self, surface, board_x, board_y, board_size):
        """
        绘制棋盘
        
        Args:
            surface: Pygame表面
            board_x: 棋盘左上角X坐标
            board_y: 棋盘左上角Y坐标
            board_size: 棋盘大小
        """
        # 先计算位置
        self.calculate_tile_positions(board_x, board_y, board_size)
        
        # 绘制棋盘背景
        pygame.draw.rect(surface, (220, 220, 220), (board_x, board_y, board_size, board_size))
        
        # 绘制中间空白区域
        inner_margin = TILE_SIZE
        pygame.draw.rect(surface, (240, 240, 240), 
                        (board_x + inner_margin, board_y + inner_margin,
                         board_size - 2 * inner_margin, board_size - 2 * inner_margin))
        
        # 绘制每个格子
        for tile in self.tiles:
            self._draw_tile(surface, tile)
    
    def _draw_tile(self, surface, tile):
        """
        绘制单个格子
        
        Args:
            surface: Pygame表面
            tile: Tile对象
        """
        x, y = tile.x, tile.y
        w, h = tile.width, tile.height
        
        # 根据格子类型选择背景色
        if tile.tile_type == 'go':
            bg_color = (200, 255, 200)  # 浅绿色
        elif tile.tile_type == 'jail':
            bg_color = (255, 200, 200)  # 浅红色
        elif tile.tile_type == 'free_parking':
            bg_color = (200, 200, 255)  # 浅蓝色
        elif tile.tile_type == 'go_to_jail':
            bg_color = (255, 150, 150)  # 红色
        elif tile.tile_type == 'chance':
            bg_color = (255, 200, 150)  # 橙色
        elif tile.tile_type == 'community':
            bg_color = (150, 200, 255)  # 蓝色
        elif tile.tile_type == 'tax':
            bg_color = (200, 200, 200)  # 灰色
        else:
            bg_color = WHITE
        
        # 绘制格子背景
        pygame.draw.rect(surface, bg_color, (x, y, w, h))
        pygame.draw.rect(surface, BLACK, (x, y, w, h), 1)
        
        # 绘制地产颜色条（如果是地产）
        if tile.color and tile.property_obj:
            color_bar_height = min(h // 5, 15)
            
            # 根据格子位置决定颜色条的位置
            if tile.tile_index <= 10:  # 底部行
                pygame.draw.rect(surface, tile.color, (x, y, w, color_bar_height))
            elif tile.tile_index <= 20:  # 左侧行
                pygame.draw.rect(surface, tile.color, (x + w - color_bar_height, y, color_bar_height, h))
            elif tile.tile_index <= 30:  # 顶部行
                pygame.draw.rect(surface, tile.color, (x, y + h - color_bar_height, w, color_bar_height))
            else:  # 右侧行
                pygame.draw.rect(surface, tile.color, (x, y, color_bar_height, h))
        
        # 绘制所有者标记（如果有所有者）
        if tile.property_obj and tile.property_obj.owner:
            owner_color = tile.property_obj.owner.color
            # 在角落绘制小方块表示所有者
            marker_size = min(w, h) // 6
            
            if tile.tile_index <= 10:  # 底部行
                pygame.draw.rect(surface, owner_color, 
                                (x + w - marker_size - 2, y + color_bar_height + 2, 
                                 marker_size, marker_size))
            elif tile.tile_index <= 20:  # 左侧行
                pygame.draw.rect(surface, owner_color,
                                (x + 2, y + 2, marker_size, marker_size))
            elif tile.tile_index <= 30:  # 顶部行
                pygame.draw.rect(surface, owner_color,
                                (x + 2, y + 2, marker_size, marker_size))
            else:  # 右侧行
                pygame.draw.rect(surface, owner_color,
                                (x + w - marker_size - 2, y + 2, marker_size, marker_size))
        
        # 绘制房屋/酒店标记
        if tile.property_obj and tile.property_obj.property_type == 'street':
            if tile.property_obj.houses > 0 or tile.property_obj.has_hotel:
                self._draw_houses(surface, tile)
    
    def _draw_houses(self, surface, tile):
        """
        绘制房屋和酒店
        
        Args:
            surface: Pygame表面
            tile: Tile对象
        """
        prop = tile.property_obj
        house_size = 10
        hotel_size = 15
        
        x, y = tile.x, tile.y
        w, h = tile.width, tile.height
        
        # 计算绘制位置
        if tile.tile_index <= 10:  # 底部行
            start_x = x + 5
            start_y = y + h - house_size - 5
        elif tile.tile_index <= 20:  # 左侧行
            start_x = x + 5
            start_y = y + 5
        elif tile.tile_index <= 30:  # 顶部行
            start_x = x + 5
            start_y = y + 5
        else:  # 右侧行
            start_x = x + w - house_size - 5
            start_y = y + 5
        
        if prop.has_hotel:
            # 绘制酒店（红色）
            pygame.draw.rect(surface, (200, 50, 50), 
                            (start_x, start_y, hotel_size, hotel_size))
        else:
            # 绘制房屋（绿色）
            for i in range(prop.houses):
                hx = start_x + i * (house_size + 2)
                pygame.draw.rect(surface, (50, 150, 50),
                                (hx, start_y, house_size, house_size))


# 测试代码
if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((800, 800))
    pygame.display.set_caption("Board Test")
    
    board = Board()
    
    # 打印棋盘信息
    print(f"Total tiles: {len(board.tiles)}")
    print(f"Total properties: {len(board.properties)}")
    print(f"Railroads: {len(board.railroads)}")
    print(f"Utilities: {len(board.utilities)}")
    print(f"Property groups: {len(board.property_groups)}")
    
    # 打印前10个格子
    for i in range(10):
        print(board.tiles[i])
    
    pygame.quit()
