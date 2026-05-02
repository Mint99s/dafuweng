#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
地产类
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import MAX_HOUSES, MAX_HOTELS


class Property:
    """地产类"""
    
    def __init__(self, property_id, name, tile_index, property_type, price, 
                 rent_values, house_price, color, owner=None):
        """
        初始化地产
        
        Args:
            property_id: 地产ID
            name: 地产名称
            tile_index: 在棋盘上的格子索引
            property_type: 地产类型 ('street', 'railroad', 'utility', 'special')
            price: 购买价格
            rent_values: 租金列表 [基础租金, 1房, 2房, 3房, 4房, 酒店]
            house_price: 房屋价格
            color: 地产颜色
            owner: 所有者（玩家对象）
        """
        self.property_id = property_id
        self.name = name
        self.tile_index = tile_index
        self.property_type = property_type
        self.price = price
        self.rent_values = rent_values
        self.house_price = house_price
        self.color = color
        self.owner = owner
        
        # 房屋状态
        self.houses = 0
        self.has_hotel = False
        
        # 抵押状态
        self.is_mortgaged = False
        self.mortgage_value = price // 2
        self.unmortgage_cost = int(self.mortgage_value * 1.1)
        
        # 地产组（用于判断是否垄断）
        self.group_id = None
        self.group_properties = []
    
    def get_rent(self, dice_value=0):
        """
        计算当前租金
        
        Args:
            dice_value: 骰子值（仅用于公共事业）
            
        Returns:
            int: 租金金额
        """
        if self.is_mortgaged:
            return 0
        
        # 铁路
        if self.property_type == 'railroad':
            # 计算所有者拥有的铁路数量
            railroad_count = sum(1 for p in self.owner.properties 
                               if p.property_type == 'railroad') if self.owner else 1
            # 铁路租金：25, 50, 100, 200
            rent_index = min(railroad_count - 1, 3)
            railroad_rents = [25, 50, 100, 200]
            return railroad_rents[rent_index]
        
        # 公共事业
        if self.property_type == 'utility':
            utility_count = sum(1 for p in self.owner.properties 
                              if p.property_type == 'utility') if self.owner else 1
            # 1个公共事业：骰子值x4，2个：骰子值x10
            if utility_count == 1:
                return dice_value * 4
            else:
                return dice_value * 10
        
        # 普通街道
        if self.has_hotel:
            return self.rent_values[5]
        elif self.houses > 0:
            return self.rent_values[self.houses]
        else:
            # 检查是否垄断（拥有整个颜色组）
            if self.has_monopoly():
                return self.rent_values[0] * 2
            else:
                return self.rent_values[0]
    
    def has_monopoly(self):
        """
        检查是否拥有整个地产组的垄断权
        
        Returns:
            bool: 是否垄断
        """
        if not self.owner or not self.group_properties:
            return False
        
        # 检查是否拥有同组的所有地产
        for prop in self.group_properties:
            if prop.owner != self.owner:
                return False
        return True
    
    def can_build_house(self):
        """
        检查是否可以建造房屋
        
        Returns:
            bool: 是否可以建造
        """
        if self.property_type != 'street':
            return False
        
        if not self.has_monopoly():
            return False
        
        if self.is_mortgaged:
            return False
        
        if self.has_hotel:
            return False
        
        # 检查均匀建造规则
        for prop in self.group_properties:
            if prop.houses < self.houses:
                return False
        
        return self.houses < MAX_HOUSES
    
    def can_build_hotel(self):
        """
        检查是否可以建造酒店
        
        Returns:
            bool: 是否可以建造
        """
        if self.property_type != 'street':
            return False
        
        if not self.has_monopoly():
            return False
        
        if self.is_mortgaged:
            return False
        
        if self.has_hotel:
            return False
        
        # 需要4个房屋才能建造酒店
        if self.houses != MAX_HOUSES:
            return False
        
        # 检查同组其他地产是否也有4个房屋
        for prop in self.group_properties:
            if prop.houses < MAX_HOUSES and not prop.has_hotel:
                return False
        
        return True
    
    def build_house(self, player):
        """
        建造房屋
        
        Args:
            player: 建造的玩家
            
        Returns:
            bool: 是否建造成功
        """
        if not self.can_build_house():
            return False
        
        if player.money < self.house_price:
            return False
        
        if player != self.owner:
            return False
        
        player.pay(self.house_price)
        self.houses += 1
        return True
    
    def build_hotel(self, player):
        """
        建造酒店
        
        Args:
            player: 建造的玩家
            
        Returns:
            bool: 是否建造成功
        """
        if not self.can_build_hotel():
            return False
        
        if player.money < self.house_price:  # 酒店价格和房屋相同
            return False
        
        if player != self.owner:
            return False
        
        player.pay(self.house_price)
        self.houses = 0
        self.has_hotel = True
        return True
    
    def sell_house(self, player):
        """
        出售房屋
        
        Args:
            player: 出售的玩家
            
        Returns:
            bool: 是否出售成功
        """
        if self.houses == 0 or self.has_hotel:
            return False
        
        if player != self.owner:
            return False
        
        # 检查均匀出售规则
        for prop in self.group_properties:
            if prop.houses > self.houses and not prop.has_hotel:
                return False
        
        player.receive(self.house_price // 2)
        self.houses -= 1
        return True
    
    def sell_hotel(self, player):
        """
        出售酒店（转换为4个房屋）
        
        Args:
            player: 出售的玩家
            
        Returns:
            bool: 是否出售成功
        """
        if not self.has_hotel:
            return False
        
        if player != self.owner:
            return False
        
        player.receive(self.house_price // 2)
        self.has_hotel = False
        self.houses = 4
        return True
    
    def mortgage(self, player):
        """
        抵押地产
        
        Args:
            player: 抵押的玩家
            
        Returns:
            bool: 是否抵押成功
        """
        if self.is_mortgaged:
            return False
        
        if player != self.owner:
            return False
        
        # 必须先出售所有房屋
        if self.houses > 0 or self.has_hotel:
            return False
        
        player.receive(self.mortgage_value)
        self.is_mortgaged = True
        return True
    
    def unmortgage(self, player):
        """
        赎回抵押的地产
        
        Args:
            player: 赎回的玩家
            
        Returns:
            bool: 是否赎回成功
        """
        if not self.is_mortgaged:
            return False
        
        if player != self.owner:
            return False
        
        if player.money < self.unmortgage_cost:
            return False
        
        player.pay(self.unmortgage_cost)
        self.is_mortgaged = False
        return True
    
    def get_total_value(self):
        """
        计算地产总价值（包括房屋）
        
        Returns:
            int: 总价值
        """
        value = self.price if not self.is_mortgaged else self.mortgage_value
        
        # 加上房屋价值
        if self.property_type == 'street':
            house_count = self.houses
            if self.has_hotel:
                house_count = 5  # 酒店相当于5个房屋
            value += house_count * (self.house_price // 2)
        
        return value
    
    def get_sell_value(self):
        """
        计算出售价值（抵押价值 + 房屋价值的一半）
        
        Returns:
            int: 出售价值
        """
        value = self.mortgage_value
        
        if self.property_type == 'street':
            house_count = self.houses
            if self.has_hotel:
                house_count = 5
            value += house_count * (self.house_price // 2)
        
        return value
    
    def __str__(self):
        """字符串表示"""
        owner_name = self.owner.name if self.owner else "None"
        return f"Property({self.name}, ${self.price}, Owner: {owner_name})"
    
    def __repr__(self):
        """表示"""
        return self.__str__()
