#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
玩家类
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import INITIAL_MONEY, JAIL_TILE, MAX_JAIL_TURNS, JAIL_BAIL


class Player:
    """玩家类"""
    
    def __init__(self, player_id, name, color, is_ai=False):
        """
        初始化玩家
        
        Args:
            player_id: 玩家ID
            name: 玩家名称
            color: 玩家颜色 (R, G, B)
            is_ai: 是否为AI玩家
        """
        self.player_id = player_id
        self.name = name
        self.color = color
        self.is_ai = is_ai
        
        # 游戏状态
        self.money = INITIAL_MONEY
        self.position = 0  # 当前位置索引
        self.properties = []  # 拥有的地产列表
        
        # 监狱状态
        self.in_jail = False
        self.jail_turns = 0
        self.has_get_out_of_jail_free = False
        
        # 游戏状态
        self.is_bankrupt = False
        self.just_rolled_doubles = False
        self.doubles_count = 0
        
        # 移动动画相关
        self.target_position = 0
        self.is_moving = False
        self.move_progress = 0.0
    
    def move_to(self, position, board_size=40):
        """
        移动到指定位置
        
        Args:
            position: 目标位置
            board_size: 棋盘大小（总格子数）
        """
        old_position = self.position
        self.position = position % board_size
        
        # 检查是否经过起点
        if self.position < old_position and not self.in_jail:
            return True  # 经过起点
        
        return False
    
    def move_forward(self, steps, board_size=40):
        """
        向前移动指定步数
        
        Args:
            steps: 移动步数
            board_size: 棋盘大小（总格子数）
            
        Returns:
            bool: 是否经过起点
        """
        old_position = self.position
        new_position = (self.position + steps) % board_size
        
        self.position = new_position
        
        # 检查是否经过起点（只有当不是从监狱出来时才获得奖励）
        if (new_position < old_position or 
            (old_position < steps and new_position >= 0 and not self.in_jail)):
            # 简单判断：如果移动步数超过了从当前位置到终点的距离，说明经过了起点
            if old_position + steps >= board_size:
                return True
        
        return False
    
    def pay(self, amount, recipient=None):
        """
        支付金币
        
        Args:
            amount: 支付金额
            recipient: 接收者（玩家或银行）
            
        Returns:
            bool: 是否支付成功
        """
        if self.money >= amount:
            self.money -= amount
            if recipient and isinstance(recipient, Player):
                recipient.money += amount
            return True
        else:
            # 资金不足，可能需要破产
            return False
    
    def receive(self, amount):
        """
        接收金币
        
        Args:
            amount: 接收金额
        """
        self.money += amount
    
    def buy_property(self, property_obj):
        """
        购买地产
        
        Args:
            property_obj: 地产对象
            
        Returns:
            bool: 是否购买成功
        """
        if property_obj.price <= self.money and property_obj.owner is None:
            if self.pay(property_obj.price):
                property_obj.owner = self
                self.properties.append(property_obj)
                return True
        return False
    
    def sell_property(self, property_obj, price=None):
        """
        出售地产
        
        Args:
            property_obj: 地产对象
            price: 出售价格（默认是抵押价值）
            
        Returns:
            bool: 是否出售成功
        """
        if property_obj in self.properties:
            if price is None:
                price = property_obj.mortgage_value
            
            # 检查是否有房屋，需要先出售房屋
            if property_obj.houses > 0 or property_obj.has_hotel:
                return False
            
            self.receive(price)
            property_obj.owner = None
            self.properties.remove(property_obj)
            return True
        return False
    
    def go_to_jail(self):
        """进入监狱"""
        self.in_jail = True
        self.jail_turns = 0
        self.position = JAIL_TILE
    
    def try_leave_jail(self, use_card=False, pay_bail=False, rolled_doubles=False):
        """
        尝试离开监狱
        
        Args:
            use_card: 是否使用出狱卡
            pay_bail: 是否支付保释金
            rolled_doubles: 是否掷出了双骰
            
        Returns:
            bool: 是否成功离开监狱
        """
        if not self.in_jail:
            return True
        
        # 使用出狱卡
        if use_card and self.has_get_out_of_jail_free:
            self.has_get_out_of_jail_free = False
            self.in_jail = False
            self.jail_turns = 0
            return True
        
        # 支付保释金
        if pay_bail and self.money >= JAIL_BAIL:
            self.pay(JAIL_BAIL)
            self.in_jail = False
            self.jail_turns = 0
            return True
        
        # 掷出双骰
        if rolled_doubles:
            self.in_jail = False
            self.jail_turns = 0
            return True
        
        # 增加监狱回合数
        self.jail_turns += 1
        
        # 第三回合必须支付保释金或尝试
        if self.jail_turns >= MAX_JAIL_TURNS:
            if self.money >= JAIL_BAIL:
                self.pay(JAIL_BAIL)
                self.in_jail = False
                self.jail_turns = 0
                return True
            else:
                # 无法支付保释金，破产
                self.is_bankrupt = True
                return False
        
        return False
    
    def get_net_worth(self):
        """
        计算净资产
        
        Returns:
            int: 净资产（现金 + 地产价值 + 房屋价值）
        """
        net_worth = self.money
        
        for prop in self.properties:
            net_worth += prop.get_total_value()
        
        return net_worth
    
    def can_afford(self, amount):
        """
        检查是否能负担得起指定金额
        
        Args:
            amount: 金额
            
        Returns:
            bool: 是否能负担
        """
        return self.money >= amount
    
    def get_sellable_properties(self):
        """
        获取可以出售的地产（没有房屋的）
        
        Returns:
            list: 可以出售的地产列表
        """
        return [p for p in self.properties if p.houses == 0 and not p.has_hotel]
    
    def get_properties_with_houses(self):
        """
        获取有房屋的地产
        
        Returns:
            list: 有房屋的地产列表
        """
        return [p for p in self.properties if p.houses > 0 or p.has_hotel]
    
    def __str__(self):
        """字符串表示"""
        return f"Player({self.name}, ${self.money}, {'AI' if self.is_ai else 'Human'})"
    
    def __repr__(self):
        """表示"""
        return self.__str__()
